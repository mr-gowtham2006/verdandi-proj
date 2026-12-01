# Verdandi — history and evidence lineage

Sources: `git log --all` (625 commits, 2026-09-11 → 2026-12-01), `gh pr list/view`
(#1–#52), `RESULTS_LEDGER.md`, `SHIP_STATUS.md`, `GATE_REOPENING_JOURNAL.md`,
`WEAK_FAMILY_DIAGNOSIS.md`, `CAUSAL_RANKER_RESULTS.md`. All numbers are quoted
from those files. Claims present in PRs but absent from the ledger are marked
**not citable** (§4).

Commits #1–#35 carry real dates; PRs #36–#47 were all merged 2026-12-01 03:33
as one reviewed stack, so their merge date is not their work date.

## Phases

**0. Foundations (09-11 → 10-11, PRs #1–#25).** Kanon docs plus a 32-machine
SimPy twin (`020d7b8`), reshaped to topology-A, **26 machines** (PR #3), with a
proof layer (census/conservation/holdout, PR #5) and a 7-gate CI (PR #6). CH8
current and CH9 energy per unit (PR #8), magnitude ladder (PR #15), split
heads and schema v6 'causal decoupling' (PRs #16–#18). Deliverable: a
deterministic, digest-pinned plant. No diagnostic number yet.

**1. Training repair and frozen battery (11-08, PRs #27–#28).** PR #27 fixed
three defects that would have poisoned every later number: `purge_embargo` was
used as a window **stride** (`04fbafc`), warm-up shipped by default
(`0ca041d`), and detrending was fit on all ticks so a step fault was absorbed
into its own trend (`282f732`). PR #28 froze a hash-pinned 182-fault battery and
measured the rule ceiling: **F1 0.159, 99/182 missed**, all in delay/loss/
breakdown/quality — families that move plant state, never observation
amplitude. Structural gates lifted hits **83 → 128/182**. Conclusion: rules
measure thresholds, not data.

**2. Window-GBM (11-08 → 11-09, PRs #29–#34).** PR #29 reported **window-F1
0.963** on a single-origin (A0) battery — it had learned *(machine, time)*, not
faults. Multi-origin collapsed it to **0.854** (PRs #30/#31), and PR #32 voided
even that: an **episode-ID collision** had made 200 clean episodes faults, so
clean-FP 0.000 was vacuous. Collision-free: **0.846 / 0.990**; PR #33's
deployment harness chose **0.784 @ 0.055 clean-episode FP**. PR #34 committed
the manifests so the numbers became reproducible at all.

**3. Ranker and first diagnosis wave (11-09 → 11-10).** Stage-2 26-way ranking
(`dd690a5`): **pooled 0.458**, votable **0.667** vs teacher **0.654** — the
ranker already matched its teacher. Around it, all struck: sensor stack
0.033–0.067 vs a 0.4 bar, specialists v1/v2/v3 at chance, tev, path layer
(diagnostic only). Calibration landed (ECE 0.246 → 0.034). PR #35 consolidated
this as one draft (closed).

**4. Gated diagnosis (11-24 → 12-01, PRs #36–#48).** Reason-coded operator
card: calibration gate (#36), tev verdict (#37), byte-identical
`report_incident` (#38), faithfulness harness (#39), constrained phrasing
(#40), signed ship scope (#41), measured E2E replacing a derived estimate
(#42), rerank/path verdicts (#43), v2 re-scoped (#44), delay trust gate (#45),
dev/evidence infra (#46–#47). PR #48 refit the gate **on served margins** and
closed it: teacher-space **τ=0.739 was withdrawn**, replaced by **τ=+inf
(coverage 0.000)**. Detection ships (0.800 @ clean-fire 0.032); abstention
ships; the gate does not.

**5. Gate reopened on another signal (PR #49).** One pre-registered kill bar
per direction, seven tested. Only D2 — logistic correctness on four serve-time
observables (`anchor_down, n_down, nev, n_starved`; no truth, scores or family)
— passed: **0.111 coverage @ 0.743 accuracy, risk 0.257, n=665 held-5**.
Opt-in; default stays fail-closed.

**6. Observability was the ceiling (PRs #50–#51).** Root-is-most-deviant in
only **0–7%** of episodes in every per-machine channel; supervised AUC **0.558
(loss)**, **0.446 (quality, below chance)**. Three per-station accounting
counters (counters only, no RNG, digests unchanged) took pooled top-1 **0.4595
→ 0.6638** (+0.2043, CI [+0.1907, +0.2183]), **0.6952** with per-family models.
Then the leakage ablation: **50% attribution 0.5607**, 25% 0.4760, line-level
0.5169, binary 0.6636 ≈ exact 0.6638.

**7. Paper record (PRs #51–#52).** Ledger, related work, outline, positioning,
reproduce runbook. No new measurements.

## 1. Fifteen decisive PRs

| PR | Short title | Merged | Purpose | Headline | Stands? |
|---|---|---|---|---|---|
| #27 | Train hardening | 11-08 | Purge/stride, warm-up, detrend | none (infra) | n/a |
| #28 | Frozen battery + detect | 11-08 | 182-fault hash-pinned battery | F1 0.159; hits 83→128/182 | **not in ledger** |
| #29 | Window-GBM v1 | 11-08 | Supervised window detector | 0.963 / 1.00 | **STRUCK** §9 |
| #31 | Window-GBM v2 | 11-08 | Multi-origin, invariant windows | 0.854 / 0.987 | **void** (#32) |
| #32 | Collision-free battery | 11-09 | Fix episode-ID overlap | 0.846 / 0.990 | **not in ledger** |
| #33 | Windows harness | 11-09 | Metrics, tradeoff, localizers | 0.784 @ 0.055 FP | **not in ledger** |
| #36 | Calibration gate | 12-01 | Stage-2 OOF + τ gate | 0.667; τ=0.739 | 0.667 stands; τ **withdrawn** |
| #37 | Tev verdict | 12-01 | n=60 + shuffle probe | 0.113 (6/53) vs 0.671 | **stands** §3 |
| #42 | Selective E2E | 12-01 | Replace derived 0.214 | 0.020 @ 0.625 | **void** §9 |
| #43 | Rerank + paths | 12-01 | Two variants, then strike | 0.665; Δ+0.000 | 0.665 stands as struck |
| #48 | Wave fixes | 12-01 | Refit gate on served margins | τ=+inf, cov 0.000 | **stands** §7 |
| #49 | Meta-gate | 12-01 | Evidence-regime correctness gate | 0.111 @ 0.743 | **stands** §7 |
| #50 | Station accounting | 12-01 | Fix observability, not model | 0.5607 / 0.6952 bound | **stands** §5 |
| #51 | Leakage ablation + docs | 12-01 | Attribution curve, ledger | 0.5607 @ 50% | **stands** §5 |
| #52 | Positioning + runbook | 12-01 | SOTA stance, reproduction | none (doc) | n/a |

Next by consequence: #44 (v2 **SCOPED**, numbers uncitable) and #45 (delay gate).

## 2. Bugs that changed results

| Bug | Effect | Fix |
|---|---|---|
| `purge_embargo` used as stride | Embargo discarded windows; estimand moved with the setting | `04fbafc` |
| Global detrend over a step | Fault absorbed into its own trend | `282f732` |
| `rec["buffers"]` indexed by machine, not BUFFERS, order | Every `buffer_{M}` read another gap; N=26 hid it | `681ecbc` |
| GT-anchored struct cols (`stale_hold_run`, `reject_flag_count`, `down_run`) in features | Leakage voided identity 0.606, stacked 0.608/0.610, retrieval 1.000 | `136280a` (quarantined to invariant path) |
| Fault/clean episode-ID collision at n=300 | 200 clean episodes were faults; v2 clean-FP vacuous | `cb8a628` + disjointness assert |
| Salted `hash()` in stratified splits | Folds varied per process; all numbers PYTHONHASHSEED-dependent | `afe92a0`, `c24cb9b` |
| Accounting channels would move replay digests | Golden-digest contract broken | `85ed6da`/`1a21067` — keys added to `_DIGEST_SCRUB_FLOW_KEYS` |
| Routing every origin through the sink | Broke `test_rework_quality_scoped_to_origin`; changed what "reject" means | **Reverted** in `1a21067`; observability limited to ASM2/RWK0/A9/B9 |
| Teacher-space gate served on possibility margins | τ=0.739 did not transfer; best served slice 0.232 | `d3a2373` → τ=+inf, CLOSED |

The last is the most consequential: it voided the only end-to-end selective
number (0.020/0.016/0.625) and forced the position that detection ships and
calibration does not.

## 3. Ablations implied

Battery origin (single vs multi: 0.963 → 0.854); window geometry (w32/w128,
unit-norm, 3× density, 16-config sweep all flat); preprocessing (purge mode,
warm-up, masked detrend); feature arms (36 / +causal / no-identity / both, all
±0.002); evidence width (1× vs 3.7× candidates, 0.06 → 0.06); severity
(caricature 0.631 vs incipient 0.288); **attribution regime** (0.6638 / 0.5607 /
0.4760 / 0.5169 / 0.6636); model structure (pooled vs per-family, ±station
features); confidence source (possibility margin vs teacher-share vs meta-gate
features); simulator ambient (breakdown-free vs naturals-ON, which flipped v2
KEEP → SCOPED); and the programme kills (sensor stack, specialists, tev,
rerank V1/V2, teleport, conformal sets).

## 4. Not citable — in PRs, absent from `RESULTS_LEDGER.md`

- **#27/#28:** F1 0.159, AC@1 0.423, 99/182, 83→128/182, train-AUC 0.74–1.00, 19.23% quota.
- **#29:** 0.945 untuned, recall 0.88–1.00, 2.9 ms/window (0.963 citable only as struck).
- **#30/#31:** 0.854, 0.987, per-family 0.69–0.98, per-origin 0.75–1.00.
- **#32:** 0.846, 0.990, 0.86–0.97, 0.82–1.00.
- **#33:** 0.807, 0.784, clean-FP 0.630/0.853/0.055, VUS-PR 0.68, NAB 0.41/0.08/0.58, tuned per-family table, optimism gap 0.039, 7 ms.
- **#36:** pooled 0.461, T=0.168, a=4.355, b=−1.817, τ=0.187, 0.662→0.716 (cov 0.893, risk 0.284), 0.455→0.706 (cov 0.578, risk 0.294), ECE 0.383→0.068, NLL 2.840→2.031, held-5 gate cov 0.490 @ 0.413, VERIFY T=2.58/τ=0.739 cov 0.232 @ 0.044.
- **#37:** family 0.132, shuffled 0.170 / SC 0.094.
- **#42:** 0.015 (3/200) @ 0.333; 0.025 (5/200) @ 0.800.
- **#43:** paths 0.072/0.287 (n=167), 28/167 flips, mean |Δp| 0.033, onset p50 0 / max 128 / family max 32.
- **#44:** ON 0.733 vs OFF 0.694 (cf 0.117 vs 0.093); 0.719 vs 0.680 (cf 0.063 vs 0.080); norm-matched 0.7773/0.7645.
- **#49:** AUC 0.747, full10 0.153 @ 0.716 (k=102), fit 0.048 @ 0.719, bootstrap 2.5% = 0.625, swapped fit 0.086 @ 0.626.
- **#52:** canary 0.461 (ledger has 0.4579/0.4548).

Also outside the ledger though widely repeated: SHIP_STATUS's 0.752/0.753/0.810
strong vs 0.226/0.313/0.412/0.247 weak family split.

## 5. Falsification timeline

| Hypothesis | Tested | Verdict |
|---|---|---|
| Hand rules suffice | #28 | F1 0.159, 99 misses |
| Supervised window detector solves it (0.963) | #29 → #31 | **Struck**: single-origin memorisation; 0.854 |
| Multiclass / hybrid / w32 ensemble | #33 | Killed in-PR (0.795; NAB 0.67/0.63; F1 −0.005) |
| Better ranker over same posteriors | #35/#36 | **Struck**: 0.667 vs 0.70 bar, equals teacher |
| LLM (tev) as decider | #37 | **Struck**: 0.113 vs 0.671, order-invariant |
| Rerank V1/V2 | #43 | **Struck after 2**: 0.667 / 0.665 |
| Path propagation / teleport | #43 | **Struck**: Δ+0.000, flips wash out |
| Family specialists | #35 | **Struck**: 0.000–0.062, three variants |
| Sensor attribution stack | #35 | **Struck**: 0.033–0.067 vs 0.4 |
| Conformal sets | #49 D4 | **Struck**: set recall 0.231/0.338 |
| Per-family & alternative margins | #49 D0/D1/D3 | **Struck**: none reaches 0.10 coverage |
| Correctness meta-model can gate | #49 D2 | **PASS**: 0.111 @ 0.743 (opt-in) |
| v2 physics generalises | #44 | **SCOPED** to quality/loss on clean-fire |
| Wider evidence window | #50 | **Struck**: 0.06 → 0.06 at 3.7× candidates |
| Onset / raw-signal causal features | #50 | **Struck**: zero gain both arms |
| Machine identity load-bearing | #50 | **Struck**: +0.0016, breakdown improves |
| Weak families need better modelling | #50 | **Refuted**: AUC 0.558/0.446 → observability |
| Perfect traceability is the result | #51 | **Demoted**: 0.6952 is a bound, 0.5607 leads |

## 6. Methodology (paper-ready)

Development was measurement-first in a strict sense: no component advanced
until a pre-declared bar existed, and the bar was written before the run that
tested it. The 182-fault battery was frozen and hash-pinned so the test set
could not drift; eval splits were made seed- and process-invariant (`afe92a0`,
`c24cb9b`) so folds could not be re-rolled into a better number; and every
figure acquired a lineage entry naming its script, `n` and seed. When an
artefact proved contaminated — a single-origin battery that rewarded
memorisation, a GT-anchored feature block, a fault/clean ID collision, a gate
fitted in teacher space and served in possibility space — the number was
withdrawn, not adjusted. The project keeps a struck ledger: hypotheses
proposed, measured and killed, each with its kill number. That table became a
section of the paper rather than an appendix of embarrassments.

The second habit is adversarial self-review. Every wave ran a fixed review pass
whose findings were treated as first-class work: the delay trust gate, the
faithfulness harness, the phrasing verifier and the gate-reopening study all
exist because a reviewer asked what would falsify the current claim. The
gate-reopening journal is the clearest instance — seven directions, each with a
pre-registered PASS/STRUCK criterion, six struck, one shipped opt-in and fenced
off from the default path. The leakage ablation follows the same logic: instead
of defending 0.6952, the team degraded its own observable (50% correct
attribution, then 25%, then line-level, then binary presence) and published the
curve with the admission that binary presence already matches exact counts. The
number the paper leads with is the one that survived the team's attempts to
break it.
