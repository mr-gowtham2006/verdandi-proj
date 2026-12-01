# Reproducibility report — Verdandi (subagent pass)

Date: 2026-12-01. Repo state: branch `main`, HEAD `1d6ade5`
("docs: paper positioning (SOTA stance) and full reproduction runbook (#52)").
Read-only pass: no repo files were modified, no eval script was executed, no
job longer than ~3 min was run.

Scope of the headline claims under test: pooled top-1 ranking
0.4595 (sensor-only) → 0.6638 (station accounting) → 0.5607 (50% attribution)
→ 0.6952 (perfect traceability / upper bound).

---

## Environment

| Item | Observed on this host |
|---|---|
| `python3` / `python` | `/usr/bin/python3` = `/usr/bin/python` = **Python 3.14.10** |
| Virtualenv | **None.** `VIRTUAL_ENV=none`, no `.venv/` or `venv/` in repo |
| Package location | system `/usr/lib/python3.14/site-packages` + user `~/.local/lib/python3.14/site-packages` |
| pytest | **9.1.1** (`requirements-ci.txt` pins 8.3.4) |
| pip | 26.0.1 |
| Disk free on `/home` | 425 GB (artifacts/ currently 1.2 GB) |

Installed (actual) vs declared pins:

| Package | Installed | Declared |
|---|---|---|
| numpy | 2.4.6 | 2.4.6 ✅ |
| pyarrow | 25.0.1 | 25.0.0 (~) |
| pandas | **3.0.6** | **2.2.3** ❌ major drift |
| scikit-learn | **1.9.1** | **1.5.0** ❌ drift |
| simpy | 4.1.2 | 4.1.2 ✅ |
| scipy | 1.18.1 | 1.18.1 ✅ |
| tigramite / networkx / stumpy | 5.2.10.1 / 3.6.1 / 1.14.1 | same ✅ |
| **lightgbm** | **4.7.0** | **NO version pinned** |
| pytest | 9.1.1 | 8.3.4 (ci) ❌ |
| pytest-xdist | 3.8.0 | unpinned ✅ |
| psycopg | **MISSING** | 3.2.4 ❌ (live incident store only; not used by the eval scripts) |

Import check (`importlib.util.find_spec`, executed): `lightgbm OK, pandas OK,
numpy OK, pyarrow OK, simpy OK, sklearn OK, scipy OK, pytest OK, tigramite OK,
networkx OK, stumpy OK, httpx OK, fastapi OK, uvicorn OK; psycopg MISSING`.
So everything the two ablation scripts need is importable **on this machine**,
but see Blockers — `lightgbm` is not installable from `requirements*.txt`.

Docs read: `README.md`, `run.sh`, `compose.yaml`, `requirements.txt`,
`requirements-ci.txt`, `requirements-eval-nli.txt`, `pytest.ini`,
`docs/REPRODUCE.md`, `docs/CI.md`, plus `docs/RESULTS_LEDGER.md` §2/§5 and
`docs/WEAK_FAMILY_DIAGNOSIS.md` for number lineage.

There is no `pyproject.toml` / `setup.cfg` / `tox.ini`; `tests/` needs
`PYTHONPATH=.` (or cwd = repo root) for `src.*` and `scripts.*` imports.
`scripts/` has no `__init__.py` (works as a namespace package).

---

## Tests actually run (verbatim result)

Commands were run from the repo root with `PYTHONPATH=.`.

1. Station-accounting contract suite (the observability fix under test):

```
$ PYTHONPATH=. python3 -m pytest tests/test_station_observability.py -q
....                                                                     [100%]
4 passed in 2.69s
```

2. Golden digest / golden-pin tests (names found by grep:
`test_golden_digests_unmoved` in `tests/test_twin_split_census_topology_a.py`,
`test_default_tau_golden_pin` in `tests/test_eval_e2e_selective.py`,
`test_golden_pinned_keys` in `tests/test_report_incident.py`):

```
$ PYTHONPATH=. python3 -m pytest "tests/test_twin_split_census_topology_a.py::test_golden_digests_unmoved" \
    "tests/test_eval_e2e_selective.py::test_default_tau_golden_pin" \
    "tests/test_report_incident.py::test_golden_pinned_keys" -q
...                                                                      [100%]
3 passed in 0.38s
```

