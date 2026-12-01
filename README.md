# Verdandi — every factory alarm ships with its proof

![Python](https://img.shields.io/badge/python-3.14-blue?logo=python)
![SimPy](https://img.shields.io/badge/simpy-4.1.2-green)
![React](https://img.shields.io/badge/react-19-61dafb?logo=react)
![CPU-only](https://img.shields.io/badge/compute-CPU--only-orange)
![Status](https://img.shields.io/badge/status-CONDITIONAL_GO-yellow)

A 26-machine factory twin where every alarm arrives with a ranked upstream cause, a why-explanation, and a seeded replay proving it, on one CPU laptop in under 10 minutes.

**Status: measured, scoped.** Detection ships (retrieval 0.800 @ clean-fire 0.032).
Diagnosis was rewritten this wave: most of the failure was **observability, not
modelling** — see `docs/RESULTS_LEDGER.md` and `docs/WEAK_FAMILY_DIAGNOSIS.md`.

Headline numbers (all MEASURED, lineage in `docs/RESULTS_LEDGER.md`):

| Layer | Number |
|---|---|
| Detection (frozen sentinel) | 0.800 retrieval @ 0.032 clean-fire |
| Ranking, sensor-only | 0.4595 pooled top-1 |
| Ranking, realistic traceability (~50% attribution) | **0.5607** |
| Ranking, perfect traceability (upper bound) | 0.6952 |
| Selective gate (teacher-share margin) | coverage 0.611 @ risk 0.298 |
| Weak families | loss 0.138 -> 0.472, quality 0.140 -> 0.417 (realistic) |

The 0.6952 figure requires perfect per-station traceability and must never be
quoted alone. `docs/RESULTS_LEDGER.md` is the single source of truth for numbers.

## Quickstart (CPU-only)

```bash
docker compose up --build        # web viewer at http://localhost:19104, api on :8000
python -m pytest tests/ -m "k1 or k2 or k3 or k4 or k5 or battery" -n auto -q
python scripts/check_gates.py --csv artifacts/battery.csv
bash demo/run.sh                  # headless alarm-lifecycle check, seed 777
```

Ports come from `.env` (`WEB_PORT=19104`, `API_PORT=8000`). The frontend runs `npm --prefix frontend run gates` plus `pytest services/sim_bridge/tests -q` (see `docs/FRONTEND.md`).

## Architecture

Batch pipeline, single laptop, CPU-only:

`Twin -> Detect -> Veto-mask -> Walk -> Narrate+Verify -> Replay -> Waterfall UI + viva trail`

Hand-rolled SimPy twin, per-machine quantile/IQR detection, fixed ASM2 veto-mask, depth<=3 walk, template+verifier narration with chain-cards fallback, subgraph-only seeded replay, React/Zustand waterfall viewer. Full story in `docs/MDA.md` (CIM/PIM/PSM views) and `docs/ARCHITECTURE.md`.

## Data contract

Schema v6, `CODE_VERSION=twin-2.5.0-topology-A` (`src/config.py`). 26 machines x 300 ticks per episode, calibration window 120, warmup 15. Offline store is Parquet, there is no SQL database. Live transport is SSE tick frames from the FastAPI bridge. Frozen tick/header keys in `services/sim_bridge/SCHEMA.md`.

## Testing

300+ tests across 34 files in `tests/`, markers `k1-k5/battery/adversarial/mutation` (`pytest.ini`). CI runs lint-type, battery with 80% coverage floor, brutal gates (`scripts/check_gates.py`), 10/10 hostile-input rejection, and mutation non-vacuity (see `docs/CI.md`). Viewer has its own vitest suite (`frontend/package.json`).

## Docs map

**Start here**

| Doc | One line |
|---|---|
| `docs/RESULTS_LEDGER.md` | **Every measured number**, with lineage and status. Single source of truth. |
| `docs/PAPER_OUTLINE.md` | Claims mapped to evidence; the paper's skeleton. |
| `docs/RELATED_WORK.md` | Citations grouped by the claim each supports. |
| `docs/PAPER_POSITIONING.md` | Thesis, SOTA comparison with fairness grades, what we do NOT claim. |
| `docs/REPRODUCE.md` | Exact commands to regenerate every number (~35 min). |
| `docs/DIAGNOSIS_FLOW.md` | How the diagnosis layer works. |
| `docs/ARCHITECTURE.md` | Pipeline, contracts, ATAM scenarios. |
| `docs/SIM_SPEC.md` | Normative 26-machine plant spec (topology-A). |

**Research records (this wave)**

| Doc | One line |
|---|---|
| `docs/WEAK_FAMILY_DIAGNOSIS.md` | Why loss/quality failed, the accounting fix, and the leakage ablation. |
| `docs/DECOMPOSITION_RESULTS.md` | Retrieval vs reranking decomposition (incl. a withdrawn tautology). |
| `docs/CAUSAL_RANKER_RESULTS.md` | Six-arm feature ablation, per-family models. |

**Specs and process**

| Doc | One line |
|---|---|
| `docs/SRS.md` / `docs/SDD.md` | IEEE 29148 requirements / IEEE 1016 design. |
| `docs/MDA.md` | CIM/PIM/PSM models with Mermaid. |
| `docs/TEST_PLAN.md` / `TEST_CASES.md` | IEEE 829 plan, TC-001-011. |
| `docs/SHIP_STATUS.md` | What ships, what abstains, what was struck. |
| `docs/DIAGNOSIS_QUALITY.md` | Diagnosis quality history and lineage. |
| `docs/CI.md` | Pipeline gates. |
| `docs/FRONTEND.md` | Twin viewer spec. |
| `docs/LOCAL_DOCKER.md` | How to build and run the stack. |
| `docs/archive/` | **Frozen history.** Decisions, contraditions, superseded provenance. Never cite as current. |

## Roadmap

| Milestone | Scope (`PLAN.md`) | Status |
|---|---|---|
| M0 | Echo-aware attribution to F1>=0.85 | done (killed per ADR-0011, rescoped) |
| M0b | Detector sensitivity, missed-fault analysis first | in progress |
| M1 | Detection hardening, quantile-refit artifact | backlog |
| M2 | Narration + model wiring, grounding>=95% | backlog |
| M3 | Replay + demo harness, 0-diverge + <600s | backlog |
| M4 | Waterfall UI + viva trail | backlog |
| M5 | Viva dry-run + calibration | backlog |

## Scope boundaries

Fixed-per-semester topology; drift/noise/trust curve unmeasured. Real-plant drift, noise, and wear beyond the twin's models are unmeasured and no operator trust curve is claimed (see `docs/SIM_SPEC.md` section 13.4). No live stream, no blind discovery, no pretrained weights, no GPU-dependent demo, no safety-clearance authority.

## Links

- GitHub: https://github.com/BlackPool25/Verdandi
- Linear: Verdandi project (team PRISSUE, milestones M0-M5)
- Playbooks: `docs/LINEAR_PLAYBOOK.md` (team habits), `docs/CI.md` (brutal gates)
