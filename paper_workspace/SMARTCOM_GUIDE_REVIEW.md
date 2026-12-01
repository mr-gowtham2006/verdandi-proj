# Critical review of `SmartCom_Paper_Revision_Guide.docx`

Source: teacher feedback on the 8-page PDF, dated 2026-12-01.
Reviewed against: `paper/main.pdf`, `paper/sections/*.tex`, `paper_workspace/02_claims_ledger.csv`,
`artifacts/*.json`, `paper_workspace/originality/`, and the live repository.
No paper files were changed for this review.

---

## 1. Verdict in one paragraph

The guide is **useful as a checklist, not authoritative as a review**. About 60% of it is
sound and worth acting on, 25% is already implemented in the current PDF, and 15% is
generic, over-cautious, or factually off for this manuscript. Its single most important
point is conditional and buried: **if the target is SmartCom/Springer LNNS, the current
IEEEtran two-column layout is the wrong template and the 8-page budget is probably wrong
too.** Everything else is secondary until that is confirmed. The guide appears to be
generated from the PDF only, without the repository or experiment logs, which explains
why it asks for things that already exist and cannot verify the ones that do not.

---

## 2. The one issue that outranks the rest: venue and template

The guide says the PDF is "visibly in an IEEE-like two-column numbered-reference layout"
and that the authors must "obtain the exact SmartCom/Springer proceedings template".
It then hedges: "Confirm with the organisers whether the applicable template is the
LNNS/Springer template and whether the paper is expected in one or two columns."

That hedge is the honest part. Springer LNNS is normally **single column**, with a
different title block, heading style, caption style and reference format, and often a
different page allowance. If SmartCom uses LNNS:

- the 8-page two-column layout is not a valid submission format;
- the page count will change substantially after conversion;
- figure widths, table widths and the abstract length all need re-laying out;
- the reference style changes from IEEE numeric to Springer numeric.

**Do not start by converting.** Confirm three things with the CFP or organisers first:

1. Is the target SmartCom 2026, and is the proceedings LNNS?
2. Is the template single-column or two-column?
3. What is the page/word limit, and do references count?

If the answer is "IEEE", ignore this whole section. If the answer is "Springer LNNS",
the template conversion is the first task, not the last, because it changes the space
budget for every other recommendation.

---

## 3. What the guide gets right (and is worth doing)

### 3.1 Submission blockers

| Item | Status in current PDF | Action |
|---|---|---|
| `[Faculty Advisor (to be added)]` on page 1 | Still present | Remove or fill before submission. This is a real desk-reject risk. |
| Author metadata and corresponding author | Four authors with emails; no corresponding author marked | Confirm with the authors; Springer may require one. |
| Fifth creator in artifact metadata | `zenodo.json` and `CITATION.cff` list Vani Krishnaswamy, not in the paper | Decide: advisor or remove. Inconsistency is visible. |
| Template and length | IEEEtran, 8 pages | Confirm venue before changing anything. |

### 3.2 Numbers and labels

Most of this is already done, but two labels are still incomplete:

- 0.4595 is labelled the identity-free arm, 0.4579 the deployed arm — **done** in abstract,
  introduction and §III-E.
- 0.6638 vs 0.6636 — **done** in §V-E (“0.6636 versus 0.6638”).
- 0.6952 is labelled a per-family configuration score, not an upper bound — **done** in
  abstract, introduction, §V and conclusion.
- **0.875 is not yet labelled “family-conditioned” at first use.** It is qualified in §VII,
  but the abstract and Table II still read as if it were a blind result. Add
  “family-conditioned” to the abstract sentence and the table caption. This is cheap and
  the guide is right to insist on it.

### 3.3 Loss terminology

The guide is right that the injected `loss` is a **frozen sensor sample**, not physical
material loss. The current paper already says this in the abstract (“Loss is recorded as a
frozen sensor”), §IV-D and §VII. What remains is consistency:

- The fault family is still called `loss` in tables and prose because that is the
  generator’s name. Keep it, but add one definition sentence: “`loss` is the generator’s
  name for a sensor freeze; it is not material loss.”
- Do not rename the family throughout; that would break the link to `docs/SIM_SPEC.md`
  and the code. Define once, then use consistently.

### 3.4 Wording that is genuinely too strong

| Current text | Problem | Better |
|---|---|---|
| §V-C “Realistic attribution” | The corruption is uniform, memoryless and zero-background; “realistic” overclaims | “Controlled partial attribution” |
| §VII “The twin is validated internally” | Mass conservation and digests are **verification**, not validation | “verified internally” |
| §II “What this literature does not do…” | Broad negative claim | “In the studies reviewed here, traceability is not isolated as an experimental variable.” |
| Abstract “not model size” | No capacity sweep | Keep the qualifier “on this instrument”, which is already there |

These are small edits with real credibility value.

