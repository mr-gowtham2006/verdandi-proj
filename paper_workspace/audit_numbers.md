# Numbers audit — "From Alarms to Origins"

Auditor: numbers-only, read-only. No paper file was modified.

**Audit basis.** `paper/main.tex` + `sections/*.tex` snapshot taken 2026-12-01 16:30:53 IST
(md5 `regimes 642a6a87…`, `introduction c751cf07…`, `testbed 987d218e…`, `abstract a6c5dbc0…`,
`traceability 19e1e1da…`, `selective 32ba1173…`, `threats 7189c9d5…`, `conclusion 9afcc823…`),
and `main.pdf` (built 16:30:38, newer than every `.tex`, so PDF == source at snapshot).
Note: `sections/regimes.tex` was edited at 16:29 (severity paragraph) and `testbed.tex` at 16:32
(MRR wording) by another agent while this audit ran; both changes are reflected below. Every
finding below was re-checked against the snapshot, not the pre-edit text.

Sources of truth used, in priority order: `artifacts/station-ablation.json`,
`artifacts/leakage-robustness.json`, `artifacts/causal-ablation.json`,
`artifacts/signal-ablation.json`, `paper_workspace/experiments/{headline_verification,separability,deep_checks}.json`,
`docs/RESULTS_LEDGER.md`, `docs/DECOMPOSITION_RESULTS.md`, `docs/DIAGNOSIS_QUALITY.md`,
`artifacts/window_config.json`. `02_claims_ledger.csv` was used as a cross-check but is itself
wrong in one place (see M2).

---

## 1. Every numeric claim (paper location | value as written | source value | match? | note)

### Abstract (`sections/abstract.tex`)

| # | Location | As written | Source value | Match | Note |
|---|---|---|---|---|---|
| A1 | abstract L4 | 26-machine twin | 26 (`window_config.json n_machines`) | OK | |
| A2 | abstract L6 | 0.800 retrieval | 0.800 (`DIAGNOSIS_QUALITY.md:9`, ledger §1) | OK | |
| A3 | abstract L6 | 0.032 clean-fire | 0.032 (same) | OK | 19/600 = 0.0317 → 0.032; consistent |
| A4 | abstract L7 | 4,200 fault / 600 clean | 4200/600 (ledger §1) | OK | |
| A5 | abstract L7-8 | 0.4595 pooled top-1 | 0.45952 (`station-ablation.baseline`) | OK | but see M1 (this is the *no-identity* arm) |
| A6 | abstract L8 | 0.092 above heuristic | 0.4595−0.3676 = 0.0919 (`deep_checks.baselines.most_dev`) | OK | rounds to 0.092; see m4 |
| A7 | abstract L9 | at most 0.002 | max \|Δ\| across arms = 0.0016 (`causal-ablation`) | OK (range) | "six arms" count is wrong, m2 |
| A8 | abstract L11 | 0.568 / 0.547 | 0.5678 / 0.5467 (`separability.json`) | OK | |
| A9 | abstract L13-14 | 0.5607, 50%, +0.1012, [0.0900, 0.1124] | 0.56071, 0.1012, [0.09, 0.1124] (`leakage-robustness`, `deep_checks`) | OK | 2355/4200 = 0.560714 |
| A10 | abstract L15 | 0.138/0.140 → 0.472/0.417 | 0.1383/0.14 → 0.4717/0.4167 | OK | loss, quality order |
| A11 | abstract L16 | 0.6636 vs 0.6638 | 0.66357 / 0.66381 (`binary` / `exact`) | OK | Δ = 1.0 episode |
| A12 | abstract L13 | "counters … **raise**" | — | — | grammar: subject is "Adding", verb should be "raises" (m5) |

### §I Introduction

