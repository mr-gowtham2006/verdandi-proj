# Verdandi — System and Setup (technical architecture)

References are `file:line` at branch `main`; numbers not traceable to code or a
measured doc are marked *not established from code*.

## 1. What the system does

Verdandi is a factory-twin diagnostic pipeline: a discrete-event plant twin
emits per-machine telemetry, a frozen detector raises an episode-level alarm,
and a two-stage ranker returns a ranked upstream root cause behind a confidence
gate that may abstain. It sits at ISA-95 Level 3 (advisory, no control authority;
`docs/PROJECT_ARCHITECTURE.md:7`). The problem is the cascade signature of
cellular manufacturing: one root failure fans out into tens of downstream alarms
— starvation downstream, blockage upstream, AGV contention, rework backpressure
— so the machine on the operator screen is usually a victim
(`docs/PROJECT_ARCHITECTURE.md:22-27`).

The claim is deliberately not a modelling claim: detection works (0.800
retrieval at 0.032 clean-fire, `docs/DIAGNOSIS_QUALITY.md:9`) and six feature
arms moved pooled top-1 by ≤0.002, so the binding constraint is observability —
whether the plant records *which station* produced a scrap, reject or defect
(`README.md:11-27`, `docs/PAPER_POSITIONING.md:10-27`).

## 2. The simulator

`src/twin.py` is a hand-rolled SimPy 4.1.2 discrete-event model
(`docs/SIM_SPEC.md:35`; FactorySimPy rejected as API-unfit,
`docs/ARCHITECTURE.md:5`). Topology-A, 26 machines (`src/config.py:17`):

- Line A (6): A0→A1→A2→A7→A8→A9. Line B (7): B0→B1→B2→{B7P,B7S}→B8→B9 with a
  redundant midsection pair. Line C (5): C0→C1→C2→C6→C7. Lines feed an AGV pool
  (cap 3, 4–8 step transit) and SBUF (cap 30) into ASM0→ASM1→INSP0→ASM2; fork
  PKG0→{PKG1,PKG2}; rework ASM2→RWK0→ASM0 capped at 2 passes
  (`docs/SIM_SPEC.md:56-108`, `src/config.py:60-62`, `82`).
- 26 finite FIFO gap buffers, capacities 10–30 (`docs/SIM_SPEC.md:87-96`).

Episodes are T=300 ticks, first CAL_WIN=120 clean (injection forbidden below
120), 15-step warm-up excluded downstream (`src/config.py:14-16`,
`docs/SIM_SPEC.md:118-120`).

Seven fault families (`src/twin.py:111`). Observation-only: spike, bias, drift
add a rectangular, constant or ramp deviation to the *origin's* obs channel only
(`src/twin.py:512-524`); loss drops 10–30% of origin samples and can condemn
held parts (`src/twin.py:573-578`, `602-614`). Physical: delay adds `d` cycle
steps (`src/twin.py:617-622`), breakdown forces DOWN for
`ceil(dur·mttr_mult)` steps (`src/twin.py:473-483`), quality raises the origin
reject rate (`src/twin.py:494-509`). Downstream machines never receive a scaled
copy; propagation is only via WIP, buffers, states and part flags
(`docs/SIM_SPEC.md:196-239`).

Two severity conventions coexist. The 182-row acceptance battery (`26 × 7`,
master seed 777) uses `mag 4–7σ`, `dur 8–25` and a zero-draw hash rung split of
20% incipient (1–3σ) / 80% caricature (4–7σ) (`src/config.py:113-120`,
`130-131`; `src/twin.py:2786-2797`). The measurement battery
`m0b-mass-balanced-v1` has 4200 fault episodes = 7 families × 2 rungs × 300 per
cell, origins drawn uniformly over the 26 machines, plus 600 clean episodes,
seeds from 40000 with clean IDs offset past the fault block
(`scripts/gen_mass_battery.py:48-83`, `docs/m0b_mass_manifest.json`). There
incipient is `mag = 0.5σ` and caricature `4.0σ`
(`scripts/gen_mass_battery.py:59`), duration 8–12 (breakdown 4–7 with
`mttr_mult` 1.1–1.6), onset uniform on `[CAL_WIN, T−dur−5)`
(`scripts/gen_mass_battery.py:65-73`). Determinism is six isolated
`SeedSequence`→PCG64 streams from a fixed 36-child spawn table
(`docs/SIM_SPEC.md:404-438`).

## 3. Observation and sensor model

Per step and machine the exporter writes `obs_<M>` (clamped to base ± 6σ, with
−1/−2/−3σ state offsets for BLOCKED/STARVED/DOWN, `src/twin.py:628-644`,
`src/config.py:88`), `state_<M>`, `tput_<M>` (0/1), `dwell_<M>`,
`tputlag_<M>`, `downrun_<M>` (78 columns), `current_<M>`
(`src/twin.py:647-661`), `wstate_<M>`, and `buffer_<gap>` for the 26 gap buffers
(`src/dataset_export.py:639-679`); one sample per tick, quality per part.

