"""Shard-wise onsets build (build_onsets.py concats all shards and OOMs).

Same output as build_onsets.py: artifacts/onsets.parquet
"""

import glob

import pandas as pd

from scripts.build_onsets import build_onsets


def main() -> None:
    paths = sorted(glob.glob("artifacts/m0b_mass_*.parquet"))
    parts = []
    for i, p in enumerate(paths):
        df = pd.read_parquet(p)
        obs = [c for c in df.columns if c.startswith("obs_")]
        out = build_onsets(df, obs)
        parts.append(out)
        print(f"onsets shard {i:02d}: {len(out)} rows", flush=True)
        del df
    all_onsets = pd.concat(parts, ignore_index=True)
    all_onsets.to_parquet("artifacts/onsets.parquet", index=False)
    print(f"saved artifacts/onsets.parquet rows={len(all_onsets)}", flush=True)


if __name__ == "__main__":
    main()