| # | Location | As written | Source value | Match | Note |
|---|---|---|---|---|---|
| I1 | L18-19 | eleven models 0.21 top-1, best 0.37 | external (`muhammad2026where`) | N/A | citation, not reproducible from repo |
| I2 | L24 | 26 machines, seven families | 26 / 7 | OK | 1 + 3 + 1 + 2 = 7 families across 4 regimes |
| I3 | L31 | 0.800 / 0.032 / 4,200 / 600 | as A2-A4 | OK | |
| I4 | L33 | 0.4595 | 0.45952 | OK | see M1 |
| I5 | L34 | 0.092 | 0.0919 | OK | |
| I6 | L35 | at most 0.002 | 0.0016 | OK (range) | |
| I7 | L46 | 0.82–0.88 | 0.8178 / 0.8778 / 0.8738 | OK | drift/bias/spike |
| I8 | L48 | AUC 0.981 | 0.9808 | OK | |
| I9 | **L49** | **deployed ranker "reaches only 0.433"** | **0.3233 sensor-only; 0.4333 = station+per-family arm** | **NO** | **F2 — wrong arm, contradicts Table II and §IV-D** |
| I10 | L50 | 4–6% most deviant, 3.8% random | 6.17% / 4.17%; 1/26 = 3.846% | OK | |
| I11 | L51 | 0.568 / 0.547 | 0.5678 / 0.5467 | OK | |
| I12 | L60 | 0.4595 → 0.6638 | 0.45952 → 0.66381 | OK | Δ = 0.2043 ✓ |
| I13 | L62-63 | 0.5607, +0.1012, [0.0900, 0.1124] | as A9 | OK | |
| I14 | L63-64 | 0.138/0.140 → 0.472/0.417 | as A10 | OK | |
| I15 | L65 | 25% → 0.4760 | 0.47595 | OK | 1999/4200 |
| I16 | L66 | 0.5169 | 0.51690 | OK | 2171/4200 |
| I17 | L67 | 0.6636 vs 0.6638 | as A11 | OK | |
| I18 | L75 | 0.092 / 0.101 / 0.204 | 0.0919 / 0.1012 / 0.2043 | OK | |
| I19 | L83-84 | 0.5607 headline; 0.6952 upper bound | 0.56071; 0.69524 | OK | label correct here ("per-family models") |

### §III Testbed

| # | Location | As written | Source value | Match | Note |
|---|---|---|---|---|---|
| T1 | L5-7 | 26 = 6+7+5+3+4+1 | code `LINE_A/B/C`+`PACKAGING`+`ASSEMBLY` = 26 | OK | assembly list includes RWK0 |
| T2 | L9 | T=300 | `window_config.T` | OK | |
| T3 | L10 | 120-tick clean window | `cal_win 120` | OK | |
| T4 | L11 | 15-tick warm-up | `warmup_steps 15` | OK | |
| T5 | L15-16 | 0.5σ / 4.0σ rungs | `SIM_SPEC.md:346-348` (1–3 / 4–7σ) | OK-ish | paper's 0.5σ is below the spec's 1–3σ "incipient" band — minor wording risk, not a number error |
| T6 | L16-17 | 300/family/rung → 4,200 | 7×2×300 = 4,200 | OK | arithmetic ✓ |
| T7 | L24 | 26 buffer occupancies | `window_config.n_buffers` | OK | |
| T8 | L30-31 | 128-tick / stride 8 / 23 features / 3 folds | `DIAGNOSIS_QUALITY.md:42`, `:235-241` | OK | |
| T9 | L32-33 | 2-of-3 windows, threshold 0.6 | `DIAGNOSIS_QUALITY.md:9` | OK | |
| T10 | L33-34 | 0.800 / 0.032 | ledger §1 | OK | |
| T11 | L49-50 | MRR 0.566 | 0.5665 = `causal-ablation A` (**36-feat arm**); 0.5673 = arm C (the 0.4595 arm) | **PARTIAL** | m1 — MRR from the 0.4579 arm |
| T12 | L96-97 | seed-1 reproduces 0.4595 / 0.6638 | `headline_verification.baseline_s1/station_s1` identical to 4dp | OK | |
| T13 | L99 | 4,000 resamples | `eval_station_features.py` (4000) | OK | |
| T14 | L42-45 | candidate row carries "machine identity indicator" | arm A (36 feat, 0.4579); arm C (10 feat, 0.4595) has **no** identity | **NO** | **M1 — describes a different model than the reported number** |

### §IV Regimes