### 3.5 Reproducibility gaps the guide correctly identifies

These are the substantive additions, in order of value:

1. **Plant topology table or diagram.** 26 machines, line/assembly/rework roles, directed
   edges, buffer capacities, AGV fleet. Currently prose only. This is the biggest
   representation gap.
2. **Fault-injection table.** Family, injected variable, modification, onset/duration,
   severity, affected machines, expected signature. `docs/SIM_SPEC.md` already has the
   values, so this is mostly transcription, not new work.
3. **Stage ladder table.** Detector → teacher → ranker → genealogy/validity/timing → gate,
   with the input, output, denominator and metric for each. This also answers the
   “0.432–0.436 vs 0.4595” confusion in one place.
4. **Genealogy corruption formula.** One equation: each event stays at the true station
   with probability `c`, otherwise is reassigned uniformly over the 26 machines (including
   the true one). The current prose is ambiguous and the guide is right to ask.
5. **Family-wise n and uncertainty.** Table II has per-family values but not `n=600` per
   family or the bootstrap interval. Add `n` to the caption and say which columns have CIs.
6. **Teacher out-of-fold statement.** The paper says folds are episode-grouped, but does
   not explicitly say the teacher votes used by the ranker are out-of-fold. Verify in
   `scripts/eval_stacked.py` and add one clause if true.

### 3.6 The sharpest experimental criticism

This is the best paragraph in the guide:

> “A second model seed on the same generated data is not independent simulation
> replication.”

Correct. The paper reports a second **configuration** (buffer/AGV changes) and a second
model seed, but not multiple independent **generation** seeds. The current text already
says “one topology, one fault, one seed”, but it does not spell out that the second seed
is not replication. Either run 3–5 generation seeds (expensive) or state the limitation
plainly and call the study a single-seed controlled experiment. The guide is right that
this limits generalisation.

### 3.7 Severity analysis

The guide asks for per-family incipient vs caricature results. The current paper reports
only pooled 0.632/0.284 because the earlier per-family rung numbers were unsourced and
were removed. This is a real gap, but it is fixable: `verify_headline.py` already has the
machinery and the `mag_sigma` column exists in the battery shards. Recompute per-family
rungs from the artifacts rather than reinstating the old numbers.

---

## 4. What is wrong, stale, or should be ignored

### 4.1 The “paper files” URL bug is a false positive

The guide says to fix “paper files” in a URL. The `.bib` and `.bbl` contain
`paper_files`, and the rendered PDF shows `paper_files` correctly. `pdftotext` drops the
underscore in extraction; the printed URL is fine. **Do not “fix” this** — changing it
would break a correct URL.

### 4.2 First person is not a Springer rule

“Remove first-person phrasing if required” is conditional, and LNNS does not prohibit
“we”. Most Springer engineering papers use it. Ignore unless the CFP explicitly says
otherwise. Rewriting “We built” to “This study develops” would make the prose worse, not
more publishable.

### 4.3 “Reduce numerical density” conflicts with the paper’s audit style

The abstract is dense, but that density is the contribution: every number is traceable.
A better compromise is to drop the **intermediate** numbers (0.092, 0.002, 0.116) and keep
the headline chain 0.4595 → 0.5607 → 0.616 → 0.686 → 0.6952. Do not strip the audit trail
to make it read like a magazine.

### 4.4 A formal RQ1–RQ3 list is optional

The guide wants three research questions. The introduction already asks the central
question and answers it in the contributions. A three-item RQ list would add structure
but also eat 8–10 lines and can read as formulaic. If the venue is Springer and there is
space, add a compact sentence (“The study asks three questions: …”) rather than a display
list.

### 4.5 A literature comparison table is high effort, high risk

The guide asks for a study/domain/topology/genealogy/data/limitation table. To do it
honestly you must read each cited paper, not just its abstract. With 30 references and a
deadline, the risk of misrepresenting a paper is higher than the benefit. A short
paragraph naming the three closest works and exactly what they do not vary is safer.

### 4.6 “Add a GRU/TCN and a graph baseline” is a different paper

The guide says add at least one temporal and one graph baseline. That is a multi-day
experiment and a different contribution. The paper already states that no sequence or
message-passing model was trained and that the causal-feature result is
implementation-bounded. Narrow the claim; do not pretend to have run the baseline.

### 4.7 “Five independent generation seeds” is right but not free

This is the most expensive valid recommendation. If it cannot be done before the
deadline, the honest move is to label the study as single-seed and remove any implication
of replication. The current §VII is close; make it explicit.

### 4.8 A 0% attribution point is not meaningful

At `c=0` every event is scattered and the root has no record; the result is pure noise and
adds nothing beyond the 25% point. The useful curve is 25/50/75/100 plus topology-aware
and neighbour-only scattering, which the paper already has.

### 4.9 The title change is a downgrade

