# Citation audit — *From Alarms to Origins*

Auditor: read-only pass over `paper/` + `paper_workspace/03_research/`.
Date: 2026-12-01.

**Snapshot audited** (files were being edited while I worked; see §0):

```
baee2d3ceb1a202bdc49ad4ba4070f77  references.bib      (16:30:36)
main.tex + sections/*.tex as of 16:28-16:30
main.pdf / main.bbl as rebuilt at 16:34
```

**Re-checked at 16:37** after six section files changed again (abstract,
conclusion, introduction, regimes, testbed, traceability). All three blocking
findings survive the rewrite at the same sentences (intro 18–19, regimes 62–63,
threats 33 and 38–39); only line numbers moved. `references.bib` is unchanged
since 16:30.

Verification rule used: every record was checked against a primary page (Crossref
DOI registration record, publisher landing page, DAGtuhl/NeurIPS/AAAI/ACL
proceedings page, or the arXiv abs page) — plus the full text where a *claim*
(not just a record) was at stake. Nothing is accepted from memory or from
`related_work.md`.

---

## 0. Two things to know before reading the table

**(a) `references.bib` changed under me at 16:30:36** (18,428 → 17,152 B). The
`url = {https://doi.org/...}` lines were deleted from all 22 DOI-bearing entries.
`IEEEtran.bst` does **not** print the `doi` field, so those 22 references now ship
with **no resolvable link** (the rebuilt `main.bbl` has 16 `arxiv.org` links and
0 `doi.org` links). Before the edit they printed `[Online]. Available:
https://doi.org/...`. That is a regression, not a fix — see §5(c).