Normalisation is fold-local and obs-only: median/IQR over *clean training rows*,
structural counters passed through (`src/window_dataset.py:46-77`); exporting a
scaler is prohibited (`src/dataset_export.py:122`).

Three per-station accounting channels were added for the paper:
`lost_by_machine_<M>`, `reject_by_machine_<M>`, `defect_by_machine_<M>`
(`src/dataset_export.py:666-676`) — episode totals broadcast across all steps,
incremented in the twin's flow dict (`src/twin.py:1024-1032`, `1148-1156`,
`1484`, `2090-2092`), adding zero RNG draws so obs/state/tput and replay digests
stay bit-identical (`docs/WEAK_FAMILY_DIAGNOSIS.md`, Addendum 2).
`reject_by_machine` covers only the routed alias origins ASM2/RWK0/A9/B9
(`src/twin.py:494-509`).

## 4. Detection layer

The served "frozen sentinel" is a binary HistGradientBoosting classifier over
width-128 windows at stride 8, 23 origin-invariant features, 3-fold GroupKFold
OOF (`docs/WINDOW_GBM_V1_MODEL_CARD.md:6-25`). An episode is *retrieved* when
2 of the last 3 windows exceed threshold (`scripts/eval_e2e.py:46-53`);
**retrieval** is the faulted-episode fraction so confirmed, **clean-fire** the
same over clean episodes (`scripts/eval_e2e.py:58-65`). At 0.6 + 2-of-3:
0.800 / 0.032 on 4200 + 600 episodes (`docs/DIAGNOSIS_QUALITY.md:9`).

An older per-machine statistical detector remains in the attribution path:
`max(q0.99, Q3+1.5·IQR)` fitted per machine on clean calibration steps
(`src/detect.py:22-76`), two-sided exceedance (`src/detect.py:126-156`), and a
fixed `VETO_ASM2` mask admitting the known-noisy ASM2 only at 2× the runner-up
(`src/detect.py:159-167`). Its peak exceedance defines the direction weight
reused as a ranker feature.

## 5. Diagnosis layer

**Candidates.** The product path prunes to a radius-2 both-directions
neighbourhood of the changed set (`src/diagnose.py:433-435`,
`docs/DIAGNOSIS_FLOW.md:32-40`); the measurement path does not — stage 2 scores
all 26 machines per episode as one 26-row query (`scripts/eval_stacked.py:86-97`).

**Stage-1 teacher.** Multiclass HistGradientBoosting over identity-carrying
window features, labels = ground-truth per-window root, 3-fold
StratifiedGroupKFold over episodes (`scripts/train_origin.py:26-52`); per
episode, a majority vote over fired windows plus per-machine mean probability
(`scripts/eval_stacked.py:60-71`, `423-438`).

**Stage-2 LambdaRank.** LightGBM `lambdarank`, truncation 5, num_leaves 7,
min_data_in_leaf 20, lr 0.05, 200 rounds, 20-round early stopping
(`scripts/eval_stacked.py:264-273`). Per (episode, machine) row: teacher share,
max, share rank, share z, top1−share, top2−share, sentinel-fired share, sentinel
agreement (8); onset/state — direction weight (1.0 DOWN origin, 0.6
state/counter, 0.3 residual, 0.1 STARVED-only), DOWN flag, STARVED flag, onset
order (4); plus 26 machine one-hot, 38 total (`scripts/eval_stacked.py:9-37`,
`86-94`). Station accounting adds 6 (counts and episode shares)
(`scripts/eval_station_features.py:75-80`). Label `y=1` only on the ground-truth
root, one positive per query (`scripts/eval_stacked.py:95`). **Top-1** is
per-episode argmax of the OOF score (`scripts/eval_stacked.py:370-377`);
*pooled* counts teacher-silent episodes as misses, *votable-only* restricts to
episodes where it voted (`scripts/eval_stacked.py:300-305`, `378-386`) — hence
0.667 vs 0.461 (`docs/DIAGNOSIS_QUALITY.md:25-30`).

**CV.** Three folds, `StratifiedGroupKFold` with episode id as group and fault
family as stratum, family ids md5-hashed (`scripts/eval_stacked.py:211-224`). No
embargo: windows are built strictly inside an episode, so stride-8 overlap is
intra-episode and episode-disjoint folds share no samples
(`scripts/eval_stacked.py:249-253`).

**Calibration.** Temperature scaling plus Platt on held-out/OOF margins, 15-bin
ECE, coverage curve, threshold picker (`src/confidence.py:13-100`); teacher
window OOF gives T=2.58, ECE 0.246→0.034 (`docs/PROJECT_ARCHITECTURE.md:45`).
Temperature preserves argmax, so calibration never re-ranks.

## 6. Selective prediction

Two margins, never interchangeable.

1. **Possibility-layer margin** — `top1 − top2` over T-rescaled normalised
   `rank_nodes` output mapped through Platt to P(correct)
   (`src/calibration_artifact.py:65-86`). No threshold met risk ≤ 0.30, so the
   shipped gate is CLOSED (`tau = +inf`, coverage 0.0), enforced by the loader
   when the artifact verdict is not SERVE (`src/calibration_artifact.py:3-11`,
   `src/gate_meta.py:88-90`).