“From Alarms to Origins: Detection, Traceback, and the Traceability Ceiling in a Factory
Twin” is memorable and accurate; the paper says “twin” and “simulated” in the first
paragraph. The proposed “A Traceability-Aware Root-Cause Diagnosis Study in a Simulated
Factory Twin” is longer and weaker. If the venue is strict about implying real deployment,
add “Simulated” to the current title, not replace it.

### 4.10 Several “missing” items are already in the paper

The guide asks for things that exist:

- episode-grouped, family-stratified folds and leakage control — §III-D/§III-E;
- the 2,100/2,100 selective split and faulted-only caveat — §VI;
- SWaT as negative transfer, “fires on everything” — §VII;
- 0.6952 as a configuration score — abstract, §V, conclusion;
- 0.4595 vs 0.4579 — abstract, §III-E;
- “realistic” genealogy caveat — §V-C/§VII.

This is the strongest evidence that the guide was written from the PDF without the repo,
and that it should be treated as a prompt list, not a verdict.

---

## 5. Priority matrix

### Do now (1–2 hours, no new experiments)

1. Remove the faculty-advisor placeholder or fill it.
2. Confirm the venue/template with the organisers.
3. Add “family-conditioned” to the 0.875 delay at first use.
4. Rename “Realistic attribution” → “Controlled partial attribution”.
5. “validated internally” → “verified internally”.
6. Bound the literature claim (“in the studies reviewed here”).
7. Add the genealogy corruption formula.
8. Add `n=600` per family and the CI note to Table II.
9. Add one explicit future-work sentence.
10. Decide the fifth-author metadata mismatch.

### Do before submission if time (1 day)

1. Plant topology table or diagram.
2. Fault-injection table.
3. Stage ladder table (detector → ranker → gate).
4. Per-family severity recompute from artifacts.
5. Full attribution curve (25/50/75/100) in one table/figure.
6. Teacher out-of-fold clause, after verifying the code.

### Do only if the deadline allows (days)

1. 3–5 independent generation seeds.
2. A TCN/GRU baseline on the full window.
3. A graph/message-passing baseline.
4. Realistic MES records: background scrap, missing events, false positives, latency.
5. Physical material-loss injection (a different paper).

---

## 6. Bottom line

- **Keep:** the venue/template warning, the loss-vs-material-loss distinction, the
  “family-conditioned” label, the verification-vs-validation wording, the topology/fault/
  stage tables, the independent-seed criticism, and the severity request.
- **Ignore:** the URL “fix”, the first-person rewrite, the formal RQ list, the literature
  comparison table, the new baselines as a precondition, the 0% point, and the title
  replacement.
- **Already done:** the number labels, the 0.6952 relabel, the loss caveat, the SWaT
  negative-transfer framing, the selective-gate caveats, the figure/font fixes.
- **The only item that can invalidate the rest:** the Springer template. Confirm it
  before spending a day on any other formatting change.

The guide is a reasonable safety checklist from someone who read the PDF carefully. It is
not a substitute for the experiment log, and it overstates a few generic points. The
highest-value revision is not any single wording change; it is deciding the venue, then
adding the three tables (topology, fault injection, stage ladder) that make the paper
reconstructible.

---

## 7. Applied in `paper/smartcom-revision` (2026-12-01)

The author asked for the valuable changes to be implemented, keeping the paper at 8 pages.

| Change | Status |
|---|---|
| Gowtham email | Fixed to `gowthammr2006@gmail.com` everywhere (paper, PDF, check text). |
| Author block | Rebuilt as a 2x2 per-author grid: name, department, institution, city/country, email. Faculty advisor added as a labeled footnote (Prof. Megha S, s.megha@bmsit.in), not as an author. |
| Artifact authors | `zenodo.json` and `CITATION.cff` reduced to the four verified authors; name order corrected. Fifth creator removed. |
| 0.875 delay | Labelled “family-conditioned” in the abstract and Table II caption. |
| “Realistic attribution” | Renamed “Controlled partial attribution”. |
| “validated internally” | Changed to “verified internally”. |
| Literature claim | Bounded to “In the studies reviewed here…”. |
| Genealogy corruption | Added the probability model: true station with probability `c`, otherwise uniform over 26. |
| Table II | Added “Each family has 600 episodes.” |
| Future work | Replaced the “Two problems remain” paragraph with a forward-looking Future Work subsection: second topology, realistic MES records, material-loss injection, independent seeds, sequence/graph model, served family classifier. Renamed “The remaining family” to “The timing lever”. |
| Page count | 8 pages after trimming three low-value references and redundant prose. |

Not applied: Springer/LNNS conversion (the supplied template is IEEE), first-person rewrite (not required), formal RQ list, literature comparison table, new GRU/graph baselines, independent generation seeds, physical material-loss injection. Those remain decisions or experiments, not wording fixes.