**(b) `related_work.md` and `closest_competitors.md` disagree with the paper**
(0.6952 vs 0.6638 as the perfect-attribution point; "AUC 0.558 and 0.446" vs the
paper's 0.568/0.547; "11 days of normal operation and 4 days with 36 attacks" vs
Goh's actual 11 days *total*, 7 normal + 4 attacked). The notes are not citations,
so this does not affect the table, but do not copy numbers from the notes into the
paper.

---

## 1. Citations in order of first use, with the claim each one carries

Numbering matches `main.pdf` [1]–[40]; all 40 keys are cited, none is orphaned,
and the reference list has no gaps or duplicates.

| # | key | first use | claim it is attached to |
|---|-----|-----------|--------------------------|
| 1 | `muhammad2026where` | intro §I | "candidate set already contains the fault … model changes look like the lever"; 79–100% mis-rank / 98–100% retrieval (related); "11 models avg 0.21, best 0.37" (intro); "better model has little room" (regimes) |
| 2 | `wang2026recallceiling` | intro §I | "a reranker cannot exceed its candidate set" |
| 3 | `dekleer1987diagnosing` | related §II-A | diagnosis = generate-and-test search over components |
| 4 | `kim2022rigorous` | related §II-A | evaluation protocols inflate detector scores |
| 5 | `fourure2021anomaly` | related §II-A | same sentence (protocol inflation) |
| 6 | `wu2021flawed` | related §II-A | dataset-level benchmark critique |
| 7 | `liu2024elephant` | related §II-A | dataset-level benchmark critique |
| 8 | `wenig2022timeeval` | related §II-A | dataset-level benchmark critique |
| 9 | `yang2012progress` | related §II-B | process graph carries disturbance origin → symptoms |
| 10 | `dong2023hierarchical` | related §II-B | recent work learns the graph / hierarchy |
| 11 | `jiang2024plantwide` | related §II-B | same |
| 12 | `srivastava2026counterfactual` | related §II-B | counterfactual defect attribution |
| 13 | `granger1969investigating` | related §II-B | Granger predictability as a causal primitive |
| 14 | `schreiber2000measuring` | related §II-B | transfer entropy as a causal primitive |
| 15 | `pham2024causal` | related §II-B | "causal inference helps microservice RCA only up to a point"; again in threats ("stronger estimators untested") |
| 16 | `jonnalagedda2026where` | related §II-B | causal-discovery assumptions violated on real data; again in threats |
| 17 | `reisach2021beware` | related §II-B | simulated-DAG benchmarks gameable |
| 18 | `sambasivan2021data` | related §II-C | data work, not model work, dominates failures |
| 19 | `sculley2015hidden` | related §II-C | data dependencies cost more than the model |
| 20 | `nakata2017bigdata` | related §II-C | yield systems join process history to outcomes; again in §IV-A |
| 21 | `ide2025crossprocess` | related §II-C | potential-loss attribution to process steps; again §IV-A |
| 22 | `miyaguchi2025wafer` | related §II-C | wafer-map trajectory-aware attribution under variable routes |
| 23 | `kuhn2021traceability` | related §II-C | traceability has a graph data model; again §IV-A |
| 24 | `leest2025observability` | related §II-C | ML observability practice has gaps |
| 25 | `reed2021modelling` | related §II-D | modelling cycle for simulation twins |
| 26 | `friederich2023validating` | related §II-D | validating data-driven DES twins |
| 27 | `bitencourt2024verification` | related §II-D | twin V&V systematic review |
| 28 | `vitale2025processmining` | related §II-D | process mining drives a twin for diagnosis |
| 29 | `hranisavljevic2026twinflow` | related §II-D | closest benchmark; ships material-flow graph; no traceability-coverage channel |
| 30 | `downs1993plantwide` | related §II-D | TEP limitation (fixed variables, fault-type label) |
| 31 | `goh2017dataset` | related §II-D | SWaT limitation; dataset used again (uncited) in threats |
| 32 | `geifman2017selective` | related §II-E | selective classification trades coverage for risk |
| 33 | `geifman2019selectivenet` | related §II-E | integrated reject option |
| 34 | `angelopoulos2024conformal` | related §II-E | conformal risk control certifies accepted set; again §VI |
| 35 | `pugnana2024benchmarks` | related §II-E | coverage–risk trade-off varies across data |
| 36 | `xin2021abstention` | related §II-E | abstention as a first-class objective |
| 37 | `westermann2026contextualizing` | related §II-E | 99.4% localised / 76.5% propagating |
| 38 | `roy2024exploring` | related §II-E | agentic LLM diagnosis on cloud/industrial incidents |
| 39 | `wang2024rcagent` | related §II-E | same |
| 40 | `khan2024faultexplainer` | related §II-E | same |

---

## 2. Verification table

Legend — **✓** record and claim both hold; **✓r** record holds, claim needs
hedging; **✗** must be fixed.

| key | verified? | problem | fix |
|---|---|---|---|
| `muhammad2026where` | ✓ record / **✗ claim (2 of 4 uses)** | Record exact: H. M. Muhammad, L. Pham, L. Barrière, S. Shetty, L. Pulga, F. D. Salim; NeurIPS 2026 Evaluations & Datasets; arXiv:2609.36686. **But the sentence "eleven state-of-the-art models average 0.21 top-1 and the best reaches 0.37" is not in this paper** — it reports ~9 baselines over 4 benchmark families, best CPS top@1 ≈ 0.333 (LLM) / 0.214 (BARO). Those numbers and the "propagation-aware benchmark" wording belong to Fang et al. (see §3.1). Second problem: regimes.tex uses it for "a better model over the same posteriors has little room", while the source's headline is that a reranker over the same candidates gains up to +12 pp. | Retarget the 0.21/0.37 sentence to a new `fang2026rethinking` entry. Drop or rewrite the regimes sentence. Keep the 79–100% / 98–100% uses (verbatim from the abstract). |
| `wang2026recallceiling` | ✓r | Single author (Zhaohui Wang) confirmed; arXiv:2609.27953, 2026. The bound is stated for leave-one-out evaluation, expected value, discounted top-k metrics, closed-candidate rerankers — "cannot exceed its candidate set" is a fair but loose paraphrase. | Add the qualifier: "for discounted top-$k$ metrics under leave-one-out evaluation, a closed-candidate reranker's expected score is bounded by the retrieved set". |
| `dekleer1987diagnosing` | ✓ | AI 32(1):97–130, 1987, DOI 10.1016/0004-3702(87)90063-4. Author order correct. | none |
| `kim2022rigorous` | ✓ | AAAI 36(7):7194–7201, 2022, DOI 10.1609/aaai.v36i7.20680. Supports "protocols inflate scores" (point adjustment). | none |
| `fourure2021anomaly` | ✓r | Record incomplete: **published** as ECML-PKDD 2021, Applied Data Science Track, pp. 3–18, DOI 10.1007/978-3-030-86514-6_1 (arXiv:2106.16020 is the preprint). Printed as a bare "…, 2021." | Convert to `@inproceedings` with booktitle, pages 3--18, that DOI. |
| `wu2021flawed` | **✗** | **Wrong year and no volume/pages.** Published record: IEEE TKDE **35(3):2421–2429, 2023** (early access 14 Sep 2021; Crossref still carries the 1-page advance record, so 2021 is not defensible). | `year={2023}, volume={35}, number={3}, pages={2421--2429}`. |
| `liu2024elephant` | ✓ | NeurIPS 2024 D&B; authors and title match the proceedings page. Pages/first page 108231 omitted. | optional: add `pages={108231}`. |
| `wenig2022timeeval` | ✓ | PVLDB 15(12):3678–3681, 2022. | optional: add `number={12}`. |
| `yang2012progress` | ✓ | J. Control Sci. Eng. 2012, article 478373 (Crossref: 1–10). | optional: `pages={1--10}` + articleno, or leave. |
| `dong2023hierarchical` | ✓ | IEEE TIM 72:1–11, 2023, DOI 10.1109/TIM.2023.3268464. | none |
| `jiang2024plantwide` | ✓ | IEEE TII 20(3):3232–3241, 2024. | optional: add `number={3}`. |
| `srivastava2026counterfactual` | ✓ | IJPR 64(23):10558–10579, 2026, DOI matches. | optional: add `number={23}`. |
| `granger1969investigating` | **✗** | **Truncated pages, missing issue.** Econometrica 37(**3**):**424–438**, 1969 (Econometric Society page). Printed as "vol. 37, p. 424". | `number={3}, pages={424--438}`. |
| `schreiber2000measuring` | ✓ | PRL 85(2):461–464, 2000. | none |
| `pham2024causal` | ✓r record / **✗ claim** | ASE 2024 confirmed (arXiv comment). Abstract supports "no method stands out … synthetic performance may not reflect real systems". It does **not** support threats.tex's "stronger estimators remain untested" — that paper tests 9 discovery + 21 RCA methods. Also no pages/DOI for the ASE version. | Keep the related-work use; drop the threats use. Add ASE pages/DOI or cite as arXiv. |
| `jonnalagedda2026where` | ✓r record / **✗ claim** | arXiv:2611.00484, 4 authors, verified; abstract does support "discovery requirements fail on real data". Same misuse in threats ("stronger estimators remain untested"). | Keep related-work use; drop threats use. |
| `reisach2021beware` | ✓ | NeurIPS 2021 confirmed via arXiv comment + proceedings. **Printed title breaks capitalisation**: "…DAG! causal discovery benchmarks may be easy to game". | Brace-protect: `{Beware of the Simulated {DAG}! {Causal} Discovery Benchmarks May Be Easy to Game}`. |
| `sambasivan2021data` | ✓ | CHI 2021, pp. 1–15, DOI matches. **Printed title breaks**: `““everyone wants to do the model work…”` (double quote + lower-cased "everyone"). | `{{``Everyone} wants to do the model work, not the data work''}` — or move the quoted phrase out of the title field. |
| `sculley2015hidden` | ✓ | NeurIPS 2015; 10 authors in the right order (proceedings page). No pages in bib. | optional: add the NeurIPS page range. |
| `nakata2017bigdata` | ✓ | IEEE TSM 30(4):339–344, 2017. | optional: `number={4}`. |
| `ide2025crossprocess` | ✓ | arXiv:2508.00895; abstract confirms Bellman reduction + real fab history. | none |
| `miyaguchi2025wafer` | ✓r | arXiv:2507.20357; NY CREATES fab confirmed in abstract. Preprint only in the bib, but the arXiv comment records publication at **SEMI ASMC 2025**. | optional: upgrade to the ASMC 2025 proceedings entry. |
| `kuhn2021traceability` | ✓ | IJCIM 34(5):549–566, 2021. | optional: `number={5}`. |
| `leest2025observability` | ✓ | arXiv:2510.24142, 4 authors; abstract supports "practices and gaps". | none |
| `reed2021modelling` | ✓ | Manufacturing Letters 28:54–58, 2021. | none |
| `friederich2023validating` | ✓ | WSC 2023, pp. 2860–2871, DOI matches. | none |
| `bitencourt2024verification` | ✓r | Authors/pages/DOI correct, but **volume 63 is the 2025 volume**; Crossref `issued` is 2024-05-29 (online first). Printed as "vol. 63, …, 2024". | `year={2025}` (issue year) or keep 2024 and add `note={online first, May 2024}`. |
| `vitale2025processmining` | ✓ | arXiv:2506.21502, 6 authors. No published venue recorded on arXiv. | none |
| `hranisavljevic2026twinflow` | ✓ | DAGStuhl OASIcs **vol. 148**, DX 2026, Article 7, **pp. 7:1–7:14**, DOI 10.4230/OASIcs.DX.2026.7, 7 authors — all confirmed in the PDF and the DROPS landing page. Claim checked in full text: "the implemented production logic can be represented as a directed material flow graph … made available to the evaluated methods as part of the expert knowledge"; no traceability-coverage variable exists anywhere in the paper. | none. (The "does not expose traceability coverage" half is an absence claim — true as far as the full text shows, but phrase it as "we found no …", not "it does not".) |
| `downs1993plantwide` | ✓r | CACE 17(3):245–255, 1993, DOI matches. The abstract does not state the label structure; "fault type, not culprit machine, is usually the label" is an inference from the 21 fault IDs. | Hedge: "labels are the injected fault (IDV 1–21), not a culprit asset". |
| `goh2017dataset` | ✓r | CRITIS 2016, LNCS 10242:88–99, Springer 2017 — all confirmed. But: (i) the abstract says **11 days total, first 7 normal, remaining 4 attacked**, not "11 days normal"; (ii) same claim-hedging as TEP (SWaT labels are attack windows, not fault types); (iii) the SWaT results in threats.tex are **uncited**. | Add `\cite{goh2017dataset}` to the SWaT sentence in §VII; hedge the label claim; note 11 days total if you ever state it. |
| `geifman2017selective` | ✓ | NeurIPS 2017 confirmed (proceedings): NIPS 31, pp. 4885–4894. | optional: add pages 4885--4894. |
| `geifman2019selectivenet` | ✓ | ICML 2019 confirmed (arXiv comment "Accepted to ICML 2019"); PMLR 97. | optional: add PMLR pages. |
| `angelopoulos2024conformal` | ✓ | ICLR 2024 confirmed (proceedings.iclr.cc 2024 + iclr.cc poster 19529); 5 authors, order correct. | none |
| `pugnana2024benchmarks` | ✓ | JDMLR 1(17):1–58, 2024 — matches the arXiv comment verbatim. | none |
| `xin2021abstention` | ✓ | ACL-IJCNLP 2021, pp. 1040–1051, DOI matches. | none |
| `westermann2026contextualizing` | **✗ format** | Record exact: IEEE Access **14**:110216–110233, 2026, DOI 10.1109/ACCESS.2026.3714676; abstract confirms "simulated modular production system benchmark across ten configurations", 99.4% localised, 76.5% propagating. **The `note` field is printed inside the reference**, so [37] reads like an abstract appended to a citation. | Delete the `note` field; the body already carries both numbers correctly. |
| `roy2024exploring` | ✓ | FSE 2024 Companion, pp. 208–219, DOI matches, 7 authors in order. | none |
| `wang2024rcagent` | ✓r | arXiv:2310.16340; CIKM 2024 confirmed by the arXiv comment. Booktitle claims CIKM 2024 but there are no pages/DOI. | Add CIKM pages/DOI, or cite as arXiv preprint. |
| `khan2024faultexplainer` | ✓ | arXiv:2412.14492; author line in the PDF is "Gonzalo E. Constante Flores", which matches the bib (arXiv metadata splits it oddly — ignore). | none |

---

## 3. Claims that need a different citation, or no citation

### 3.1 Blocking — wrong source for a specific number (intro.tex, sentence at `\cite{muhammad2026where}` on the "eleven models" line)

> "On a deliberately hard, propagation-aware benchmark, eleven state-of-the-art
> models average 0.21 top-1 and the best reaches 0.37."

This is not Muhammad et al. It is **Fang et al.**, whose benchmark is literally
named "Fault Propagation-Aware" and whose result is "mean Top@1 of only 0.21 …
best-performing model (MicroRCA) reaching just 0.37" over eleven recent models:

```
Aoyang Fang, Songhan Zhang, Yifan Yang, Haotong Wu, Junjielong Xu,
Xuyang Wang, Rui Wang, Manyi Wang, Qisheng Lu, Pinjia He.
"Rethinking the Evaluation of Microservice RCA with a Fault Propagation-Aware
Benchmark." Proc. ACM Softw. Eng. 3(FSE):1605-1627, 2026.
DOI 10.1145/3797100   arXiv:2510.04711
```
(Crossref record + arXiv abs page both checked; the arXiv PDF states "we evaluate
against eleven recent …".)

**Fix:** add `fang2026rethinking` and move the citation. Keep
`muhammad2026where` on the *next* claim (the 79–100% / 98–100% numbers), which it
does support verbatim.

### 3.2 Overreach — regimes.tex, "little room" sentence

> "The ranker already matches its teacher … so a better model over the same
> posteriors has little room `\cite{muhammad2026where}`."

The cited paper's central contribution is the opposite: a reranker over the *same*
candidate pool gains up to +12 pp top@1. **Fix:** delete the citation (the claim
is about your own teacher/ranker gap), or restate as "their audit shows reranking
is the binding stage in their settings; here the teacher–ranker gap is already
small".

### 3.3 Overreach — threats.tex, "stronger estimators remain untested"

> "That is evidence about our features, not a refutation of causal discovery;
> stronger estimators remain untested `\cite{pham2024causal,jonnalagedda2026where}`."

Neither paper claims stronger estimators are untested — Pham et al. test 9
discovery + 21 RCA methods, Jonnalagedda et al. measure which assumptions break.
**Fix:** drop the citation here, or replace with "causal estimators remain
fragile on real data [15], [16]" and say "we did not test them" without a cite.

### 3.4 Missing citation — threats.tex SWaT paragraph

> "we ran the frozen detector on SWAT-2015: it fired on all 35 attack segments …
> per-tick false alarm rate of 0.956 …"

No citation. The dataset is `goh2017dataset` (and the documented count is **36**
staged attacks over 4 days within an 11-day run; if you deduplicated to 35
segments, say so in a footnote). **Fix:** cite `goh2017dataset` and reconcile
35 vs 36, and fix the name ("SWaT", not "SWAT-2015") unless you mean the December
2015 release — in which case say "the December 2015 SWaT release".

### 3.5 Acceptable but hedge these (no new citation needed)

- related.tex §II-D: "the fault type, not the culprit machine, is usually the
  label" (TEP, SWaT). Supportable from the dataset designs, not from the
  abstracts; hedge to "labels are the injected fault or attack window, not a
  culprit asset".
- related.tex §II-A: "A reranker cannot exceed its candidate set" — add the
  discounted-top-k/leave-one-out qualifier (see table, `wang2026recallceiling`).
- related.tex §II-D: TwinFlow "does not expose traceability coverage as a channel
  to ablate" — true of the full text, but phrase as "we found no …".

### 3.6 Verified as claimed — do not touch

- `muhammad2026where`: "statistical baseline mis-ranks the true cause in
  79–100% of industrial cyber-physical cases" and "retrieval in microservice
  benchmarks is nearly solved (98–100%)" — **both sentences are verbatim in the
  abstract**, including the ranges.
- `westermann2026contextualizing`: 99.4% localised / 76.5% propagating, on a
  "simulated modular production system benchmark across ten configurations" —
  exact, and the paper text correctly carries both qualifiers.
- `hranisavljevic2026twinflow`: material-flow graph shipped as expert knowledge
  to the evaluated methods; no traceability-coverage knob. Confirmed in the PDF,
  not just the abstract.
- `kim2022rigorous` / `fourure2021anomaly`: both are protocol-inflation papers
  (point adjustment; contamination rate) and support the sentence they share.
- `downs1993plantwide` / `goh2017dataset`: records correct; only the label
  characterisation needs hedging (§3.5).
- `pham2024causal` / `jonnalagedda2026where` in related.tex: "causal inference
  helps microservice RCA only up to a point" and "assumptions … violated on real
  data" are supported by the abstracts.

---

## 4. Counts

| category | count |
|---|---|
| citations checked | 40 |
| bibliographic record wrong or materially incomplete | 4 (`wu2021flawed`, `granger1969investigating`, `fourure2021anomaly`, `bitencourt2024verification`) |
| citations whose attached claim is not supported | 3 keys / 4 uses (`muhammad2026where` ×2, `pham2024causal`, `jonnalagedda2026where`) |
| claims needing a different (new) citation | 1 (Fang et al. for the 0.21/0.37 sentence) |
| claims needing a citation added | 1 (Goh et al. for the SWaT results in threats) |
| outright unverifiable / not found | 0 |
| citations that could not be opened at a primary source | 0 |

---

## 5. Bibliography output in `main.pdf`

Checked with `pdftotext -layout` on the 16:34 build plus `main.blg` (BibTeX:
40 entries used, 0 warnings).

**(a) Numbering and completeness are clean.** [1]–[40] contiguous, no duplicate
entries, no entry without a year, no `??` keys, all 40 database entries cited.

**(b) [37] `westermann2026contextualizing` is malformed.** The `note` field is
appended to the reference, so the entry ends "…, 2026, evaluated on a simulated
modular production system benchmark across ten configurations; 99.4% root-cause
accuracy on localized faults, 76.5% on propagating faults. [Online]. Available:
https://doi.org/…". Delete the `note`.

**(c) 22 references lost their link in the 16:30 edit.** `main.bbl` now contains
0 `doi.org` URLs (16 arXiv URLs only). `IEEEtran.bst` prints no `doi` field, so
DOIs are now invisible to the reader. Restore `url = {https://doi.org/...}` for
the 22 DOI entries, or the bibliography ships with unresolvable-by-link records.

**(d) Capitalisation damage from titles that contain quotes/exclamation marks.**
[17] "…DAG! causal discovery…" and [18] `““everyone wants…` (double quote, and
"Everyone" lower-cased). Both need brace protection (see table).

**(e) Cosmetic venue gaps** that a reviewer will notice in an IEEE bibliography:
[15] and [39] print "in Proceedings of … 2024." with no pages; [5] prints as a
bare "2021." though it is an ECML-PKDD paper with pages 3–18; [23], [27] omit
the issue number; [13] prints "p. 424".

---

## 6. What I did not check

- I did not read the full text of `downs1993`, `dong2023`, `jiang2024`,
  `srivastava2026`, `kuhn2021`, `reed2021`, `friederich2023`, `bitencourt2024`,
  `yang2012`, `nakata2017`, `wenig2022`, `sculley2015` — for those I verified the
  record and treated the attached claim as a title/abstract-level paraphrase
  (each is a one-clause "recent work does X" statement, not a number).
- No page range was invented. Where the released record does not expose pages
  (Geifman ICML 2019, Sculley NeurIPS 2015, Pham ASE 2024, Wang CIKM 2024) I left
  it blank rather than fill it from memory.
- The paper's own experimental numbers (0.4595 / 0.5607 / 0.6638 / 0.6952,
  AUCs, CIs) were not audited; they are results, and the notes they came from
  disagree with the paper in three places (§0b).
