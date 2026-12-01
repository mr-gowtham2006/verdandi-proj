# Is the stale-hold result a problem? What is the actual issue?

Date: 2026-12-01. Sources: the twin's injection code, the domain-review
probe, and the sensor-fault literature (SearXNG).

---

## 1. What the twin actually injects

The loss family is defined in `docs/SIM_SPEC.md` as "10–30% observation drops
at origin + carried-part flag drops". In `src/twin.py:1023` the drop is
implemented as:

```python
if lspec is not None and shared["drop"].random() < lspec["drop_rate"]:
    val = obs_row[t - 1] if t > 0 else val   # drop: stale-hold
    lbm[name] = lbm.get(name, 0) + 1          # per-station material loss
```

Two different faults are therefore bundled under "loss":

1. **Observation dropout / stale-hold** — the sensor sample is replaced by the
   previous value. This is a *sensor data-quality fault* (stuck/frozen channel).
2. **Material loss** — a unit is dropped and counted in `lost_by_machine`.
   This is a *process fault*.

The paper treats "loss" as a process fault and claims the telemetry does not
record where it originated. The first mechanism is recorded, by construction:
the origin's `obs` channel goes stale.

## 2. What the probe measures

`stale(m) = mean_t [obs_m(t) == obs_m(t-1)]` over the post-calibration window.
No labels, no clean prefix, no fault interval, no fitted model.

| Battery | Loss strict top-1 | Quality strict top-1 |
|---|---:|---:|
| Original (seed 0) | **0.870** | 0.047 |
| Second configuration (seed 1) | **0.858** | 0.033 |

The root achieves the maximum in 100% of episodes. This is not a model result;
it is a standard **stuck-at / frozen-sensor** statistic. The literature calls
this a data-centric sensor fault (stuck-at), and it is the first check in
sensor-validation pipelines [1], [2], [3].

## 3. Is it a leak or an artifact?

**Not a label leak.** It is computed per machine from the recorded channel, with
no ground-truth index. The repo's earlier version of this statistic was banned
because it was computed at `root_idx` (`src/dataset_export.py:583`); that ban was
correct for that implementation, but deleting the statistic instead of repairing
it per machine was an over-correction (`src/window_dataset.py:16`).

**But it is a construct-validity problem.** The feature detects the *simulator's
loss mechanism* (stale-hold), not material loss. In a real plant:

- a stuck/frozen transmitter is a **sensor fault** (single variable, no process
  deviation);
- a lost unit is a **process fault** (material flow, genealogy, scrap);
- they have different causes and different fixes.

The literature separates them explicitly: a sensor fault is a single-variable
false indication, while a process fault is multivariable coordination that
propagates [4], [5]. The twin's loss family is the former; its
`lost_by_machine` counter is the latter.

## 4. What is actually broken in the paper

1. **The claim "loss is unrecorded" is false.** The observation channel records
   the dropout as a stale value. The ranker's 24 summaries (mean/max/std) cannot
   express run length, and the flattened 180×8 GBDT cannot construct a
   run-length interaction from 600 episodes. The 0.497 "raw window" AUC is a
   statement about that estimator, not about the information content.
2. **The paper conflates sensor dropout with material loss.** The
   `lost_by_machine` counter is the material-loss record; it is non-zero at the
   root in 71% of loss episodes, not 100%, because the assembly/inspection path
   does not increment it. The reported loss ceiling 0.750 decomposes as
   `0.71×1.000 + 0.29×0.138`, i.e. a perfect indicator when present and absent
   otherwise. That is an exporter gap, not a physical ceiling.
3. **The "three counters" claim is overstated.** Measured root-nonzero rates:
   `lost` 0.710, `defect` 0.907, `reject` **0.033**. `reject` is nearly inert,
   because quality is routed through the origin-scoped aliases while most quality
   faults are injected elsewhere. One strong counter, one partial, one inert.
4. **The 50% attribution headline is an upper bound on a zero-background,
   root-only, episode-total observable.** The counters are zero at every
   non-root station and in every clean episode. Uniform scattering dilutes
   counts but does not reassign identity; the topology-aware 0.541 is better,
   but still not a realistic background-scrap model.
5. **The second configuration is a sensitivity check, not a replication.** Same
   graph, same families, same injection code. It varies buffer caps and AGV
   priority. Rename it.

## 5. What survives

