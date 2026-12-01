# SOTA external-validity benchmark: frozen Verdandi detector head on SWAT 2015

## Dataset + access path
- **SWAT (Secure Water Treatment, Dec 2015, 11 days, 51 tags)** via Kaggle mirror
  `vishala28/swat-dataset-secure-water-treatment-system` (v3, downloaded 2026-12-01
  with `kagglehub dataset_download`; 101 MB zip; no credentials beyond a Kaggle account).
  iTrust original requires a request form; this mirror is the obtainable path.
- Mirror layout is label-split (`normal.csv` 1,387,098 rows incl. 495,000 exact-duplicate
  rows; `attack.csv` 54,621 rows; `merged.csv` label-concatenated, NOT time-ordered).
  Reconstructed timeline by parsing `Timestamp` (%d/%m/%Y %I:%M:%S %p), sorting, deduping:
  **946,719 unique 1 Hz ticks, 2015-12-22 16:00 → 2016-01-02 14:59, 54,621 attack ticks
  in 35 contiguous segments** (lengths 101–1,690 ticks, plus one 35,900-tick ≈10 h
  segment on 31/12 01:17→11:15 — almost certainly a mirror label artifact; kept in
  primary, sensitivity noted).
- Per-attack target/stage labels are NOT in the mirror (no attack list) → **no AC@1
  claim possible**; attribution reported descriptively only.

## Mapping assumptions (fixed, documented, no tuning)
- Twin expects 26 per-machine continuous obs. SWAT has 25 continuous sensors
  (FIT/LIT/AIT/DPIT/PIT) → mapped in stage order onto roster slots A0..ASM2
  (so the frozen `ASM2` veto falls on PIT503 — code-identical veto kept).
  26th slot (RWK0, the standby-excluded machine) ← MV101 ternary valve (near-inert).
  Binary actuators excluded (twin obs are continuous; documented).
- `suppress` (DOWN steps): None — SWAT has no state channel (documented).
- Calibration mirrors twin protocol: trailing 120 normal ticks (CAL_WIN=120),
  refit at most every 300 ticks (twin episode length). Frozen hyperparams:
  q_high=0.99, thr=max(q99, Tukey fence), veto margin 2.0, lat_gate=3 ticks.
- Threshold NUMBERS are domain-calibrated (twin obs units ≠ physical units; literal
  twin numbers cannot transfer). Method + operating-point SHAPE frozen; nothing tuned.

## Measured numbers (n=35 segments / 946,719 ticks, deterministic, seed-free detector)
Rolling deployment-realistic protocol (`run_fullspan.py`, lineage: base
`m0b-t-build` @ dfd2839, code `twin-2.5.0-topology-A`):
- Segment hit: **35/35 any-fire; 34/35 within frozen lat_gate=3 ticks; 35/35 ≤60 ticks;
  median latency 0 ticks (0 s)** — detection recall transfers perfectly.
- Point-wise full timeline: **P=0.060, R=0.999, F1=0.113** (tp=54,548, fp=852,905,
  fn=73). Per-tick false-alarm rate on normal ticks ≈ **0.956**.
- Clean-fire: **200/200 normal 300-tick windows fire** (rate 1.00).
- Sensitivity: per-segment exact-trailing-cal variant gives hit@3=23/35 (vs 34/35
  rolling) — operating point is fragile to calibration staleness; both variants 35/35 any-fire.
- Attribution (descriptive, NOT vs ground truth): top-1 peak-margin stage histogram
  P1:14, P4:9, P3:8, P5:4, P2/P6:0. Giant segment top-1: LIT401 (P4 tank level).

## Verdict vs twin-battery numbers (32-fault F1 0.725, AC@1 0.8125; retrieval 0.80 @ clean-fire 0.032)
- **Recall transfers UP, operating point transfers DOWN (net: down).**
  SWAT segment recall 1.00 / point recall 0.999 beats the twin battery's recall
  component, but frozen operating points do NOT control false alarms on physical data:
  F1 0.11 vs 0.725, clean-fire 1.00 vs 0.032.
- Root cause: twin obs are stationary within an episode so q99/Tukey fences hold;
  SWAT 1 Hz signals are cyclostationary (tank sawtooths, diurnal drift) → a 120-tick
  fence is violated ~95% of ticks. Same failure mode the paper already discloses
  (M0b detector-sensitivity open item).

## What the paper may legitimately claim
- "The frozen quantile/IQR detector head (q99+Tukey, veto 2.0, lat_gate 3, no retuning)
  fired on all 35 SWAT-2015 attack segments (median latency 0 s, n=35, Kaggle mirror v3,
  26-channel stage-order mapping) — but at ~0.96 per-tick FAR (point-wise F1 0.11),
  so cross-domain threshold transfer remains open; SOTA comparison is on recall/latency
  only, not on controlled-FAR detection or attribution (no per-attack target labels
  in the public mirror)."
- May NOT claim: SOTA F1/precision win, AC@1 transfer, or clean-fire parity.

## Artifacts (all in /tmp/sota-benchmark/, none in repo)
`swat_labels.parquet`, `swat_numeric.parquet`, `run_sota.py`, `run_fullspan.py`,
`swat_results.json` (per-segment protocol), `swat_fullspan.json` (primary numbers).
Repo untouched (read-only import of `src.detect`); compute <10 min; downloads ~100 MB (<2 GB).
