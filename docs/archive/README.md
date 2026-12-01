# Archive — historical records, not current state

Everything in this folder is **deliberately kept and deliberately frozen**.
Nothing here describes how the system behaves today. Read it only to
understand *why* a decision was made, or to find a falsified hypothesis.

**Do not cite anything in this folder as a current capability.**

| Record | What it preserves |
|---|---|
| `ADR-0011-echo-kill.md` | Why the echo channel was killed |
| `ADR-0012-factorysimpy-reject.md` | Why FactorySimPy was rejected as the simulator |
| `ADR-0013-plant-rename-ensemble.md` | The plant-rename ensemble decision |
| `CONTRADICTIONS.md` | The audit of contradictions found across early docs |
| `GATE_REOPENING_JOURNAL.md` | The gate-reopening research log (meta-gate lineage) |
| `m0b_mass_v2_provenance.md` | v2 provenance; the v2 claim is SCOPED to quality/loss |

## Where current state lives instead

| Question | File |
|---|---|
| Every measured number | `docs/RESULTS_LEDGER.md` |
| How the system works | `docs/ARCHITECTURE.md`, `docs/DIAGNOSIS_FLOW.md` |
| What ships and what was struck | `docs/SHIP_STATUS.md` |
| Diagnosis quality history | `docs/DIAGNOSIS_QUALITY.md` |
| Why weak families were weak | `docs/WEAK_FAMILY_DIAGNOSIS.md` |
| Citations for the paper | `docs/RELATED_WORK.md` |
| Paper structure | `docs/PAPER_OUTLINE.md` |

## Rule for future work

When a phase ends, move its planning/spec docs here rather than deleting
them, and add a row above. Deleting the record of a falsified idea is how
a project ends up repeating it.