| # | Location | As written | Source value | Match | Note |
|---|---|---|---|---|---|
| R1 | L6 | 0.4595, range 0.140–0.887 | 0.45952; 0.14 / 0.8867 | OK | |
| R2 | L7-8 | 3.8% chance | 1/26 = 3.846% | OK | |
| R3 | L23-26 | 0.039 / 0.042 / 0.096 / 0.179 / 0.368 | 0.0385 / 0.0419 / 0.0964 / 0.1793 / 0.3676 (`deep_checks`) | OK | all 5 round correctly |
| R4 | L26-27 | 0.460, stack buys 0.092 | 0.4595; 0.0919 | OK | |
| R5 | L29 | counters buy 0.101 | 0.1012 | OK | |
| R6 | L54-55 | 0.4579 → 0.4579 (causal), same (signal) | arm A→B 0.4579; A→E 0.4579 | OK | |
| R7 | L55-56 | identity columns worth +0.0016 | 0.4595−0.4579 = 0.0016 | OK | but see M1 |
| R8 | L57-58 | 3.7× candidates, "accuracy at 0.06" | 26/7 = 3.71; 0.06 = 6/100 on **`dataset_v6.parquet`, n=100**, possibility layer (`DECOMPOSITION_RESULTS.md:50-72`) | **NO** | **M3 — different battery and pipeline, n unstated, metric unlabeled** |
| R9 | L58 | rerank 0.667 / 0.665 vs 0.70 | ledger §3 (same) | OK | n=2712 votable |
| R10 | L60 | 0.000–0.062, Δ+0.000, recall 0.23–0.34 | ledger §3 (same) | OK | three different experiments in one clause |
| R11 | L61-62 | 0.667 votable vs 0.654 teacher | ledger §2 | OK | both n=2712 |
| R12 | L73 | 24 features = 8×3 | `separability.json sensor_feats=24` | OK | |
| R13 | L75 | 26 candidate rows, 95% bootstrap | 4,200×26 = 109,200 rows; `n_rows` ✓ | OK | |
| R14 | L81 | 1.000 / 0.981 / 0.878 / 0.874 / 0.818 | 1.0 / 0.9808 / 0.8778 / 0.8738 / 0.8178 | OK | |
| R15 | L82 | loss 0.568 [0.543, 0.591]; quality 0.547 [0.527, 0.569] | 0.5678 [0.5434, 0.591]; 0.5467 [0.527, 0.5687] | OK | |
| R16 | L85-86 | with accounting: loss 0.917, quality 0.994; others unchanged | 0.9165 / 0.9937; five families bit-identical | OK | |
| R17 | L104-106 | 100% state/downrun, 0% obs, AUC 1.000, top-1 0.887 | 1.0 / 0.0 / 1.0 / 0.8867 | OK | |
| R18 | L110 | 54–62% most deviant | 0.5383 / 0.6067 / 0.62 | OK | 0.5383 → 0.54 |
| R19 | L111 | 0.56–0.59 deployed | 0.5617 / 0.5883 / 0.5783 | OK | |
| R20 | L117 | median deviation rank 13th | `deep_checks.delay.median_dev_rank = 13` | OK | 26 machines → 13.5 is exact chance; "13th" is the measured median |
| R21 | L120 | deployed 0.323 | 0.3233 | OK | consistent with Table II |
| R22 | L124-125 | 6% / 4%, 3.8%, 0.568 / 0.547, 0.138 / 0.140 | 0.0617 / 0.0417 / 0.0385 / 0.5678 / 0.5467 / 0.1383 / 0.14 | OK | |
| R23 | L129-131 | caricature 1.000 / 1.000 / 0.960 / 0.863 | ledger §6 (same) | OK | 0.960 (not 0.970) is the consistent value — see V-note |
| R24 | L131 | incipient 0.157 / 0.177 / 0.163 | ledger §6 (same) | OK | |
| R25 | L131-132 | pooled 0.631 / 0.288, 2,100 per rung | see M2 | **CONFLICT** | matches ledger §6, conflicts with `headline_verification.severity` (0.6319 / 0.2838) |
| R26 | L134-136 | loss 0.153/0.123, quality 0.140/0.140, delay 0.303/0.343 | ledger §6 (same) | OK | |
| R27 | L132 | "The 0.46 pooled figure" | 0.4595 / 0.460 | PARTIAL | m4 — 2dp where every other mention is 3-4dp |

### §V Traceability + Table II

