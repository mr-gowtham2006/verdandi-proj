# Copyedit report — "From Alarms to Origins" (IEEE conference)

Sources checked: `paper/sections/*.tex` (current on disk) and `main.pdf` (pdftotext -layout).
Refs below are `file:line` in the `.tex` sources.

**Build note:** `main.pdf` (16:49:15) is older than `abstract.tex` and `testbed.tex` (16:49:36). The PDF
still says "On episodes with a raised alarm" and "is conditional on an alarm"; the sources now say "On the
4,200 fault episodes" and "does not apply the detector's gate". Rebuild before submitting; everything below
is checked against the sources.

## 1. Issues, by severity

| # | Sev | Location | Issue | Suggested fix |
|---|-----|----------|-------|---------------|
| 1 | High | `traceability.tex:92` (Table II caption) | Says "\emph{sensor} is the deployed ranker", but §III.E defines the deployed ranker as the 0.4579 arm *with* identity columns; the sensor column is 0.460/0.4595, the arm *without* them. | "\emph{sensor} is the ranker without accounting or identity columns (0.4595); the deployed ranker (0.4579) is not shown." |
| 2 | High | `selective.tex:11` vs `:16` | Gate is "Calibrated on the stage-2 OOF ranker (0.4579)" (= deployed, with identity), then "It is calibrated on the sensor-only ranker" (= 0.4595). Two different arms. | Name one arm in both places: "Calibrated on the deployed ranker without accounting features (0.4579)"; at :16 just "not on the 50%-attribution model". |
| 3 | High | `traceability.tex:19` | "routed origins (ASM2, RWK0, A9, B9)" — A9 and B9 are never introduced; no line stations are named anywhere. | Add to §III.A: "(the line tails A9 and B9, and the assembly/rework stations ASM2 and RWK0)". |
| 4 | High | `abstract.tex:15` (also `introduction.tex:60`) | "95\% CI" — CI never expanded. | "95\% confidence interval (CI)" at first use (abstract), bare "CI" after. |
| 5 | High | `regimes.tex:119` | "which must estimate the interval from onsets and summarises it with direction features" — finite verb `summarises` coordinated with modal `must estimate`. | "...which must estimate the interval from onsets and summarise it with direction features..." |
| 6 | High | `related.tex:70` | "SWaT" used with no expansion. | "the Secure Water Treatment (SWaT) testbed \cite{goh2017dataset}". |
| 7 | High | `introduction.tex:35-36` | "rerankers and family specialists all fail to move the ceiling" contradicts `regimes.tex:59-62`: "Per-family rankers are a different arm and do help", and two rerank variants reached 0.667. | "Machine identity, causal features and wider candidate sets fail to move the ceiling; rerankers and family specialists help, but not enough (Section IV-B)." |
| 8 | High | `introduction.tex:35` | "wider windows" is listed as an arm that failed, but no window-width experiment appears in the body; §IV.B varies the *candidate set* (7→26), not the window. | "wider candidate sets" (matches §IV.B), or add the window arm to §IV.B. |
| 9 | Med | `introduction.tex:91` | "the robustness ladder" — called "degradation ladder" at `introduction.tex:62`, `:80` and `traceability.tex:61`. | "the degradation ladder". |
| 10 | Med | `regimes.tex:48` (Table I) | Row "Ranker, 50\% traceability" — everywhere else this condition is "50\% attribution" / "50\% correct attribution". | "Ranker, 50\% attribution". |
| 11 | Med | `introduction.tex:35` vs `conclusion.tex:5` | Same claim, present tense in the intro ("move the number by at most 0.002") and past in the conclusion ("moved pooled top-1 by at most 0.002"). | Make the conclusion present: "move ... by at most 0.002". |
| 12 | Med | `introduction.tex:38-39` vs `conclusion.tex:6-7` | Same claim, present ("The families that fail ... are unrecorded") vs past ("The families that held the pooled number down were not hard to model. They were not recorded."). | Use present in both; keeps claims in the intro's tense. |
| 13 | Med | Prose throughout | Decimal depth drifts: 4 dp (0.4595, 0.5607, 0.6638), 3 dp (`regimes.tex:26` "0.460", Table II), 2 dp (`selective.tex:26` "0.46 to 0.56"; `:12` "0.70"). | One sentence in §III.E: "Prose reports four decimals; tables round to three." Then `selective.tex:26` → "0.4595 to 0.5607". |
| 14 | Med | `regimes.tex:58` | "left top-1 at 0.06" — 2 dp inside a sentence with 0.667/0.665. | "0.060". |
| 15 | Med | `threats.tex:46` | "clean-window fire rate of 1.00 against 0.032" — term is "clean-fire rate" elsewhere; 1.00 vs 0.032 is 2 dp vs 3 dp. | "clean-fire rate of 1.000 against 0.032". |
| 16 | Med | `threats.tex:45` | "precision 0.06, recall 0.999" — 2 dp next to 3 dp and F1 0.113. | "precision 0.060". |
| 17 | Med | `threats.tex:44-45` | "fired on all 35 reconstructed attack segments ... but at point-wise F1 0.113" — the contrastive needs "only". | "...but only at point-wise F1 0.113...". |
| 18 | Med | `related.tex:13` | "mean top@1" — paper's metric is "top-1" everywhere else. | "mean top-1 of 0.21". |
| 19 | Med | `selective.tex:11` | "stage-2 OOF ranker" — OOF never expanded (testbed spells "out-of-fold" at `:112`). | "...the stage-2 out-of-fold (OOF) ranker...". |
| 20 | Med | `traceability.tex:112` (Table II) | Pooled AUC 0.818 has no explanation: mean of family AUCs? pooled classifier? | Caption: "pooled AUC is the unweighted mean of the seven family values". |
| 21 | Med | `testbed.tex:34` | "Fig.~\ref{fig:pipeline} summarises the pipeline." Tautological and it splits the stage-2 definition from its qualifier. | Move to the first line of §III.D: "Fig.~\ref{fig:pipeline} shows the full pipeline." |
| 22 | Med | `regimes.tex:59-61` | "family detector heads (n=60), path propagation (n=167) and conformal sets fared worse: 0.000--0.062 accuracy, $\Delta+0.000$, and set recall 0.23--0.34" — three arms, three metrics, mapping unclear; `n` undefined; "$\Delta+0.000$" reads as "Δ+0.000". | One clause per arm with its metric, and define n: "family detector heads (60 episodes, 0.000--0.062 accuracy), path propagation (167 episodes, Δ = 0.000) and conformal sets (recall 0.23--0.34) fared worse." |
| 23 | Med | `regimes.tex:134`, `:136` | "(0.153/0.123 and 0.140/0.140)" and "(0.303/0.343)" — which value is incipient and which caricature is never stated. | Say "(incipient/caricature)" once at `:134`. |
| 24 | Med | `regimes.tex:128-130` vs `testbed.tex:15-16` | "$4\sigma$"/"$0.5\sigma$" here vs "$4.0\sigma$"/"$0.5\sigma$" there. | "4.0\sigma" and "0.5\sigma" in both. |
| 25 | Med | `regimes.tex:75` | "receiver-operating-characteristic (ROC) curve" — compound adjective wrongly hyphenated. | "the area under the receiver operating characteristic (ROC) curve". |
| 26 | Med | `traceability.tex:38` | "manufacturing-execution-system (MES) data" — same mis-hyphenation. | "manufacturing execution system (MES) data". |
| 27 | Med | `threats.tex:16-20` | Restates `traceability.tex:69-76` almost verbatim (station-level indicator, 0.6636 vs 0.6638, line-level 0.5169). | Cut to the validity implication only: "the gain would not survive without station identity (Section V-D)" + one sentence. |
| 28 | Med | `traceability.tex:117-125` | §V.F repeats `regimes.tex:115-121` (AUC 0.981, 0.323) and `threats.tex:30-31` repeats it a third time. | Keep §IV.D (mechanism) and §V.F (fix boundary); delete the threats version, or cut §V.F to two sentences. |
| 29 | Med | `testbed.tex:39` and `:104` | "so the two are not conflated" used twice within one section. | Keep it at `:39`; at `:104` write "and report both numbers below". |
| 30 | Low | `introduction.tex:52-53` | "which station produced a scrap, a reject or a suspect unit" — "a scrap" as a count noun. | "which station produced scrap, a reject or a suspect unit". |
| 31 | Low | `threats.tex:6` | "but it is not a real factory, and no claim is about one." | "...and none of our claims is about a specific factory." |
| 32 | Low | `introduction.tex:66-67` | "The observable is therefore close to a station-level fault indicator, not an inference from magnitudes, and we say so." — "and we say so" is filler. | Delete "and we say so." |
| 33 | Low | `traceability.tex:73` | "We state this plainly because a reviewer will find it" — reads as meta-commentary about reviewers. | "We state this plainly because it bounds what the result means: ..." |
| 34 | Low | `introduction.tex:16`, `regimes.tex:21`, `related.tex:38` | "lever" metaphor used three times, vaguely ("model changes look like the lever"). | `introduction.tex:16` → "model changes look like the fix"; keep the §IV.B title; `related.tex:38` → "We tested the causal route directly". |
| 35 | Low | `regimes.tex:62` vs `traceability.tex:66` vs `abstract.tex:17` | "vs.\", "versus", "vs" for the same comparison. | Use "vs.\" everywhere (IEEE style). |
| 36 | Low | `selective.tex:26-27` | "should compare 39\% unanswered episodes with the cost of station-level MES records" — compares a rate with a cost. | "should weigh 39\% unanswered episodes against the cost of station-level MES records." |
| 37 | Low | `related.tex:87-88` | "They are different tasks and data, and not a baseline." — elliptical and "a baseline" is ambiguous. | "They address different tasks and data, and we do not use them as baselines." |

