# Gap analysis — what can carry the paper, what cannot

Basis: `02_claims_ledger.csv`, `01_understanding/*`, and the four approved
verification runs (in progress). Status as of 2026-12-01.

---

## 1. Claims strong enough to headline

| Rank | Claim | Why it survives | Status |
|---|---|---|---|
| 1 | **0.5607 at realistic 50% traceability** | Scripted, one seed, all inputs in `artifacts/`, paired degradation ladder, no oracle assumption | verified |
| 2 | **Two families are unlearnable from sensors** (loss/quality; AUC 0.558/0.446 at n=60, re-running at n=600) | Three independent probes: root-is-most-deviant 0–7%, supervised AUC ≈ chance, six feature arms ≤0.002 | needs-rerun (upgrading) |
| 3 | **The fix is observable, not model** (0.138/0.140 → 0.750/0.913 exact; 0.472/0.417 at 50%) | Same harness, same CV, same features plus 6 columns; bootstrap CI excludes zero | verified |
| 4 | **Binary presence ≈ exact counts** (0.6636 vs 0.6638) | Deliberately unflattering; pre-empts the leakage objection | verified |
| 5 | **Station identity is the signal** (line-level 0.5169, 25% 0.4760) | Monotone degradation curve; mechanism is clear | verified |
| 6 | **Six feature arms move top-1 by ≤0.002** | Four-arm and three-arm ablation JSONs; causal/identity/window/rerank all struck | verified |
| 7 | **Perfect-traceability upper bound 0.6952** | Re-measured exactly with a committed runner; clearly labelled as a bound | verified |
| 8 | **Severity explains the pooled number** (caricature 0.632 / incipient 0.284; n=2100 each) | Re-derived from the mass battery; not the 182-row battery | verified |
| 9 | **Selective gate** (0.611 coverage @ 0.30 risk) | Reproduced to ±0.005; operating point is a product decision, stated | verified |

**Do not headline:** SWAT (recall transfers but the operating point collapses and
the twin baseline is 32-fault), the 0.6952 bound, the gate (sensor-only), or any
votable-only number without its denominator.

---

## 2. Claims that are weak or need re-framing

| Claim | Problem | Fix |
|---|---|---|
| AUC 0.558 / 0.446 | n=60 per family in the original probe; "below chance" on 60 episodes is fragile | Re-run on 600/family; if 0.446 persists, say "not distinguishable from chance" and give the CI |
| 0.6952 / 0.4955 lineage | No committed script; ledger cited one that does not train per-family models | **Done:** `paper/figures_src/verify_headline.py` reproduces 0.6952 and all 7 family values. 0.4955 is a different feature arm and does not reproduce (0.4907); drop 0.4955 |
| +0.0314 "per-family on top" | Composed from two separate runs, not a paired bootstrap of the combined arm | Label DERIVED, or replace with the measured gap 0.6952 − 0.6638 = 0.0314 and no CI |
| 0.4595 vs 0.4579 | Different feature arms; README implies one ladder | Use 0.4595 as the baseline, footnote 0.4579 as the stage-2 OOF |
| Gate 0.611 @ 0.298 | Sensor-only ranker, not 50% attribution; the positioning doc calls it "perfect-attribution", which is wrong | State "sensor-only ranker, 2100/2100 held-out"; do not mix with 0.5607 |
| SWAT 35/35 / F1 0.113 | Artifact lives in `/tmp`, compares to the 32-fault 0.725 baseline, per-tick FAR 0.956 | Move the artifact into the package; report as a recall/calibration dissociation, not a transfer success |
| Delay 0.433 | No mechanism given beyond "incipient ceiling" | Add a short analysis: delay propagates as arrival shift; the anchor is downstream, and direction features cannot separate root from same-path upstream machines |
| Severity table | Ledger gives no n; the numbers come from the mass battery's rungs, not the 182-row battery | Report n=2100 per rung; cite the re-derivation |

---

## 3. Baselines a reviewer will demand (currently missing)

This is the biggest hole. The paper reports 0.4595 but no trivial baselines.
A reviewer will ask: *is 0.4595 better than a heuristic?* We need, on the same
4200 episodes and the same metric:

1. **Random** — 1/26 = 0.0385 (analytic).
2. **Most-deviant machine** — argmax of the deviation score already computed for
   the ranker. Expected ≈0.04–0.07 from the root-is-most-deviant result.
3. **Last alarm / anchor machine** — the machine whose onset is latest (the
   naive operator heuristic). Expected to do well on breakdown, poorly elsewhere.
4. **Most-down machine** (max `downrun`/DOWN fraction).
5. **Family prior** — most frequent root per family (a label-prior baseline that
   upper-bounds what a non-observational model can learn from family alone).
6. **Teacher-only** — the stage-1 vote without stage-2 reranking (0.654 votable;
   pooled unknown).

If the ranker does not beat (2)–(5) by a clear margin, the 0.4595 headline is
not defensible and the paper must say so. **Cost: ~5 min. Value: very high.**

---

## 4. Prioritised extra experiments (cost vs value)

| ID | Experiment | Cost | Value | Decision |
|---|---|---|---|---|
| E1 | Per-family + station 0.6952 with committed runner | 4 min | High — closes an unverifiable headline | **done** |
| E2 | Separability AUC on 600/family (replaces n=60) | 8 min | High — the paper's central mechanism | **running** |
| E3 | Severity + gate persisted as JSON | 2 min | Medium — reproducibility | **running** |
| E4 | Second CV seed on baseline/station | 4 min | Medium — single-seed objection | **running** |
| E5 | Trivial baseline suite (six baselines) | 5 min | **Very high — reviewer-demanded** | recommend |
| E6 | Paired bootstrap CI for the 50%-attribution delta (+0.1012) | 2 min | High — the headline delta has no CI | recommend |
| E7 | Delay-family mechanism analysis (deviation + direction) | 5 min | Medium — turns 0.433 from a hole into a finding | recommend |
| E8 | 50%-attribution gate curve | 4 min | Low — optional, distracts from the thesis | defer |
| E9 | Third seed | 4 min | Low — two seeds is enough for a workshop | defer |
| E10 | Full SWAT artifact import + rerun | 10 min | Medium — moves C5 from "outside repo" to citable | recommend if time |

**Recommended set: E5 + E6 + E7 (+E10 if cheap).** E5 is non-negotiable; without
it the headline is a number without a reference class.

---

## 5. What the paper must NOT do

- Lead with 0.6952, or call it a result rather than a bound.
- Compare 0.5607 to microservice retrieval (98–100%) or TEP accuracy (~0.90).
- Cite the 99.4% LLM-agent number without reading its benchmark; if it appears,
  it must be framed as a different task and verified.
- Present the 0.611 gate as end-to-end coverage (clean episodes abstain).
- Present binary-presence and exact-count results as independent evidence.
- Hide the delay family or the 0.4595-vs-0.4579 distinction.
- Use `n=109,200` as the sample size (pseudoreplication; the unit is the episode).
