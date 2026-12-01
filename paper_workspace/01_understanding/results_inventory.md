# Results inventory — every measured number, with provenance

Auditor subagent, 2026-12-01. HEAD `1d6ade5` (15:30). No repo files modified; recomputations run from `/tmp/opencode`.

Battery: `m0b-mass-balanced-v1`, 4200 fault + 600 clean, T=300, 12 shards `artifacts/m0b_mass_00..11.parquet` (114000 rows each, 358 cols), `docs/m0b_mass_manifest.json` (`master_seed: 1`).

| id | metric | value | n | conditions | script | artifact | repro | notes |
|---|---|---|---|---|---|---|---|---|
| R01 | Sentinel retrieval / clean-fire / alt thr | 0.800 / 0.032 / 0.759 @ 0.017 | 4200 / 600 | retrained frozen sentinel, thr 0.6 + 2-of-3 | **none** | **none** | **no** | `frozen_oof.parquet` has no producer in-tree; 0.800 hardcoded as a string in `eval_e2e_selective.py:84` |
| R02 | SWAT-2015 transfer | 35/35 seg; F1 0.113 vs 0.725; clean-fire 1.00 vs 0.032 | 35 seg / 946719 ticks | SWAT transfer eval | **none** | **none** | **no** | no SWAT code or data in repo; 0.725 is recycled from `SIM_SPEC.md` 32-fault line F1 |
| R03 | Stage-2 pooled top-1 (full OOF) | 0.4579 (1923/4200) | 4200 | seed 0, 3-fold episode-grouped λRank, 36 feats | `eval_stacked.py` | `stage2-oof.npz` (109200 rows = 4200×26, sha `0ce964a6…bdf8bf`) | yes | I recomputed 0.45786; sha matches |
| R04 | Stage-2 pooled (eval half) | 0.4548 | 2100 | fam-stratified 50/50, split_seed 0 | `fit_ranker_calibration.py` | `ranker-calibration.json` | yes | 0.454762 |
| R05 | Votable-only / teacher vote / e2e pooled | 0.667 / 0.654 / 0.432–0.436 | 2712 / 2712 / 4200 | rerun seed 0 | `eval_stacked.py` prints | **none** | **no** | only archived votable number is 0.6619 at n=1337 |
| R06 | Pooled MRR | 0.566 | 4200 | — | `eval_stacked.py` | `causal-ablation.json` (0.5665) | yes | |
| R07 | Per-family baseline (pooled model, 10 feats) | bd .865 q .153 ls .135 dr .567 bi .588 sp .577 dl .320 | 600 each | C arm | `eval_ranker_causal.py` | `causal-ablation.json` | yes | duplicated as A arm in `signal-ablation.json` |
| R08 | Per-family + station features (single model) | bd .912 q .913 ls .750 dr .572 bi .585 sp .580 dl .335; pooled 0.6638 | 600 each | 16 feats | `eval_station_features.py` | `station-ablation.json` | yes | 0.663809 |
| R09 | Per-family models, no station | pooled **0.4955**; bd .980 dl .440 sp .590 bi .588 dr .562 q .155 ls .153 | 4200 | 17-feat signal arm, one model per family | **none** | **none** | yes (ad hoc) | I reproduced **exactly 0.4955** with a 7-line wrapper over `eval_ranker_signal.build` + `_lambdarank_cv` |
| R10 | Station + per-family models | pooled **0.6952**; bd .975 q .952 ls .770 dr .582 bi .580 sp .575 dl .433 | 4200 | 16 feats, one model per family | **none** | **none** | yes (ad hoc) | reproduced **exactly**, all seven families, same wrapper over `build(use_station=True)` |
| R11 | Station − baseline | +0.2043, CI [+0.1907, +0.2183] | 4200 | paired bootstrap 4000, seed 0 | `eval_station_features.py` | `station-ablation.json` | yes | |
| R12 | Per-family over baseline / on top of station | +0.0362 [+0.0267,+0.0457] / +0.0314 [+0.0233,+0.0400] | 4200 | paired bootstrap | **none** | **none** | partial | endpoints reproduce (0.6952−0.6638=0.0314 ✓); CIs never archived |
| R13 | Attribution: exact | 0.6638 / ls .750 / q .913 | 4200 | exact counts | `eval_leakage_robustness.py` | `leakage-robustness.json` | yes | perturb rng seed 0 hardcoded |
| R14 | Attribution: 50% correct | **0.5607** / .472 / .417 | 4200 | 50% scattered | same | same | yes | 0.560714 |
| R15 | Attribution: 25% correct | 0.4760 / .205 / .148 | 4200 | 25% | same | same | yes | 0.475952 |
| R16 | Attribution: line-level | 0.5169 / .253 / .305 | 4200 | 5 line groups | same | same | yes | 0.516905 |
| R17 | Attribution: binary presence | 0.6636 / .750 / .917 | 4200 | presence only | same | same | yes | 0.663571 |
| R18 | AUC loss / quality | 0.558 / 0.446 | 60 eps/fam | HistGBM, all channels, 3-fold | **none** (`probe_trainability.py` tests something else) | **none** | **no** | doc-only |
| R19 | Severity rungs pooled | caricature 0.631 / incipient 0.288 | 2100 + 2100 | `mag_rung` split | **none** | **none** | partial | shards store `mag_rung='none'`, `mag_sigma=0.0`; my ID-block reconstruction gives 0.6319 / 0.2838 |
| R20 | Severity per family | sp 1.000/.157, bi 1.000/.177, dr .960/.163, bd .863/.910, dl .303/.343, ls .153/.123, q .140/.140 | 300/rung/fam | same | **none** | **none** | partial | recon within 0.02 except q (.153 vs .140) and bd (.887 vs .910) |
| R21 | Gate, served Platt | coverage 0.000, τ=+inf, best slice 0.232 | 665 held / 2678 fit | served `rank_nodes` margins | `fit_calibration.py`, `verify_calibration_gate.py` | `calibration.json`, `verify-calibration.json` | yes | T=2.58, a=.267, b=−1.740; verdict RE-PICK-or-RE-SCOPE |
| R22 | Gate, meta-gate | cov 0.111 @ acc 0.743 (risk 0.257), Wilson lo 0.633 | 74/665 | struct4 logreg + Platt | `fit_meta_gate.py` | `gate-meta.json` | yes | 0.111278 / 0.743243 / 0.633453 |
| R23 | Gate, teacher-share margin | cov 0.611 @ acc 0.702 @ risk 0.298; sweep 0.20–0.90 | 2100 fit / 2100 eval | `top1−top2` of teacher shares | **none** | **none** | **no** | no script sweeps target coverage; nearest archived point cov .60 → risk .313 |
| R24 | Abstention mix | 233 single-node / 72 silent-clean / 87 low-conf | 400 | seeds 0+1 | `eval_e2e_selective.py` | `e2e-selective-n200-s0/s1.json` | yes | 112+121 / 39+33 / 46+41 |
| R25 | Selective E2E | s0 cov 0.015 @ acc 0.333; s1 0.025 @ 0.800 | 200 each | τ=0.739 (withdrawn) | same | same | yes | lineage only |
| R26 | Decomposition r2 / full reach | 7.0 cand, retrieved .29, top-1 .06 / 26 cand, 1.00, .06 | 100 | `dataset_v6`, possibility layer | `eval_decomposition.py` | `decomposition.json` | yes | 6/100 correct; 71 → 0 retrieval fail, 94 rerank fail |
| R27 | Candidate-set check | 26 candidates for all 4200 eps, exactly 1 positive | 4200 | verification | — | `stage2-oof.npz` | yes | proves "retrieval solved" was tautological |
| R28 | Norm-matched heads | binary .7773 / multiclass .7645 (Δ −.0128 both norms) | 240 eps / 4800 win | seed 0, 3-fold | `eval_family_norm.py` | `eval_family_norm.json` | yes | episode IDs listed |
| R29 | tev decider | 0.113 (6/53) / family .132; shuffled .113 / .170 | 53 | seed 0, order-seed 1 | `eval_tev.py` | `tev_shuffle62.json` | yes | needs Ollama `tev1:4b`; cited logs absent |
| R30 | Onset-grid delay | p50 0 / −32 / 0; missed 661 / 1 / 11 of 1400 | 1400 | global .8, .5, per-family | `eval_localize.py` | `onset_grid.json` | yes | |
| R31 | Forced-mode diagnosis | .170 (561/3308) answerable; .134 of 4200 | 4200 | oracle first fault tick | `eval_forced_diagnosis.py` (untracked) | `forced-diagnosis.json` | yes | newest artifact (15:49), post-HEAD; gated cov 0.000 |
| R32 | Runtime chain | 9 / 3 / 5 / 10 / 1 / ~30 min | — | CPU laptop | — | **none** | **no** | `runs.jsonl` = 63 rows, all `/tmp/pytest-of-*` |

