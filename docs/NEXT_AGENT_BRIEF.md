# NEXT-AGENT BRIEF — current state

Paste this to the next agent. Keep it short; the detail lives in the docs
it points to.

---

You are taking over Verdandi, a 26-machine factory digital twin whose job
is to attach a *proven* upstream cause to every alarm.

## Read these first, in order

1. `docs/RESULTS_LEDGER.md` — **every measured number**, with lineage.
   If a number is not there, it is not citable.
2. `docs/PAPER_OUTLINE.md` — claims mapped to evidence; the paper skeleton.
3. `docs/RELATED_WORK.md` — citations grouped by claim.
4. `docs/DIAGNOSIS_FLOW.md` and `docs/ARCHITECTURE.md` — how it works.
5. `docs/SHIP_STATUS.md` — what ships, what abstains, what was struck.

Do **not** trust `docs/archive/` for current state. It is frozen history.

## Where the project actually stands

Detection is solved: frozen sentinel, 0.800 retrieval at 0.032 clean-fire.
Diagnosis was the problem, and this wave found out why.

| Layer | Number |
|---|---|
| Ranking, sensor-only | 0.4595 pooled top-1 |
| Ranking, realistic traceability | **0.5607** |
| Ranking, perfect traceability | 0.6952 (upper bound — never quote alone) |
| Gate (teacher-share margin) | 0.611 coverage @ risk 0.298 |

The finding: the battery recorded **no machine-level root signal** for
loss (AUC 0.558) or quality (AUC 0.446). Adding three per-station
accounting channels (lost / reject / defect) fixed it.

## Things that are settled — do not re-litigate

- Onset-derived causal features: measured zero gain.
- Raw-signal lagged features: measured zero gain.
- Machine one-hot identity: measured worthless (+0.0016).
- Widening the evidence window: measured zero accuracy change.
- Rerank variants, tev-as-decider, specialists, sensor stack, teleport:
  all struck. See the ledger in `SHIP_STATUS.md`.

If you want to retry one of these, you need a *new mechanism*, not a new
hyperparameter.

## Open items, in order of value

1. **Gate at realistic attribution.** The 0.611-coverage figure is still
   perfect-attribution. Re-calibrate at 50%.
2. **Second seed** on the headline triad (everything is seed 0).
3. **Delay family** — 0.433, the only weak family left.
4. **Leakage honesty in writing** — binary presence equals exact counts, so
   the observable is close to a station-level fault indicator. Say so.

## Working rules

- Every claim needs a number or a citation.
- Label every number MEASURED / DERIVED / ASSUMED with lineage.
- Never lead with an upper bound.
- Prefer killing a hypothesis to shipping it. The struck ledger is a
  feature of the paper, not an embarrassment.
- Counters and observables are additive only if RNG draws are untouched
  and replay digests stay bit-identical (`_DIGEST_SCRUB_FLOW_KEYS`).
- Verify in containers: `docker compose build api web && docker compose up -d`,
  then `docker exec verdandi-api-1 python -m pytest ...` /
  `docker exec verdandi-web-1 npx vitest run`.