2. **Teacher-share margin** — `top1 − top2` over per-machine mean teacher
   probability share within an episode (`scripts/eval_stacked.py:66`). Fit on
   2100 episodes, evaluated on 2100 disjoint: coverage 0.611 at accuracy 0.702,
   risk 0.298 (`docs/WEAK_FAMILY_DIAGNOSIS.md`, margin addendum).

A third, scoped gate scores evidence *structure* — anchor-DOWN, DOWN count,
evidence count, STARVED count — via logistic plus Platt
(`src/gate_meta.py:19-49`): coverage 0.111 at 0.743.

## 7. Data flow

```mermaid
flowchart LR
  A["twin.py run_episode\n26 machines, T=300, seeded"] --> B["battery parquet\n4200 fault + 600 clean"]
  B --> C["window cache\nw=128, stride 8"]
  C --> D["frozen sentinel\nHistGBM, 2-of-3\n0.800 @ 0.032"]
  C --> E["stage-1 teacher OOF\nmulticlass HistGBM"]
  B --> F["onsets\nPELT / state / counter"]
  B --> H["station accounting\nlost/reject/defect"]
  D --> G["stage-2 LambdaRank\n38 + 6 features, 3-fold"]
  E --> G
  F --> G
  H --> G
  G --> I["margin gate\ncoverage 0.611 @ risk 0.298"]
  G --> J["report / stage2-oof.npz"]
  I --> J
```

## 8. Dependencies and runtime

CPU-only, no torch (`README.md:6`). Pinned: simpy 4.1.2, numpy 2.4.6,
pandas 2.2.3, pyarrow 25.0.0, scikit-learn 1.5.0, scipy 1.18.1,
tigramite 5.2.10.1, networkx 3.6.1, psycopg 3.2.4 (`requirements.txt:2-13`).
`lightgbm` is imported by the served ranker (`src/ranker.py:18`,
`src/stage2.py:20`) but is **not declared in `requirements.txt`**; its version is
*not established from code*. Measured wall clock, one laptop: battery 4800
episodes ≈ 9 min, window cache ≈ 3 min, teacher OOF ≈ 5 min, onsets ≈ 10 min,
ranker CV ≈ 1 min per arm, full chain ≈ 30 min (`docs/RESULTS_LEDGER.md:182-186`).

## 9. Novel vs standard — strictly

**(a) Standard, borrowed wholesale.** SimPy discrete-event simulation with
blocking/starving buffers; AR(1)+sinusoid sensor synthesis; quantile/IQR
thresholding; HistGradientBoosting; LightGBM LambdaRank; episode-grouped
stratified CV; teacher-student stacking; temperature/Platt calibration;
margin-thresholded selective prediction. None is a contribution.

**(b) Measurement contribution.** A paired ablation isolating *observability* as
the binding constraint on root-cause ranking: sensor-only 0.4595, realistic 50%
traceability 0.5607, perfect traceability 0.6952, with bootstrap CIs, a family
decomposition (loss 0.138→0.750, quality 0.140→0.913 under exact accounting),
and a leakage-robustness ladder (exact → 50% → 25% → line → binary) showing
magnitude irrelevant and station identity the whole signal
(`docs/WEAK_FAMILY_DIAGNOSIS.md`, Addenda 2–3;
`scripts/eval_leakage_robustness.py:13-18`).

**(c) Station-accounting observable change.** Per-station material accounting as
first-class telemetry — units lost, rejects traced to the producing station,
defects during a quality window — counters costing no RNG draws, leaving signal
channels bit-identical (`src/twin.py:1024-1032`,
`src/dataset_export.py:666-676`). The contribution is the claim that this
observable was missing, not the counters.

## 10. Decisions that materially move the reported numbers

1. Votable-only vs pooled reporting; pooled scores teacher silence as a miss
   (`scripts/eval_stacked.py:378-386`).
2. Severity mixture: incipient at 0.5σ (`scripts/gen_mass_battery.py:59`) drags
   pooled accuracy; caricature 0.631 vs incipient 0.288.
3. Exact vs degraded attribution — 0.6952 needs perfect traceability; 0.5607 is
   the honest number.
4. Binary presence-only accounting ≈ exact counts (0.6636 vs 0.6638).
5. 26 one-hot machine columns let the ranker memorise priors
   (`scripts/eval_ranker_causal.py:11-14`).
6. Which margin the gate uses: possibility-layer (closed, coverage 0.0) vs
   teacher-share (0.611 @ 0.298).
7. Fold count and family stratification of the CV
   (`scripts/eval_stacked.py:211-224`).
8. Sentinel threshold and the 2-of-3 rule, which set retrieval and therefore the
   scored episode population.
9. Excluding B7S and RWK0 from the duty mean (`src/config.py:75`).
10. Estimated rather than oracle onsets; oracle onsets were measured and
    rejected (`docs/DIAGNOSIS_FLOW.md:97`).