| # | Location | As written | Source value | Match | Note |
|---|---|---|---|---|---|
| V1 | L19 | routed origins ASM2, RWK0, A9, B9 | names exist in `_MACHINE_ORDER`; "rejects attributed only for these four" not checkable from artefacts | N/A | claim about the generator, no artefact |
| V2 | L27-28 | 0.4595 → 0.6638, +0.2043 [0.1907, 0.2183], 4,000 resamples | station-ablation (exact) | OK | |
| V3 | L29-30 | loss 0.138→0.750, quality 0.140→0.913 | `per_family_with_station` | OK | station-only arm |
| V4 | L30-31 | bias/drift/spike/delay move < 0.015; breakdown 0.887→0.912 | −0.003 / +0.010 / +0.002 / +0.012; +0.025 | OK | true only for the station-only arm (see F1) |
| V5 | **L31-32** | **"Adding one model per family on top raises the pooled number to 0.6952 (Table II)"** | 0.6952 = `station_perfamily_s0.pooled`; its per-family values are 0.975/0.952/0.770/0.433 — **none of which appear in Table II** | **NO** | **F1** |
| V6 | L45-46 | 0.5607, +0.1012 [0.0900, 0.1124] | leakage-robustness attrib50; deep_checks | OK | |
| V7 | L46-47 | 525 improve / 100 worsen | `deep_checks.realistic_delta` | OK | net 425 = 0.1012×4200 ✓ |
| V8 | L47-48 | loss 0.472, quality 0.417, "three times" | 0.4717, 0.4167; ratios 3.42× / 2.98× | OK-ish | m3 |
| V9 | L48-49 | breakdown 0.912→0.955, "26 episodes" | 0.0433×600 = 26.0 | OK | arithmetic ✓ |
| V10 | L55-58 | 25%: 0.4760 / 0.205 / 0.148; line: 0.5169 / 0.253 / 0.305 | attrib25 & line | OK | 0.1483→0.148, 0.2533→0.253 |
| V11 | L56 | "five line groups" | `GROUPS` = 5 (6+7+5+5+3 = 26) | OK | |
| V12 | L59-60 | 0.6636 vs 0.6638, "one episode" | Δ×4200 = 1.0 | OK | |
| V13 | L112 | 0.323 / 0.352 / 0.335 | 0.3233 / 0.3517 / 0.335 | OK | |
| V14 | Table II caption | "exact is perfect attribution"; "top-1 is the deployed ranker" | exact column = station-only arm; 50%/sensor = deployed | PARTIAL | see F1 |
| V15 | Table II "Most dev." | 1.00 / 0.61 / 0.54 / 0.62 / 0.06 / 0.06 / 0.04 | 1.0 / 0.6067 / 0.5383 / 0.62 / 0.06 / 0.0617 / 0.0417 | OK | all 7 ✓ |
| V16 | Table II AUC | 1.000 / 0.878 / 0.818 / 0.874 / 0.981 / 0.568 / 0.547, pooled 0.818 | 1.0 / 0.8778 / 0.8178 / 0.8738 / 0.9808 / 0.5678 / 0.5467, pooled 0.8178 | OK | all 8 ✓ |
| V17 | Table II sensor | 0.887 / 0.588 / 0.562 / 0.578 / 0.323 / 0.138 / 0.140, pooled 0.460 | 0.8867 / 0.5883 / 0.5617 / 0.5783 / 0.3233 / 0.1383 / 0.14; mean = 0.45952 | OK | all 8 ✓ |
| V18 | Table II 50% | 0.955 / 0.585 / 0.570 / 0.575 / 0.352 / 0.472 / 0.417, pooled 0.561 | attrib50 (mean 0.56071) | OK | all 8 ✓ |
| V19 | Table II exact | 0.912 / 0.585 / 0.572 / 0.580 / 0.335 / 0.750 / 0.913, pooled 0.664 | `per_family_with_station` (mean 0.66381) | OK | all 8 ✓ *for the station-only arm*; see F1 |
| V20 | Fig. 4 caption | baseline 0.460, upper bound 0.695, six regimes | `make_figures.fig4` (6 bars, lines 0.4595 / 0.6952) | OK | |

### §VI Selective, §VIII Threats, abstract↔body