Interpretation: the replay-digest pins still match (seeds 777 clean and
F-21@B2), so the counter-only accounting channels genuinely did not perturb
twin observation behaviour. 7/7 selected checks pass on Python 3.14.10 with the
drifted package set.

3. Collection only (no execution) to size the suite:

```
$ PYTHONPATH=. python3 -m pytest tests/ -q --collect-only
839 tests collected in 1.04s
```

Consistent with `docs/REPRODUCE.md` step 10 ("836 passed / 3 skipped").

**Not run** (deliberately, per cost rule): full `tests/`, `-m battery`,
`scripts/check_gates.py`, `demo/run.sh`, frontend `tsc`/`vitest`, and every
`scripts/eval_*.py`.

---

## Artifact-only reproduction paths

`artifacts/` is gitignored (`.gitignore:10`) — with one exception:
`artifacts/stage2-oof.npz` and its `.sha256` **are tracked in git**
(`git ls-files`), so the stage-2 baseline survives a fresh clone. Everything
else (`m0b_mass_*.parquet`, `oof_identity.parquet`, `onsets.parquet`,
`window_cache/`) is local-only.

What is on disk here (verified by reading parquet footers / npz keys, seconds
not minutes):

| Artifact | Present | Shape | Needed by |
|---|---|---|---|
| `artifacts/oof_identity.parquet` | yes | 96 000 rows × 32 cols (`pred,y,fam,ep,root,proba_<26>`) | station, leakage, stacked |
| `artifacts/onsets.parquet` | yes | 30 954 rows × 5 (`ep,machine,onset,onset_kind,own_state`) | station, leakage (direction feats) |
| `artifacts/m0b_mass_00..11.parquet` | yes, 12 shards | 114 000 rows × 358 cols each; 78 `*_by_machine_*` cols = 26 machines × {lost,reject,defect} | station, leakage (`load_*_counts`) |
| `artifacts/window_cache/` | yes | `X_identity.npy` 103 MB, `X_invariant.npy` 18 MB, `F_flow.npy` 46 MB, `meta.parquet` 96 000 rows | teacher OOF rebuild |
| `artifacts/stage2-oof.npz` | yes | keys `oof_pred,y,groups,fam,seed` (seed=0) | baseline 0.4579 |
| `artifacts/station-ablation.json` | yes | baseline 0.4595238095238095 / with_station 0.6638095238095238 / delta 0.2043 / CI [0.1907,0.2183] | station 0.4595 + 0.6638 |
| `artifacts/leakage-robustness.json` | yes | exact 0.6638, attrib50 0.5607142857142857, attrib25 0.47595…, line 0.51690…, binary 0.66357… | 0.5607 |
| `artifacts/frozen_oof.parquet` | **ABSENT** | — | sentinel features (docs: falls back to OFF) |
| `artifacts/stage2-rank.txt` | **ABSENT** | — | `tests/test_stage2.py`, `tests/test_train_tabular.py` |
| `artifacts/battery.csv` | **ABSENT** | — | `scripts/check_gates.py` (not needed for these four numbers) |

Executed read-only recomputation from the tracked ranking artifact:

```
$ python3 -c "... np.load('artifacts/stage2-oof.npz'); per-episode argmax = y? ..."
npz keys: ['oof_pred', 'y', 'groups', 'fam', 'seed']
artifact-only stage2 pooled top1=0.4579  n_ep=4200
seed field: [0]
```

