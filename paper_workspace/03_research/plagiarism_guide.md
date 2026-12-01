# Originality & similarity guide — Verdandi paper

**Checked 2026-12-01.** 22 SearXNG queries; official pages opened directly (IEEE, Crossref,
iThenticate/Turnitin guides, COPE, Text Recycling Research Project). SEO "plagiarism checker" sites
ignored. Scope: the 6–8 pp empirical workshop paper in `venue_rules.md` (26-machine SimPy twin,
frozen detector + two-stage ranker, observability thesis).

---

## 1. What IEEE actually checks, and what the numbers mean

IEEE screens via **Crossref Similarity Check**, running on **iThenticate** against the CrossCheck
publisher corpus plus crawled web and preprint sources
([IEEE CrossCheck overview, 2015](https://eds.ieee.org/images/files/Education/plagiarism_detection_prevention.pdf)).
The score is mechanical: *matching words ÷ total words*, recomputed after exclusions
([Crossref](https://www.crossref.org/documentation/similarity-check/similarity-report-understand/), updated 2020-05-19).

Crossref states the tool "does not check for plagiarism; it checks for similarity", and that a high
score can just mean a well-referenced paper. A same-author preprint match is explicitly *not* a
problem. Crossref also warns against hard auto-reject thresholds — yet IEEE uses them:

| Where | Rule |
|---|---|
| IEEE CrossCheck programme (2015) | flag at **30 %** overall (recommended) |
| Typical IEEE conference (IC-ASET 2027, MCSoC 2026) | ≤ **30 %** total, ≤ **10 %** to any single source |
| IEEE CIS *Transactions on AI* | ≤ **20 %**, "assuming statements are quoted and cited"; above = reject |

**The single-source number is what kills papers** — 25 % spread over 40 tiny matches survives; 12 %
from one abstract does not. And exclusion filters (bibliography, quotes, cited text, abstract,
methods, small matches) "are not perfectly accurate", so a quote-only defence is unreliable
([iThenticate guide](https://guides.ithenticate.com/hc/en-us/articles/27839726023565-Managing-filters-and-exclusions-in-the-new-enhanced-Similarity-Report)).

Misconduct vs common phrasing: IEEE defines plagiarism as use of someone else's work — "text, prior
ideas, processes, results, or algorithms" — without explicitly acknowledging the source (PSPB Ops
Manual §8.2.1, quoted on the [Author Center](https://journals.ieeeauthorcenter.ieee.org/become-an-ieee-journal-author/publishing-ethics/guidelines-and-policies/submission-and-peer-review-policies/)).
Fixed technical phrasing carries no authorial claim; a copied *sentence structure* carrying
someone's framing does, even with a citation attached.

---

## 2. Text recycling / self-plagiarism

COPE adopts the Text Recycling Research Project definition: reuse of prose, visuals or equations
that is (1) identical or substantively equivalent, (2) not presented as quotation, and (3) shares an
author with the prior document ([COPE](https://publicationethics.org/guidance/cope-position/handling-text-recycling-also-known-self-plagiarism)).
COPE judges case by case: how much overlaps, where (recycled methods more acceptable than recycled
discussion), and how transparent the author was.

IEEE's rule is operational, not numerical: when recycling your own text or figures you must
**(a)** indicate all recycled material and fully reference the original, and **(b)** if the prior
work is the basis of the new submission, state clearly how the new one differs. IEEE sets no cap on
reusing your own work — the 2015 guidance says referenced prior work disclosed to the publication
volunteer "is not considered author misconduct" — but individual editors set their own limits.

TRRP adds the practical half: disclose to *editors* (cover letter naming the prior work and where
the overlap sits) and to *readers* (a footnote: "This paper contains recycled material from the
following sources…") ([TRRP](https://textrecycling.org/resources/best-practices-for-researchers/)).

Exposure here is concrete: `docs/PAPER_OUTLINE.md`, `docs/RELATED_WORK.md`, `docs/M0B_*`,
`spike/REPORT*.md` and the earlier draft are all in the repo and, if any is public, crawlable.
Reusing *numbers* (0.4595 → 0.6638 → 0.5607 → 0.6952) is fine and expected. Reusing *sentences* is
not. Rewrite, don't patch: read a paragraph, close the file, write the claim from the results
ledger. Whatever survives word-for-word gets an explicit pointer in the cover letter.

---

## 3. Patchwriting vs acceptable paraphrase

Patchwriting, per Howard (1993), is "copying from a source text and then deleting some words,
altering grammatical structures, or plugging in one-for-one synonym substitutes"
([Howard, *A Plagiarism Pentimento*](http://www.citationproject.net/wp-content/uploads/2018/03/Howard-Plagiarism-Pentimento.pdf)).
Synonym-swapping does not launder it; a citation does not excuse it. **Test:** cover the source — if
you can only reconstruct your sentence by looking at theirs, it is patchwriting.

Examples (source sentences are representative abstract-style prose, anonymised — not quoted from any
specific paper):

| # | Patchwritten | Original |
|---|---|---|
| 1 | *Source:* "Graph neural networks have recently emerged as a promising direction for root cause analysis, yet their advantage over simple statistical baselines remains unclear."<br>*Patch:* "GNNs have recently emerged as a promising direction for RCA, but their advantage over simple statistical baselines is still unclear." | "Whether message passing over a service graph buys anything a per-machine quantile cannot is unresolved: the learned arm's margin is 0.379, and it vanishes once the signature is in-distribution." |
| 2 | *Source:* "Existing benchmarks evaluate methods in isolation and therefore fail to capture interactions between detection and localisation."<br>*Patch:* "Current benchmarks assess methods separately and thus do not capture interactions between detection and localisation." | "Pooled leaderboards score detector and ranker as one number, so a system that finds the fault but blames the wrong station looks identical to one that does neither." |
| 3 | *Source:* "We propose a lightweight framework that combines topology priors with causal discovery to improve interpretability without sacrificing accuracy."<br>*Patch:* "We present a lightweight framework combining topology priors and causal discovery to improve interpretability without losing accuracy." | "We hold the topology as a hard constraint on the candidate set, not a learned feature — which is why our gains track traceability (0.5607 → 0.6952), not architecture." |

**Quote when** the exact wording is the object of discussion, the source's phrasing *is* the claim
you are contesting, or rewording would distort a definition. In 6–8 pages that is two or three short
quotations at most — each raises your single-source match. Otherwise cite-and-rewrite.

---

## 4. Citation hygiene

- **Summary ≠ quotation.** A summary compresses the source's claim in your syntax and cites it.
- **Page numbers** for any specific number, definition or contested claim ("[12, p. 4]").
- **Datasets, software, tools** get real references: author, title, version, date,
  publisher/distributor, DOI/URL per the [IEEE Reference Guide](https://journals.ieeeauthorcenter.ieee.org/wp-content/uploads/IEEE-Reference-Guide.pdf),
  which follows FORCE11 for code. SimPy, NumPy, scikit-learn, PyRCA, Merlion, RCAEval each get an
  entry with version, cited at first use.
- **Your own prior work** is cited like anyone's, plus the "how this differs" sentence IEEE requires.
- **Never cite what you have not read.** `RELATED_WORK.md` admits its entries are "abstract level
  only" with URLs to re-resolve. Until verified, cite only what the abstract supports and drop any
  figure you cannot find in the PDF.

---

## 5. AI text and AI-use policy (2025–2026)

IEEE: AI-generated content — text, figures, images, **code** — **must be disclosed in
Acknowledgments**, naming the system and the affected sections with a brief note on the level of
use. AI for editing and grammar is "generally outside the intent" (disclosure recommended, not
required); exclude the reference list so citations are not rewritten
([Author Center](https://journals.ieeeauthorcenter.ieee.org/become-an-ieee-journal-author/publishing-ethics/guidelines-and-policies/submission-and-peer-review-policies/),
[IEEE Open, 2024-04-16](https://open.ieee.org/author-guidelines-for-artificial-intelligence-ai-generated-text/)).

Authorship: **AI cannot be an author.** COPE (13 Feb 2023; v1 20 Aug 2024) — AI tools cannot take
responsibility, assert conflicts of interest, or manage copyright; authors stay "fully responsible
for the content … even those parts produced by an AI tool"
([COPE](https://publicationethics.org/guidance/cope-position/authorship-and-ai-tools)). IEEE RAS
adds that AI may not be listed *or cited* as an author
([RAS](https://www.ieee-ras.org/publications/guidelines-for-generative-ai-usage/)).

Human-verify always: every citation and DOI, every number against the results ledger, every claim
that a baseline does or does not exist, every attribution of a position to another author. A
fabricated reference is misconduct regardless of who — or what — generated it.

---

## 6. Pre-submission workflow

1. **Draft original-first** — from the results ledger, never by editing a source paragraph.
2. **Self-check.** Crossref Similarity Check is member-only; ask your library/supervisor for an
   iThenticate account and run the *same* repository set the venue uses
   ([Crossref](https://www.crossref.org/services/similarity-check/)). Free web checkers index a
   fraction of paywalled literature and cannot see the CrossCheck corpus — a clean free report is
   *no evidence*, never clearance.
3. **Read the report by source, not by score.** Sort descending; ≥2 % to one source is a rewrite
   candidate regardless of the total.
4. **Fix in order:** single-source blocks ≥5 %, related work, methods boilerplate, abstract
   (indexed and matched hardest), everything else. Re-run; if a block barely moved, you patchwrote.
5. **Write the disclosure artifacts:** cover letter naming overlapping work and the delta;
   Acknowledgments AI statement; data/code availability.

**10-point checklist**

1. Total fits the venue cap (30 % conference / 20 % IEEE CIS journals).
2. No single source above 10 % (5 % is the safer working target).
3. No related-work sentence traceable to an abstract.
4. Quotations marked, cited, with locators; ≤3 total.
5. Reused numbers either new or explicitly attributed to the prior work.
6. Overlapping own work cited *and* the delta stated in the cover letter.
7. Datasets, software, tools fully referenced with versions.
8. AI use disclosed per IEEE wording, or absent.
9. Every reference resolves; every cited claim exists in the cited text.
10. A second reader has diffed the draft against `RELATED_WORK.md` line by line.

---

## 7. Special risks for this paper

- **The related-work doc.** `RELATED_WORK.md`'s "key abstract detail" cells are compressed source
  language and will read as patchwriting if pasted. It is a *lead list*, never a draft: re-read each
  source in full text and re-express it from your understanding of the method.
- **Boilerplate methods.** Discrete-event simulation, fault injection, quantile thresholds and
  k-fold splits match dozens of papers — low risk *if* generic. The risk is borrowing a distinctive
  description, e.g. someone's particular injection protocol or naming scheme. Describe what you
  actually did, with your machine names and injection counts.
- **Numbers in prior docs** are correct to reuse; any *sentence* explaining them that already exists
  in `RESULTS_LEDGER.md` gets rewritten, and the report cited if public.
- **The observability thesis is the originality anchor.** Six feature arms moving pooled top-1 by
  ≤0.002 is a claim nobody else has made — lean on it in abstract and intro, where similarity
  pressure is highest.
- **Preprint/workshop overlap.** If an earlier version circulates (TechRxiv, arXiv, a course report),
  expect a self-match and pre-empt it in the cover letter: same-author preprint matches are
  expressly acceptable to Crossref; an unexplained 18 % match is not.
- **Double-blind venues** (ICMLA, ICSE DeepTest): self-citation in the third person, repo link
  anonymised — otherwise your own docs de-anonymise you.

---

## 8. What not to do

- **No paraphrasers or spinners.** They produce exactly the pattern reviewers flag, and IEEE holds
  you responsible for tool-produced text.
- **No unverified citations.** The fastest route from "revise" to "reject and report";
  abstract-only provenance is a fabrication risk until checked.
- **No salami slicing.** Splitting twin, ranker and negative results into three submissions without
  cross-citation is duplicate publication; IEEE requires disclosure of related submissions.
- **No concurrent submission.** "Multiple submissions" must be disclosed to every editor involved;
  workshop-then-journal is fine *only* with disclosure and a stated delta.
- **No gaming the report.** Sentence splitting, synonym swaps or bibliography padding to push the
  percentage down is itself evidence of intent.

---

### Sources

IEEE Author Center, *Submission and Peer Review Policies* (accessed 2026-12-01) · IEEE PSPB Ops
Manual §§8.2.1, 8.2.4 · IEEE *CrossCheck Overview* (2015) · IEEE *Reference Guide* · IEEE Open, *AI
Author Guidelines* (2024-04-16) · IEEE RAS, *Generative AI Usage* · IEEE CIS TAI *Review Process* ·
IC-ASET 2027, MCSoC 2026 similarity pages · Crossref, *Understanding your Similarity Report*
(2020-05-19), *Similarity Check* service · iThenticate filters guides · COPE, *Handling text
recycling*, *Text recycling guidelines for editors* (2016-07-22), *Authorship and AI tools*
(2023-02-13) · Text Recycling Research Project, *Best Practices for Researchers* · Howard, "A
Plagiarism Pentimento" (1993) · Citation Project, *What is (and isn't) Plagiarism?*