## A. Numbers with no artifact and no producing script

1. **R01 retrieval triad** (0.800 / 0.032 / 0.759@0.017). Nothing archived; no in-repo producer of `frozen_oof.parquet`, which every gate script reads.
2. **R02 all SWAT numbers.** No SWAT loader, data or log exists. The "twin 0.725" comparator is a different measurement (32-fault line F1) borrowed from `SIM_SPEC.md`.
3. **R05 votable 0.667 (n=2712), teacher 0.654 (n=2712), end-to-end 0.432–0.436.** Print-only, never saved.
4. **R09 0.4955 and R10 0.6952.** No committed script or artifact — though both are numerically correct (see D).
5. **R12 both bootstrap CIs.** Only the station−baseline CI was persisted.
6. **R18 AUC 0.558 / 0.446.** The described protocol (HistGBM over all per-machine channels, 60 episodes) exists in no script; `probe_trainability.py` is LogReg struct-vs-obs-only and saves no artifact.
7. **R19/R20 severity rungs.** No artifact, no script, and the exported battery has `mag_rung='none'` and `mag_sigma=0.0` for all 4800 episodes. The split is only recoverable by re-deriving `gen_mass_battery.build_specs` ID arithmetic (family-major, RUNGS=("incipient","caricature"), 300/cell).
8. **R23 the whole teacher-share margin sweep** (0.90→0.20 incl. 0.611/0.702/0.298). No script selects thresholds by target coverage; no artifact contains any row.
9. **R32 runtime.**
10. Still-quoted superseded doc numbers: family typing 0.502, sensor 0.26–0.33, onset err ~90/2.0, dense retrieval 1.000.

