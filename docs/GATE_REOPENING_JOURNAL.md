# Gate-reopening research journal (branch `research/gate-reopening`)

## Pre-registered kill bars (per direction, held-5 verify n=665)
PASS = coverage >= 0.10 at selective risk <= 0.30 (point) AND lower 95%
Wilson CI of selective accuracy >= 0.60. Fits on non-held (n=2678) only;
verify on held-5 (ASM1/ASM2/B7P/B9/C6) only. Base rates: fit 0.162, ver 0.215.

## D0 margin (status quo ante) — STRUCK
- Fit tau on non-held -> verify: cov 0.302 @ acc 0.124 (anti-separated).
- Oracle-best threshold ON verify: cov 0.000 — no margin threshold meets
  risk<=0.3 even with verify-peeking. Calibration fixes values, not ordering.

## D3 alternative margins (entropy, top1-vs-mean-rest, gap23, nev, trig_p) — STRUCK
- Single-feature oracle-best on verify: all None except gap23 (cov 0.026)
  and n_down slices (cov 0.026) — nothing near 0.10 coverage.

## D1 per-family thresholds (oracle family = upper bound) — STRUCK
- Whole-slice verify acc: breakdown 0.577 the best, still < 0.70.
- Fit-protocol per-family margin thresholds -> verify: all STRUCK
  (best: spike cov 0.297 @ acc 0.370). Oracle-family breakdown+margin
  oracle-threshold-on-verify: cov 0.496 @ acc 0.721, lo 0.598 — fails the
  lo>=0.60 bar AND peeks at verify AND needs oracle family. Dead.

## D2 correctness meta-model — PASS (struct4 shipped)
- logreg on served features (fit non-held -> held-5): full10 cov 0.153 @
  acc 0.716 lo 0.622 k=102, AUC 0.747. Specs nodown9/struct5/nodown/no-margin
  all PASS (AUC 0.74-0.77) — not a collinearity artifact.
- **Shipped spec struct4** [anchor_down, n_down, nev, n_starved]:
  fit cov 0.048 @ acc 0.719; verify cov 0.111 @ acc 0.743, lo 0.633, k=74.
  Selected verify slice is 74/74 breakdown — the model rediscovers the only
  shippable evidence regime from serve-time observables (no family input).
- Robustness: fit-n=665 control -> held-5 still PASS (full10 cov 0.147 @
  acc 0.735); split-half in-fleet cov 0.078 @ acc 0.714 (coverage thin,
  accuracy holds); bootstrap selective-acc 2.5% = 0.625.
- Caveat: coverage varies by population (0.045-0.153); risk holds (<=0.30)
  everywhere measured. Swap (fit held -> verify fleet): cov 0.086, acc 0.626
  — coverage miss, accuracy still above base.

## D4 conformal/RAPS sets — STRUCK (clean kill)
- Truth-in-candidate-set: fit 0.231 / held 0.338. APS quantile at 1-a=0.7
  is q=2.0 (beyond max cumsum): any set with real coverage = whole candidate
  set. Kill basis is candidate-set recall, not set-size tuning. Sets cannot
  fix a ranker whose candidate set misses truth 70% of the time.

## D5 ranker-evidence upgrades — UNTRIED (why: needs battery joins + retrains)
- CH8 motor-current features, stale-repeat membership, per-family heads.
  Literature supports; cost is a retrain + full re-baseline. Next lever if
  meta-gate coverage proves too thin in deployment.

## D6 trust-gate prefilters — STRUCK as gate, KEPT as mechanism
- keep anchor_down==1: cov 0.044 @ acc 1.000 (29/29 ver; 1.000 on fit too).
  Perfect but cov < 0.10 — a rule, not a gate. Folded into struct4 as the
  anchor_down feature (selected slice anchor_down rate 0.39 vs base 0.044).

## D7 serve-evidence skew audit — DONE (no skew surprise)
- 857 skipped fault eps = 841 no-detector-trigger + 16 no-kept-onset (+600
  clean excluded upstream). Matches 0.800 retrieval exactly. Empty-evidence
  remainder 0. Nev/ncand identical column (r=1.0) — deduped in shipped spec.

## Literature (11 queries)
- Selective classification surveys: risk-coverage/AURC/AUGRC framing; our bar
  is the bounded-improvement formulation (risk<=0.3, max coverage).
- 2510.20242 SC-gap decomposition: monotone post-hoc calibration leaves
  ranking error untouched; "only richer, feature-aware calibrators" reorder
  — exactly what struct4 does (AUC 0.77 from evidence features, margins ~0).
- Chen et al. 2019 white-box meta-model (LR on base-model observables) for
  confidence scoring — direct precedent for logreg correctness head.
- Galil/Goldblum p-NormSoftmax + TS-rank-preservation notes: TS can only
  re-rank via tail-logit accidents — consistent with D0/D3 kills.
- SIRC (SCOD): augment softmax with secondary feature-based scores — same
  pattern as ours (evidence regime augments rank_nodes margin).
- Calibration-transfer-gap paper: source-chosen thresholds silently admit
  ~2x intended risk under shift — motivates our held-5 (unseen-machine)
  verify as the ONLY population that counts.
- Mondrian/class-conditional CP, RC3P: per-class thresholds need per-class
  calibration data; our D1 kill (no family slice >= 0.70) is the empirical
  counterpart.
- Industrial abstention (Agentic4D/CCGA, water-network supervisor, trustworthy
  FD paradigm): abstain as first-class outcome; structured prefilter gates —
  matches our trust-gate + default-closed posture.

## Shipped (single direction)
- `src/gate_meta.py` (loader + features + conf, fail-closed), `scripts/fit_meta_gate.py`,
  `artifacts/gate-meta.json` (SERVE: cov 0.111 @ acc 0.743, lo 0.633, k=74, n=665),
  `src/diagnose.py` opt-in `meta_gate=` path (default None = margin path unchanged),
  `tests/test_gate_meta.py` (11 tests, TDD red->green).