| # | Location | As written | Source value | Match | Note |
|---|---|---|---|---|---|
| S1 | L4 | wrong on 54% | 1−0.4595 = 0.5405 | OK | |
| S2 | L7-8 | fit 2,100 / eval 2,100 | `gate.n_fit/n_eval`; 2100+2100 = 4200 | OK | |
| S3 | L8-10 | coverage 0.611, acc 0.697–0.702, risk 0.298–0.303 | `headline_verification`: 0.6114 / 0.697 / 0.303; ledger §7: 0.611 / 0.702 / 0.298 | OK | range covers both sources |
| S4 | L12 | "0.460 → 0.70 on 61%" | 0.460; 0.697–0.702; 0.6114 | OK | see m6 |
| W1 | L39-41 | 35/35 segments, 0 s median, F1 0.113, 0.725 twin, 1.00 vs 0.032 | ledger §1 (same) | OK | |
| W2 | **L40** | per-tick false-alarm rate 0.956 | not in `RESULTS_LEDGER.md`, not in any JSON/parquet; only `paper_workspace/{gap_analysis,04_blueprint}.md` and the out-of-repo `/tmp/sota-benchmark/SOTA_REPORT.md` | **UNTRACEABLE** | m7 |
| W3 | L40-41 | "the twin's 32-fault battery" | ledger §1 + `gap_analysis.md:37` ("32-fault 0.725 baseline") | OK | m8 — a battery the paper never defines |
| W4 | L25 | "deployed ranker reaches 0.335–0.352" | 0.3233 sensor-only / 0.3517 at 50%; 0.335 = **exact** arm | **NO** | **M4 — omits the deployed number, includes the ablated one** |
| W5 | abstract vs body | 0.800 / 0.032 / 4,200 / 600 / 0.4595 / 0.092 / 0.002 / 0.568 / 0.547 / 0.5607 / 50% / +0.1012 / [0.0900,0.1124] / 0.138/0.140 / 0.472/0.417 / 0.6636 / 0.6638 | body §I, §III, §V as above | OK | no abstract/body numeric conflict; labels identical ("50% correct attribution" = "50% traceability" = "realistic") |

---

## 2. Mismatches, sorted by severity

### FATAL (a reviewer will read a headline number as wrong, or cannot check a claimed bound)

| ID | Location | Paper says | Truth | Why it matters |
|---|---|---|---|---|
| **F1** | §V-B L31-32 + Table II caption | "Adding one model per family on top raises the pooled number to **0.6952 (Table II)**" | Table II contains only the **station-only** values (0.750/0.913/0.912/0.335). The 0.6952 arm is 0.975 / 0.952 / 0.770 / 0.433 and appears **nowhere** in the table. Additionally the sentence block just before it (loss →0.750, quality →0.913, delay moves <0.015) is the 0.6638 arm, so the paragraph silently switches arms mid-air. | The paper's stated upper bound cannot be checked from the only table it cites. Worse, for delay the two arms differ by 0.098 (0.335 vs 0.433), i.e. by 34%, and the reader is given the wrong one under the label "exact". Fix: either add a "+per-family" column/row, or drop "(Table II)" and quote the four per-family values in the text, or drop the 0.6952 arm from §V-B. |
| **F2** | §I L47-49 | "…the deployed ranker, which must estimate the interval from onsets, reaches only **0.433**" | Deployed (sensor-only) delay top-1 = **0.3233** (Table II, §IV-D L120, §V-D L112). 0.4333 is the perfect-attribution **+ per-family model** arm (`headline_verification.station_perfamily_s0.delay`). | The sentence attributes the best arm's number to the deployed system, overstating deployed delay performance by 0.110 (34%), in the paragraph that introduces the four regimes. It also contradicts three other places in the same paper. |

### MAJOR (wrong, internally inconsistent, or untraceable, but not headline-breaking)