So **the stage-2 pooled baseline (0.4579, the ledger's "full OOF" number) is
fully recomputable from a git-tracked artifact with no battery at all**, and
the npz `sha256` matches the pinned lineage exactly:
`0ce964a6dcebb84a42bb18b263c85e62aea4f885d7b285a48930c19c47bdf8bf`
(= contents of `artifacts/stage2-oof.npz.sha256`).

Caveat that a reviewer will trip on: README's headline "sensor-only 0.4595"
is **not** the npz number (0.4579). 0.4595 is the `baseline` arm of
`scripts/eval_station_features.py` (same oof/onsets, same CV, station columns
off). The two differ by 0.0016 because the two scripts build slightly
different feature matrices. Both are in the ledger (0.4579 = stage-2 OOF
baseline; 0.4595 = ablation baseline), but the README/paper must not imply
they are the same measurement.

Artifact-only verdict:

- 0.4579 — recomputable from tracked `stage2-oof.npz` (done above, ~1 s).
- 0.4595 → 0.6638 — recomputable **only** by re-running
  `eval_station_features.py` (needs oof + onsets + 12 battery shards; ~1 min
  of LightGBM, no battery regeneration). The existing JSON already holds the
  exact values but is untracked, i.e. it is evidence, not a reproducible path.
- 0.5607 — same situation via `eval_leakage_robustness.py` (~2.5 min,
  ~5 LightGBM CV fits).
- **0.6952 (perfect traceability, per-family + station) — not recomputable by
  any committed script.** `grep -rn "0.695"` over the tree matches only
  markdown; neither `eval_station_features.py` (pooled single model only) nor
  any branch (`feat/station-observability`, `feat/sim-observability`) contains
  a per-family+station runner. Same for the 0.4955 per-family arm. The numbers
  exist only in commit message `85ed6da` and in `docs/`.

---

## Full-chain reproduction

From `docs/REPRODUCE.md`, all from repo root with `PYTHONPATH=.`, seeds pinned
(`--seed 0`, `_oof_predict(..., seed=0)`, LightGBM `seed=0, deterministic=True`):

| # | Command | Output | Doc estimate |
|---|---|---|---|
| 1 | `python3 scripts/gen_mass_battery.py --n-per-cell 300 --n-clean 600 --seed 0` | `m0b_mass_00..11.parquet` (1.05 GB, 4200 fault + 600 clean) | ≈9 min |
| 2 | `python3 scripts/cache_windows.py` | `window_cache/` (96 000 windows, w=128 s=8, 163 MB) | ≈3 min |
| 3 | `python3 scripts/oof_identity_cached.py` | `oof_identity.parquet` (96 000 rows) | ≈5 min |
| 4 | `python3 scripts/build_onsets_sharded.py` | `onsets.parquet` (~30 954 rows) — use the *sharded* builder, the other OOMs | ≈10 min |
| 5 | `python3 scripts/eval_stacked.py` | stage-2 OOF + overwrites `stage2-oof.npz` | ≈1 min |
| 6 | `python3 scripts/eval_station_features.py` | 0.4595 → 0.6638, writes `station-ablation.json` | ≈1 min |
| 7 | `python3 scripts/eval_leakage_robustness.py` | 0.6638/0.5607/0.4760/0.5169/0.6636, writes `leakage-robustness.json` | ≈2.5 min |

Total ≈ 30–40 min (docs' own figure, ≈31.5 min of the table above). Step 5 is
the canary: 0.461 stacked / 0.667 votable-only / 0.654 majority-vote.

Determinism evidence found in code (not executed): `_episode_folds` uses
`StratifiedGroupKFold` with md5-derived family ids (never salted `hash()`),
LightGBM gets `seed` + `deterministic: True`, and `eval_leakage_robustness`
re-seeds `default_rng(0)` per mode — so the attribution perturbation is
reproducible, and the bootstrap uses `default_rng(0)` with 4000 resamples.

Disk required for a fresh full chain: ≈1.3–1.5 GB peak (1.05 GB battery +
163 MB cache + 26 MB oof + 6.5 MB npz + JSONs). Currently 425 GB free here.
Note step 1 in `docs/REPRODUCE.md` asks for `--n-per-cell 300` (4200 faults),
while `gen_mass_battery.py`'s **default is 100** — a reviewer who forgets the
flag gets a 1400-episode battery and mismatched numbers.

---

## Runbook (copy-paste, in cost order)

All commands: `cd /home/shreyas/projects/Verdandi` first; `PYTHONPATH=.` is
mandatory. Steps (a)–(d) **assume the artifacts in the table above already
exist** (they do on this host). Each eval script writes one JSON into
`artifacts/`; back them up first if you want a byte-identical before/after:

```bash
mkdir -p /tmp/verdandi-repro-backup && cp artifacts/{station-ablation.json,leakage-robustness.json,stage2-oof.npz} /tmp/verdandi-repro-backup/
```

### (a) Verify baseline 0.4595 — ~1 s (free) / ~1 min (real)

Free, no battery, uses the git-tracked npz (this exact form was executed and
returned 0.4579 — that is the stage-2 OOF baseline, 0.0016 below the
ablation baseline by construction):

```bash
PYTHONPATH=. python3 -c "
import numpy as np
z=np.load('artifacts/stage2-oof.npz',allow_pickle=True); y,p,g=z['y'],z['oof_pred'],z['groups']
h=n=0
for ep in np.unique(g):
    m=g==ep; n+=1; h+=int(y[m][int(np.argmax(p[m]))]==1)
print(f'stage2 pooled top1={h/n:.4f} n={n}')"     # expect 0.4579  n=4200
sha256sum artifacts/stage2-oof.npz                 # expect 0ce964a6…bdf8bf
```

The literal 0.4595 requires the ablation feature matrix:

```bash
PYTHONPATH=. python3 -c "
import numpy as np, pandas as pd
from src.twin import _MACHINE_ORDER
from scripts.eval_station_features import build, evaluate, load_station_counts
from scripts.eval_stacked import _lambdarank_cv
m=list(_MACHINE_ORDER)
oof=pd.read_parquet('artifacts/oof_identity.parquet'); on=pd.read_parquet('artifacts/onsets.parquet')
st=load_station_counts(m)
X,y,g,f=build(oof,on,m,st,False)
pred=_lambdarank_cv(X,y,g,f,0,{'truncation_level':5,'num_leaves':7,'min_data_in_leaf':20})
print('baseline', round(evaluate(pred,g,y,f)[0],4))"   # expect 0.4595
```

Or simply `PYTHONPATH=. python3 scripts/eval_station_features.py` (prints both
arms; ~1 min).

### (b) Verify station 0.6638 — ~1 min

```bash
PYTHONPATH=. python3 scripts/eval_station_features.py
```
Expect `baseline 0.4595` → `with_station 0.6638`, `delta +0.2043  95% CI
[+0.1907, +0.2183]`; writes `artifacts/station-ablation.json`. Gain is
concentrated in loss 0.138→0.750 and quality 0.140→0.913; bias/spike/drift
move ≤0.002.

### (c) Verify the 50%-attribution 0.5607 — ~2.5 min

```bash
PYTHONPATH=. python3 scripts/eval_leakage_robustness.py
```
Expect `exact 0.6638 / attrib50 0.5607 / attrib25 0.4760 / line 0.5169 /
binary 0.6636`; writes `artifacts/leakage-robustness.json`. This script
perturbs the per-episode counts in memory (no battery regeneration), which is
why it is cheap.

### (d) Re-measure station + per-family models — **blocked, ~1 min to write, then ~2 min**

`eval_station_features.py` only fits a *pooled* model. The per-family arms
(0.4955 without station, 0.6952 with station) have no committed runner; a
reviewer must add one (loop over `set(fam)`, fit `_lambdarank_cv` on
`fam==f` subsets, combine OOF preds) — which cannot be done from a frozen
tree. Until then, treat 0.6952/0.4955 as "measured once, not regenerable".

### Optional gate checks (cheap, no numbers involved)

```bash
PYTHONPATH=. python3 -m pytest tests/test_station_observability.py -q      # 4 passed, 3 s
PYTHONPATH=. python3 -m pytest "tests/test_twin_split_census_topology_a.py::test_golden_digests_unmoved" -q   # 1 passed
```

---

## Blockers

Ranked by how much they hurt a fresh reviewer.

1. **`lightgbm` is in no requirements file.** `requirements.txt` pins
   pandas/pyarrow/scikit-learn but never the ranker; `requirements-ci.txt`
   doesn't either. A fresh `pip install -r requirements.txt -r requirements-ci.txt`
   then `python scripts/eval_station_features.py` dies at `import lightgbm`
   inside `_lambdarank_cv`. Every headline number in this report needs it.
   This host only works because lightgbm 4.7.0 sits in `~/.local`.
2. **0.6952 and 0.4955 have no generator.** Only pooled station (0.6638) and
   the leakage ablation are scripted. `docs/REPRODUCE.md` step 7 stops at
   0.6638, yet README/ledger/paper outline quote 0.6952 as the upper bound.
   Either commit the per-family runner or downgrade 0.6952 to "single-run
   measurement (commit 85ed6da), not reproducible".
3. **Battery + OOF are not in git** (`.gitignore:10 artifacts/`), so
   station/leakage need ~27 min of regeneration (steps 1–4) and ~1.4 GB on a
   fresh clone before any eval can run. Only `stage2-oof.npz` is force-added,
   so exactly one headline (0.4579) is clone-and-verify.
4. **No frozen OOF generator for `frozen_oof.parquet`** (sentinel features).
   Acknowledged in `docs/REPRODUCE.md` "Known environment caveats": the file
   is absent, `eval_stacked` prints "no sentinel OOF: sentinel features off"
   and still reproduces the three headline numbers. Fine for the paper, but it
   means the "sentinel-agreement features" variant is unverifiable.
5. **Environment drift vs pins.** Python 3.14.10 here vs CI's pinned 3.12;
   pandas 3.0.6 vs 2.2.3 (major), scikit-learn 1.9.1 vs 1.5.0, pytest 9.1.1
   vs 8.3.4. `psycopg` missing. Nothing currently breaks — 7/7 selected tests
   pass and the numbers came out where the ledger says — but "bit-identical on
   rerun" is claimed under an unpinned, drifted environment. Publishing a lock
   (uv.lock / pinned lightgbm) would close this.
6. **0.4595 vs 0.4579 conflation risk** (see above). Same for 0.6638 (ablation,
   n=4200) vs 0.6952 (per-family, n=4200 but different model) — the README
   table presents 0.4595/0.5607/0.6952 as one ladder while 0.4595 is a
   *different* measurement from the 0.4579 that `eval_stacked` canary checks.
   `docs/REPRODUCE.md` step 5's "0.461 stacked" matches neither.
7. **Missing `stage2-rank.txt` and `battery.csv`** → `tests/test_stage2.py`,
   `test_train_tabular.py` and `scripts/check_gates.py` are unrunnable here;
   a fresh reviewer running `pytest tests/` will see skips/failures that are
   environment gaps, not defects.
8. Minor: no `pyproject.toml`, so `PYTHONPATH=.` is tribal knowledge (it *is*
   documented in REPRODUCE step 0). No absolute paths in code — good (grep for
   `/home/`, `/mnt/`, `C:\\` in `scripts/` and `src/` returned nothing).
   `run.sh` needs npm + `frontend/node_modules` and does not affect any number.

---

## Proposed verification runs, ranked by cost/value

1. **(done) Read-only, ~2 s — `stage2-oof.npz` top-1 + sha256.** Verifies the
   git-tracked baseline artifact and its pinned lineage hash. Zero cost, high
   value, works on a fresh clone. *Executed: 0.4579, n=4200, hash matched.*
2. **(done) Read-only, ~3 s — digest pins + station contract tests.** 7/7
   passed. Proves the accounting channels did not change twin behaviour.
3. **~1 min — `eval_station_features.py`.** Reproduces both 0.4595 and 0.6638
   plus the paired bootstrap CI in one run. Best value per minute in the paper;
   do this first on any review box.
4. **~2.5 min — `eval_leakage_robustness.py`.** Reproduces the five attribution
   regimes including the 0.5607 number the paper leads with. Second-best value;
   it is the one claim a reviewer will attack (leakage), so having the rerun in
   hand matters more than the 1.5 min saved.
5. **~1 min — `eval_stacked.py`** canary. Only worth it if 0.4579 from the npz
   is challenged; it also *overwrites* the tracked npz, so copy it first.
6. **~24 min — full chain steps 1–4** (battery → cache → OOF → onsets). Only
   when a genuinely fresh clone must be demonstrated end-to-end; requires
   ~1.4 GB and the `--n-per-cell 300 --n-clean 600` flags so the 4200-episode
   population matches.
7. **~2 min + code authoring — per-family rerun to defend 0.6952.** Highest
   cost/uncertainty: needs a runner that does not exist. Recommend either
   writing and committing it (then rerun in ~2 min) or dropping the number to a
   non-reproducible label in the paper.
8. **~5–10 min — `pytest tests/ -m "k1 or k2 or k3 or k4 or k5"`** (839
   collected, docs claim 836 passed/3 skipped). Confidence in the codebase, not
   in the headline numbers; do it last.

---

### One-line bottom line

0.4579 is clone-and-verify from git; 0.4595/0.6638/0.5607 are ~4 min of rerun
that needs the (gitignored) battery present; 0.6952 has no code that computes
it, and the ranker dependency is undeclared.