## 2. Awkward or overlong sentences (rewrites)

1. `introduction.tex:14-17` — "When diagnosis is benchmarked with a candidate set that already contains the fault, or with a retrieval step that is close to trivial, model changes look like the lever [1]."
   → "When the candidate set already contains the fault, or retrieval is trivial, model changes look like the fix [1]."
2. `introduction.tex:66-67` — "The observable is therefore close to a station-level fault indicator, not an inference from magnitudes, and we say so."
   → "The observable is therefore close to a station-level fault indicator, not an inference from magnitudes."
3. `related.tex:83-88` — LLM paragraph, three clauses and a colon before a contrast.
   → "LLMs reach 99.4\% root-cause accuracy on a simulated modular production system but 76.5\% once faults propagate [36], and agentic variants report similar ambition on cloud and industrial incidents [37], [38]. These are different tasks and data; we do not use them as baselines."
4. `testbed.tex:97-104` — "Holding the detector, the teacher, the candidate set, the folds and the metric fixed lets us vary one thing at a time..."
   → "With the detector, teacher, candidate set, folds and metric fixed, we vary one thing at a time: ..."
5. `testbed.tex:8-9` — FIFO/AGV sentence carries two long expansions.
   → split: "Every inter-machine gap is a finite first-in, first-out (FIFO) buffer. Transfers from the line tails to the assembly cell share a pool of three automated guided vehicles (AGVs)."