| ID | Location | Paper says | Truth | Why it matters |
|---|---|---|---|---|
| **M1** | §III-D L42-45 + Table I "Ranker, sensor-only 0.460" + MRR | The candidate row carries "a machine identity indicator"; the ranker's MRR is 0.566 | The 0.4595 arm is `causal-ablation C_no_identity`, **10 features, no identity**. The identity arm (`A_baseline`, 36 features, 26 identity columns) scores **0.4579**, MRR 0.5665. The 0.4595 arm's MRR is 0.5673. | The Methods paragraph describes a model that is not the one being reported; the reported top-1 and MRR come from **different arms** (0.4595 / 0.5665). A reviewer who reruns "the described ranker" gets 0.4579, and every derived delta moves by 0.0016. Fix: say the reported ranker is the no-identity sensor arm (and why), or report 0.4579 and re-derive 0.092→0.0915, 0.2043→0.2059. Note the causal/signal ablations and the station ablation all share this baseline, so only the wording needs to change. |
| **M2** | §IV-E L131-132 | "caricature 0.631 and incipient **0.288**" | `headline_verification.severity` = **0.6319 / 0.2838**. `claims_ledger CL24` calls 0.632/0.284 the "re-measured" pair. | Two different arms again, and the paper picked the right one *without saying so*: (0.631+0.288)/2 = **0.4595** (the paper's headline), while (0.6319+0.2838)/2 = **0.4579** (the stage-2 OOF arm used by `verify_headline.py`). So 0.288 is correct for this paper and 0.284 would be the arm mix — but CL24 currently reads as if 0.284 supersedes 0.288. Either cite 0.631/0.288 with the 0.4595 lineage and correct CL24, or move the whole paragraph to the 0.4579 arm and say so. The paper's per-family severity values (mean 0.6313 / 0.2876) are only consistent with 0.288. |
| **M3** | §IV-B L57-58 | "Widening the evidence window to 3.7 times as many candidates left accuracy at 0.06" | `DECOMPOSITION_RESULTS.md:50-72`: this is a **100-episode** `dataset_v6.parquet` battery with the possibility-layer pipeline (`eval_decomposition.py`), 7.0 → 26.0 candidates/episode (26/7 = 3.71 ✓), top-1 0.06 = 6/100. It is **not** the 4,200-episode battery, and it is a candidate-set widening, not an evidence-window widening. n and metric name are absent from the paper. | A 100-episode, different-pipeline number sits in a paragraph whose other numbers are 4,200-episode numbers, with no n and no metric label ("accuracy"). As written the reader must assume 0.06 is a top-1 on the main battery, which it is not. Fix: give n=100 and name the arm, or delete the clause. |
| **M4** | §VIII L24-25 | "the deployed ranker reaches **0.335–0.352**" | 0.3233 (deployed, sensor-only) / 0.3517 (50% attribution) / 0.335 (exact attribution) | Same error family as F2 in the opposite direction: the range is built from the two *accounting* arms and omits the deployed arm it claims to describe; it also conflicts with §IV-D's "reaches 0.323". Reads as if 0.335 were deployed. Fix: "0.323 sensor-only, 0.335–0.352 once the counters are present" — and note that per-family models lift it to 0.433, which the current text omits while calling delay "unresolved". |

### MINOR

| ID | Location | Issue |
|---|---|---|
| m1 | §III-D L49-50 | MRR 0.566 belongs to the 0.4579 arm (0.5665); the 0.4595 arm's MRR is 0.5673 → 0.567. See M1. |
| m2 | abstract L9, §I L35, §VI L5 | "six feature-engineering arms" / "six feature-family ablations": the two ablation JSONs contain 6 arms **including the shared baseline**, i.e. 5 non-baseline arms (B causal, C no-identity, D causal-no-identity, E +signal, F signal-no-identity). Either say five, or say "six arms including the baseline". |
| m3 | §V-C L47-48 | "three times their sensor-only values": loss 0.4717/0.1383 = **3.42×**, quality 0.4167/0.14 = **2.98×**. True for quality, understated for loss. Say "roughly three times" or give both ratios. |
| m4 | §IV-E L132 | "The 0.46 pooled figure" — only 2 dp here; 0.4595/0.460 everywhere else. |
| m5 | abstract L13 | "Adding three per-station accounting counters … **raise**" → "raises". |
| m6 | §VI L8-12 | The gate is calibrated/evaluated on `stage2-oof.npz` (0.4579 arm) but described as turning "a 0.460 system" into 0.70. 0.460 is the no-identity arm. Harmless at 3dp but it is the same arm slip; worth one clause ("calibrated on the stage-2 OOF arm"). |
| m7 | §VIII L40 | per-tick FAR 0.956 has no ledger/artifact lineage inside the repo (the SWAT artefact lives in `/tmp`, already flagged `needs-rerun` by CL30-32). Also ambiguous: with recall 35/35 and point-wise F1 0.113, precision ≈ 0.06 (F1 = 2P/(1+P) at R=1 ⇒ P = 0.0599), which implies an FP rate around 0.12 over the clean ticks, not 0.956 — unless "per-tick FAR" means something else (e.g. fraction of clean *windows* that fire). Define it or drop it. |
| m8 | §VIII L40-41 | "the twin's 32-fault battery" appears once and is never defined; it is a different battery from the 4,200-episode / 7-family battery used everywhere else. Add three words ("a separate 32-fault battery") or drop the comparison. |
| m9 | §V-C L40-41 | Method text says "with probability 0.5 an event is kept at its true station"; the code does `kept = round(v*0.5)` then scatters exactly the remainder, drawing targets from **all 26 machines including the true one** (`perturb` in `eval_leakage_robustness.py`). So it is a deterministic half-split with random targets, not a Bernoulli(0.5) keep, and scattered events can return home. Numbers are unaffected; the description is. |

### Not auditable (no artefact in repo; listed so they are not mistaken for verified)
- 23 origin-invariant features, 2-of-3 window rule, threshold 0.6 — documented in `DIAGNOSIS_QUALITY.md` but no committed detection artefact (CL01/CL02 already `needs-rerun`).
- "three-vehicle AGV pool", "26 buffer occupancies", "rejects attributed only for ASM2/RWK0/A9/B9" — structural/generator claims; no artefact pins them.
- 0.667 / 0.665 rerank variants, 0.667 votable, 0.654 teacher, 0.000–0.062 specialists, Δ+0.000 paths, 0.23–0.34 conformal, 0.06 window widening — all `needs-rerun`/doc-lineage only; no committed artefact reproduces them.
- External citations: 0.21 / 0.37 (Muhammad), 79–100% / 98–100%, 99.4% / 76.5%.

---

## 3. Arithmetic checks performed (all pass unless listed)

| Check | Result |
|---|---|
| 0.6638 − 0.4595 | 0.2043 ✓ (paper +0.2043) |
| 0.5607 − 0.4595 | 0.1012 ✓ |
| 0.4595 − 0.3676 | 0.0919 → "0.092" ✓ (Table prints 0.368 ⇒ 0.0915, also 0.092) |
| 0.1012 / 0.2043 | 0.495 ⇒ "roughly half" ✓ |
| 0.6638 − 0.6636 | 0.00024 × 4200 = 1.0 episode ✓ "a difference of one episode" |
| 0.955 − 0.9117 | 0.0433 × 600 = 26.0 ✓ "26 episodes" |
| 525 − 100 | 425 = 0.1012 × 4200 ✓ |
| mean of Table II sensor column | 3.2166/7 = 0.45952 ✓ = pooled 0.460 |
| mean of Table II 50% column | 3.9250/7 = 0.56071 ✓ = pooled 0.561 |
| mean of Table II exact column | 4.6467/7 = 0.66381 ✓ = pooled 0.664 |
| mean of per-family-model arm | 4.8667/7 = 0.69524 ✓ = 0.6952 |
| (0.631 + 0.288)/2 | 0.4595 ✓ (paper's severity pair belongs to the 0.4595 arm) |
| (0.6319 + 0.2838)/2 | 0.45785 ✓ (artifact's severity pair belongs to the 0.4579 arm) ⇒ M2 |
| severity per-family → pooled | caricature 4.419/7 = 0.6313 ✓; incipient 2.013/7 = 0.2876 ✓ (0.631/0.288) |
| 7 × 2 × 300 | 4,200 ✓; 7 × 300 = 2,100/rung ✓; 2,100 + 2,100 = 4,200 ✓ |
| 4,200 × 26 | 109,200 = `separability.n_rows` ✓ |
| 26 / 7 | 3.714 ⇒ "3.7× candidates" ✓ |
| 6 + 7 + 5 + 3 + 4 + 1 | 26 ✓; line groups 6+7+5+5+3 = 26 ✓ |
| 1/26 | 0.03846 ⇒ "3.8%" and "0.039" ✓ |
| 1930/4200, 2355/4200, 2788/4200, 1999/4200, 2171/4200, 2787/4200 | 0.4595, 0.5607, 0.6638, 0.4760, 0.5169, 0.6636 ✓ all integral |
| 1 − 0.4595 | 0.5405 ⇒ "54%" ✓ |
| CI symmetry: 0.1012 ± 0.0112; 0.2043 ± [0.0136, 0.0140] | ✓ both contain the point estimate |

**Arm ledger (which number belongs where) — the single source of most of the above errors:**

| Arm | pooled | source |
|---|---|---|
| stage-2 OOF, 36 feat, identity | 0.4579 | `causal-ablation A`, `stage2-oof.npz` |
| sensor-only **no-identity** (paper's "ranker") | **0.4595** | `causal-ablation C`, `station-ablation.baseline` |
| + station accounting (exact) | 0.6638 | `station-ablation.with_station` |
| + station accounting, 50% attributed | 0.5607 | `leakage-robustness.attrib50` |
| + station accounting + per-family models (bound) | 0.6952 | `headline_verification.station_perfamily_s0` |
| stage-2 OOF on a 100-ep possibility layer | 0.06 | `decomposition.json` / `dataset_v6.parquet` |

Every mismatch above is a slip across a row of this table, not a bad measurement.

---

## 4. Verified numbers (traceable, correct, and internally consistent)

**Detection** 0.800 retrieval, 0.032 clean-fire, 4,200 fault / 600 clean, 128-tick / stride 8 / 23 features / 3 folds, 2-of-3 rule, threshold 0.6.

**Testbed** 26 machines, 6+7+5+3+4+1, T=300, 120-tick calibration, 15-tick warm-up, 300/family/rung, 7 families, 0.5σ / 4.0σ, 26 buffers, 24 separability features, 26 candidate rows, 109,200 rows.

**Baselines (Table I)** 0.039 random, 0.042 family prior, 0.096 last alarm, 0.179 most down-time, 0.368 most deviation, 0.460 ranker, 0.561 at 50% — all five match `deep_checks.json` to the printed precision, and 0.4595 − 0.3676 = 0.0919 → 0.092.

**Table II, columns "Most dev.", "AUC", "sensor", "50%"** — all 7 × 4 cells verified against `separability.json` and `leakage-robustness.json`; AUC CIs [0.543, 0.591] and [0.527, 0.569] verified; the three pooled means reproduce 0.460 / 0.561 exactly and 0.664 to one unit in the last place. The "exact" column is also fully correct — as the **station-only** arm (see F1).

**Headline chain** 0.4595 → 0.6638 (+0.2043, [0.1907, 0.2183]); 0.4595 → 0.5607 (+0.1012, [0.0900, 0.1124]); 0.5607 → 25% 0.4760, line 0.5169, binary 0.6636; loss 0.138 → 0.472 → 0.750; quality 0.140 → 0.417 → 0.913; all six decimals round correctly from the JSONs.

**Separability** 1.000 / 0.981 / 0.878 / 0.874 / 0.818 / 0.568 / 0.547, pooled 0.818; with accounting loss 0.917, quality 0.994, other five unchanged; most-deviant 1.00 / 0.61 / 0.54 / 0.62 / 0.06 / 0.06 / 0.04; 6% / 4% / 3.8%; delay median rank 13; 4–6% range.

**Severity** 0.631 / 0.288 with 2,100 episodes per rung and the per-family pairs 1.000/1.000/0.960/0.863 and 0.157/0.177/0.163, 0.153/0.123, 0.140/0.140, 0.303/0.343 — internally consistent (means reproduce 0.6313 / 0.2876 and the 0.4595 headline). Keep this set; do not swap in the 0.284 that `verify_headline.py` produced on the 0.4579 arm.

**Selective** 54% wrong, 2,100/2,100 split, 0.611 coverage, 0.697–0.702 accuracy, 0.298–0.303 risk, 0.60 target — the range legitimately spans `headline_verification` (0.6114 / 0.697 / 0.303) and ledger §7 (0.611 / 0.702 / 0.298).

**Threats/SWAT** 35/35, 0 s median, F1 0.113, twin 0.725, 1.00 vs 0.032 — ledger §1 (with the CL30-32 caveat that the artefact is out of repo).

**Units / decimal places** consistent overall: fractions for accuracies, % only for rates (54%, 61%, 3.8%, 4–6%, 54–62%, 100%, 0%). Only m4 (0.46 vs 0.460) breaks it.

**Abstract vs body** no numeric conflict anywhere; the labels ("50% correct attribution", "50% traceability", "realistic attribution") all point at the same arm, and every abstract number appears in the body with the same value and the same arm.