- **Quality** is the genuine genealogy/observability case: stale-hold 0.047,
  separability 0.547, and the producing station is not recorded at inspection.
  The defect counter (0.907 at root) is the genealogy signal; `reject` is not.
- **Delay** is a timing/representation case: 0.875 with a window model, 0.323
  deployed, 0.045 with a single-channel change-point detector.
- **Breakdown** is categorical; **bias/drift/spike** are amplitude.
- The accounting ladder, binary≈exact, topology-aware 0.541, and the
  falsification record remain valid.

## 6. What the literature says to do

1. **Stuck-at/frozen sensor detection is a first-class validity check**, not a
   model feature to delete. Standard tests: consecutive identical samples,
   flatline windows, run length, missing-data masks [1], [2], [3].
2. **Separate sensor faults from process faults.** Sensor faults are
   single-variable false indications; process faults are multivariable and
   propagate. Integrated frameworks use reconstruction-based contribution,
   Bayesian networks, or residual subspaces [4], [5], [6].
3. **Diagnose under missing/dropout observations.** Missing sensor data is a
   known IIoT problem; robust diagnosis uses masking, imputation, or
   observation-aware models [7], [8].
4. **Sequence models for temporal signatures.** A TCN/GRU over the 180×8 window
   can represent run length and arrival order; a flattened GBDT cannot.
5. **If the task is material loss, inject/measure it physically.** Fix the
   `lost_by_machine` exporter gaps in `_asm_mid_process`/`_insp0_process`, add
   background scrap, and evaluate per-counter coverage. Do not use a stale-hold
   sensor fault as a proxy for material loss.

## 7. Recommendation for the paper

Reframe as a **representation / sensor-validity audit**, with three levers:

| Family | Signature | Lever | Result |
|---|---|---|---|
| Loss | stale-hold (sensor dropout) | per-machine validity feature | 0.870 / 0.858 |
| Quality | absent at the producing station | station-level genealogy | 0.5607 at 50% |
| Delay | arrival order | timing/window model | 0.875 |
| Breakdown | state transition | categorical | 0.887 |
| Bias/drift/spike | amplitude | deviation features | 0.58 |

The thesis becomes: *the ceiling is the representation of the recorded signal,
not model capacity.* Loss is recorded but not in the ranker's representation;
quality is not recorded at the producing station; delay is only in the arrival
order. That is more interesting, more honest, and directly actionable.

Alternatively, re-inject loss as **material loss** (parts dropped, no sensor
stale-hold), fix the exporter gaps, and keep the genealogy story for both loss
and quality. That is a different paper, but it would make the 0.5607 headline
about traceability rather than a sensor-validity feature.

Do not submit the current "loss and quality are unrecorded" claim.

## References

[1] I. Samy, I. Postlethwaite, D.-W. Gu, "Survey and application of sensor fault
detection and isolation schemes," *Control Engineering Practice*, 2011.
doi:10.1016/j.conengprac.2011.03.002.

[2] "Sensor data quality: a systematic review," *Journal of Big Data*, 2020.
doi:10.1186/s40537-020-0285-1.

[3] "Fault Detection and Diagnosis Methods for Sensors Systems: a Scientific
Literature Review," *IFAC-PapersOnLine*, 2023.
doi:10.1016/j.ifacol.2023.10.1749.

[4] J. Zhang, W. Luo, Y. Dai, "Integrated Diagnostic Framework for Process and
Sensor Faults in Chemical Industry," *Sensors* 21(3):822, 2021.
doi:10.3390/s21030822.

[5] "Simultaneous Sensor and Process Fault Detection and Isolation in
Multiple-Input–Multiple-Output Systems," *IEEE Systems Journal*, 2014.
doi:10.1109/jsyst.2014.2307632.

[6] N. E. ElHady, J. Provost, "A Systematic Survey on Sensor Failure Detection
and Fault-Tolerance in Ambient Assisted Living," *Sensors* 18(7):1991, 2018.
doi:10.3390/s18071991.

[7] "Fault Detection and Classification in Industrial IoT in Case of Missing
Sensor Data," *IEEE Internet of Things Journal*, 2021.
doi:10.1109/jiot.2021.3116785.

[8] "Resilient fault diagnosis under imperfect observations — A need for
Industry 4.0 era," *IEEE/CAA Journal of Automatica Sinica*, 2020.
doi:10.1109/jas.2020.1003333.