6. `regimes.tex:53-63` — eight clauses chained by semicolons; the reader cannot tell which arm produced which number.
   → break into three sentences: linear features, candidate-set widening, rerank/specialist arms (see row 22 for the third).
7. `traceability.tex:69-76` — "That last result is the honest characterisation of the fix. ... We state this plainly because a reviewer will find it, and because it bounds what the result means: any plant that can record ... will not."
   → "The ranker is reading which station had any accounting event, not the size of the count. Any plant that records scrap, reject or quarantine events at station granularity can reproduce the gain; a plant that cannot will not."
8. `selective.tex:24-28` — "The gate answers 61\% of faulted episodes at 0.70 by abstaining on 39\%; traceability raises the accuracy of the full-coverage ranker from 0.46 to 0.56."
   → "The gate answers 61\% of faulted episodes at 0.70 accuracy and abstains on 39\%; traceability raises full-coverage accuracy from 0.4595 to 0.5607."
9. `regimes.tex:82-84` — "The intervals sit just above 0.5, which is what a classifier fitting noise looks like; they are not evidence of a weak but usable signal."
   → "The intervals sit just above 0.5, the pattern of a classifier fitting noise, so they do not indicate a weak but usable signal."
10. `conclusion.tex:20-26` — the three-test audit is one long semicolon chain.
    → split after "no ranker will fix it." and after "not evidence."; lead with "The audit takes hours and decides whether to buy a model or a sensor."

## 3. AI-sounding phrasing / filler