## B. Artifact ↔ ledger disagreements

- **§2 "+per-family models" column is wrong:** ledger says breakdown 0.883 / delay 0.320; per-family models measure **0.980 / 0.440** (my exact 0.4955 run; `CAUSAL_RANKER_RESULTS.md` agrees). Baseline values were copied into the per-family column.
- **§6 incipient 0.288 vs 0.2838 reconstructed**, quality 0.140 vs 0.1533. No artifact arbitrates.
- **§2 "pooled 0.4595" is `C_no_identity` (10 feats); the shipped 36-feature arm is 0.4579.** §5's label "sensor-only baseline 0.4595" therefore names the no-identity arm.
- Consistent: 0.6636 vs .663571; 0.4760/.476; 0.5169/.5169; 0.5607/.560714; 0.6638/.663809; e2e composed .016 = .8×.020.
- **Seed conflict:** docs say regeneration seed 0 (`CAUSAL_RANKER_RESULTS.md`, `DIAGNOSIS_QUALITY.md`); manifest `master_seed` and `FORCED_MODE_RESULTS.md` lineage say **1**. `stage2-oof.npz` stores only the model seed (0).

## C. Suspicious or incomplete

- `artifacts/` is gitignored with only 23 force-tracked files. **Every new-wave result is untracked**: `causal-ablation.json`, `signal-ablation.json`, `station-ablation.json`, `leakage-robustness.json`, `decomposition.json`, `forced-diagnosis.json`, `onsets.parquet`, `signal-features.parquet`, `oof_identity.parquet`, all 12 mass shards, `metadata.json`, `window_cache/`. Provenance is mtime only.
- Three artifacts post-date HEAD: `forced-diagnosis.json` (15:49), `gate-meta.json` (15:44), `leakage-robustness.json` (15:07). `scripts/eval_forced_diagnosis.py` and `docs/FORCED_MODE_RESULTS.md` are untracked — R31 is uncommitted work.
- `metadata.json` and `ingestion_metadata.json` are byte-identical duplicates.
- Severity metadata is absent from the export while `root_id`/`fault_mask` are populated.
- `tev_shuffle62.json` cites two `.log` files that do not exist.
- `frozen_oof.parquet` is missing from the tree, so `eval_stacked.py`, `fit_calibration.py`, `fit_meta_gate.py`, `fit_ranker_calibration.py` cannot be re-run end-to-end — only their outputs inspected.

## D. Headline claims

- **0.4595 — reproducible but not the production ranker.** It is the no-identity arm (`causal-ablation.json` C, 0.45952). The 36-feature stage-2 model is 0.4579 (npz, hash-verified). Cite deliberately.
- **0.5607 — reproducible and artifact-backed** (`leakage-robustness.json` `attrib50` = 0.560714), from `eval_leakage_robustness.py` with a hardcoded seed-0 perturbation over `oof_identity` + `onsets` + shards, all present. The strongest headline number.
- **0.6952 — numerically verified, lineage claim false.** No script fits per-family models: `_lambdarank_cv` always trains one model per fold across all families, and both `eval_station_features.py` and `eval_leakage_robustness.py` call it once. I reproduced 0.6952 and all seven family values exactly by adding a 7-line outer loop over `fam` around `build(use_station=True)` + `_lambdarank_cv`. Commit the wrapper and the ledger's lineage (`eval_ranker_causal.py`, `eval_station_features.py`) becomes true. Also note §5 lists 0.6952 as the "perfect attribution" row while `leakage-robustness.json` `exact` = 0.6638 — different models, conflated.
- **0.611 / 0.298 — not reproducible.** No artifact, no script; the only archived curve disagrees at the same coverage (cov .60 → risk .313), and it uses teacher-share margins while the served artifact is fit on `rank_nodes` margins.
- **0.4955 — reproducible exactly** (17-feature signal arm, per-family), same missing-script caveat, and its ledger per-family column is wrong (see B).
