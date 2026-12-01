"""Cache raw-signal lagged features per (episode, machine).

Writes artifacts/signal-features.parquet: ep, machine, s0..s6
(see src/signal_features.py for the column meanings).

Shard-wise to avoid the known all-shard concat OOM.
"""

from __future__ import annotations

import glob

import numpy as np
import pandas as pd

from src.diagnose import episode_nominal, robust_sigma
from src.signal_features import deviation_matrix, signal_features
from src.twin import _MACHINE_ORDER


def main() -> None:
    machines = list(_MACHINE_ORDER)
    parts = []
    for i, p in enumerate(sorted(glob.glob("artifacts/m0b_mass_*.parquet"))):
        df = pd.read_parquet(p)
        obs = [c for c in df.columns if c.startswith("obs_")]
        rows = []
        for ep, g in df.groupby("episode_id", sort=False):
            g = g.sort_values("step")
            nom = episode_nominal(g, obs)
            sig = robust_sigma(g, obs)
            D = deviation_matrix(g, obs, nom, sig)
            f = signal_features(D, machines)
            for m in machines:
                rows.append((ep, m) + tuple(f[m]))
        cols = ["ep", "machine"] + [f"s{j}" for j in range(7)]
        parts.append(pd.DataFrame(rows, columns=cols))
        print(f"signal shard {i:02d}: {len(rows)} rows", flush=True)
        del df
    out = pd.concat(parts, ignore_index=True)
    out.to_parquet("artifacts/signal-features.parquet", index=False)
    print(f"saved artifacts/signal-features.parquet rows={len(out)}", flush=True)


if __name__ == "__main__":
    main()