| Quote | Location | Plain replacement |
|-------|----------|-------------------|
| "The honest headline is 0.5607" | `introduction.tex:80-81` | "The main result is 0.5607" |
| "the honest number is 0.5607" | `conclusion.tex:18` | keep one "honest", e.g. "the honest number is 0.5607", and drop the other three |
| "the honest characterisation of the fix" | `traceability.tex:69` | "an accurate description of the fix" |
| "the honest deployment condition" | `threats.tex:14` | "the realistic deployment condition" |
| "This is the number we lead with" | `traceability.tex:51` | "We report 0.5607 as the main result" |
| "look like the lever" / "the causal lever" | `introduction.tex:16`, `related.tex:38` | "look like the fix" / "the causal route" |
| "The reason is not that the problem is hard in the usual sense." | `introduction.tex:38` | "The difficulty is not modelling." |
| "That number is a statement about the task as much as about the methods." | `introduction.tex:19-20` | "That number reflects the task as much as the methods." |
| "with strong results on localised faults" | `related.tex:83` | "with high accuracy on localised faults" |
| "natural tools for the same job" | `related.tex:32` | "standard tools for this problem" |
| "and we say so" | `introduction.tex:67` | delete |
| "because a reviewer will find it" | `traceability.tex:74` | delete |

No occurrences of "it is worth noting", "crucially", "moreover", "notably", "delve", "leverage",
"comprehensive", "robust" or "novel" in the body text.

## 4. Claims stated twice with different wording

| Claim | Appears at | Trim to |
|-------|-----------|---------|
| Binary presence = exact counts (0.6636 vs 0.6638) | `abstract.tex:16`, `introduction.tex:65`, `traceability.tex:66`, `threats.tex:17` | abstract + §V.D; threats becomes "see Section V-D" |
| Delay reachable only 0.323 (0.335--0.352 with counters), AUC 0.981 | `introduction.tex:46`, `regimes.tex:115-121`, `traceability.tex:117-120`, `threats.tex:30-31` | intro + §IV.D mechanism; §V.F one sentence; drop from threats (or keep threats only) |
| "Observable is close to a station-level fault indicator" | `introduction.tex:66`, `traceability.tex:71`, `threats.tex:16`, `conclusion.tex:17` | intro + §V.D |
| Six ablation arms move top-1 by ≤0.002 | `abstract.tex:9-10`, `introduction.tex:35`, `conclusion.tex:5` | abstract + one body mention |
| Loss/quality root most deviant in 4--6\%, chance 3.8\% | `introduction.tex:48`, `regimes.tex:123-124`, `conclusion.tex:8` | intro + §IV.D |
| "We report it as a bound, not the result" | `regimes.tex:76-77`, `introduction.tex:82-83`, `traceability.tex:33-34` | once, at `traceability.tex:33` |

## 5. No change needed

- **Cross-references:** all labels resolve (`main.aux` complete, no `??`). Sections I--VII and the
  pointer list at `introduction.tex:88-93` are correct. Figures 1--4 and Tables I--II appear in source
  order and every one is cited in the text (Fig. 1 at `testbed.tex:34`, Fig. 2 at `regimes.tex:5`,
  Fig. 3 at `regimes.tex:80`, Fig. 4 at `traceability.tex:61`, Tables I--II at `regimes.tex:22`,
  `regimes.tex:101`, `traceability.tex:32,61`).
- **Captions:** all six are self-contained (colour coding, chance line, dashed/dotted lines, column
  meanings `sensor`/`50%`/`exact`/`+PF` and "Most dev." are all defined). Only the AUC row (row 20) and
  the "deployed" wording (row 1) need touching.
- **Acronyms at first use:** FIFO (`testbed.tex:8`), AGV (`testbed.tex:9`), ROC/AUC
  (`regimes.tex:75`), MES (`traceability.tex:38`) are all defined before later use. GNN, MRR and TEP
  are never used (the paper writes "topology-aware graph model" and "Tennessee Eastman"), so nothing
  is missing there.
- **Numbers that cross-check:** 3×6k line machines + 3 + 4 + 1 = 26; 300×7×2 = 4,200; 2,100 per
  severity rung; 0.4595→0.5607 = +0.1012; 0.4595→0.6638 = +0.2043; 525 improve − 100 worsen = 425 =
  0.1012×4,200; 0.912→0.955 on 600 episodes = 26 episodes; 0.4595−0.368 = 0.092.
- **Ranges and separators:** every numeric range uses an en dash (`--`), none uses a hyphen; thousands
  separators are consistent (4,200; 2,100; 4,000) and all percent signs are escaped.
- **Voice/tense in methods:** first-person active for our work, passive only for the standard
  "faults are injected" construction — consistent, apart from rows 11--12.
- **Terminology that is already consistent:** "traceback" (the task) vs "traceability" (record quality)
  is used distinctly and correctly; "machine" for physical units vs "station" for accounting
  granularity is applied consistently outside row 10.

---
**Corrections: 37 table rows** (8 high, 21 medium, 8 low), plus 10 sentence rewrites and 6 duplicate
claims to trim; 12 phrasing items.
