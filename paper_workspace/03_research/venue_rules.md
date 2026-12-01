# Venue analysis — Verdandi (factory-twin root-cause diagnosis, 6–8 pp empirical workshop paper)

**Checked: 2026-12-01.** Method: 24 SearXNG queries; official venue sites opened directly for
deadlines, page limits, templates and review model. Where a 2027 CFP is not yet posted, the
2026 rule is quoted and labelled as such — do not treat those as final.

Paper shape assumed: 26-machine SimPy discrete-event factory twin, frozen detector + two-stage
ranker, abstaining confidence gate; headline pooled top-1 = 0.4595 sensor-only → 0.6638 station
accounting → **0.5607 at 50 % attribution** → 0.6952 perfect traceability. No new algorithm;
the claim is an **observability** thesis (six feature arms moved pooled top-1 by ≤0.002).

---

## 1. Master table

| Venue | Pages | Template | Blind | Archival | Next deadline | System |
|---|---|---|---|---|---|---|
| **PHM 2027** (19th, Queen Mary, Long Beach, Sep 27–29 2027) | **no hard limit**; "full length only" | PHM Society Word/LaTeX (not IEEEtran) | single-blind (names required) | yes, PHM proceedings (OJS) | **abstract 20 Dec 2026**; full paper 18 Apr 2027 | papers.phmsociety.org |
| **IEEE ICPHM 2027** | **8 max** (incl. refs) | PHM templates accepted; IEEE two-col expected | single-blind | yes, IEEE Xplore | ~Mar 2027 (2026: 1 Mar) | EDAS/portal |
| **IEEE ETFA 2027** (Pisa, Sep 7–10) | **6–8, hard max 8**; <5 auto-rejected | IEEEtran `conference` | single-blind | yes, Xplore | ~Apr 2027 (2026: 19/29 Apr) | IES portal |
| **IEEE INDIN 2027** (Lisbon, May 10–14) | **6 incl. refs**, +2 paid | IEEE two-column | single-blind, 3 reviewers | yes, Xplore | **12 Jan 2027** | IES portal |
| **IEEE CASE 2027** | 6 incl. refs, +2 @ $150/p; >8 returned unreviewed | IEEE double-column | single-blind | yes, Xplore | ~Mar 2027 (2026: 15 Mar) | PaperPlaza |
| **IEEE ICMLA 2026/27** | 8 max incl. refs (6 regular +2 @ $50/p); short 4 | IEEE double-column | **double-blind** | yes | 2026 round closed | CMT |
| **IEEE DSAA 2027** | 7 technical + unlimited refs | IEEE 2-col US letter | not stated on page checked | yes | 2026 round closed | OpenReview |
| **ICSE 2027 DTwiSE** | 8 full / 5 short **incl. refs** | IEEEtran 10pt `conference` | **single-blind** | yes, ICSE Companion | **passed (20 Nov 2026)**; notify 11 Dec | HotCRP |
| **ICSE 2027 workshops (general)** | 8 regular / 5 short, no paid pages | IEEE | per-workshop | yes, IEEE | passed (13 Nov 2026) | HotCRP |
| **ICSE 2026 DeepTest** | 8/4/5 incl. refs | ACM `sigconf` | **double-blind** | yes, ACM | reference only | HotCRP |
| **ACM SIGSIM PADS 2027** (Atlanta, Jun 9–11) | 10 full **excl.** refs; short 4; EA 2 incl. | ACM proceedings | single-blind | yes, ACM DL | 2027 TBA (2026: 31 Oct / 23 Jan) | EasyChair |
| **WSC 2027** (San Diego, Dec 12–15) | **12 incl. 150-word abstract**; EA 2 pp | WSC Word/LaTeX | single-blind | yes ACM/IEEE + I-Sim | ~Apr 2027 | INFORMS portal |
| **NeurIPS/ICML workshops** | 4–9 main text, refs free | NeurIPS style | usually double-blind | **non-archival** | 2027 TBA (NeurIPS 2026 closed) | OpenReview |

---

## 2. Detail that changes how you write the paper

**PHM 2027.** Two-round: optional abstract (extended to 20 Dec 2026) then full paper 18 Apr 2027,
notification 13 Jun 2027 (17 May for visa cases), finals 15 Aug 2027. The 2027 theme is
"Trustworthy AI for Resilient Systems" and the topic list names *Digital Twins, Model-Constrained
Neural Twins* and *Smart Manufacturing … CNC/Industrial Robotics* explicitly. Review is
editor → TPC member → review manager → reviewers, with an explicit "request a revision" outcome,
so a paper that is honest but thin on novelty can survive one round. No page cap is the single
biggest reason this venue fits a 6–8 page paper that needs a negative-results section: you are not
fighting a 6-page ceiling to fit the battery. Only full papers are accepted (no extended-abstract
route except the invited one-pagers).

**IEEE ICPHM.** The IEEE-financed sibling (2026: Toronto, 1–3 Jun; submitted 1 Mar, notified
3 Apr, camera-ready 15 Apr — a ~5-week cycle). Standing author guidance is a **maximum 8-page
draft** on the PHM Word/LaTeX template, IEEE Xplore archival. 2027 CFP is not posted; phmconf.org
is JS-rendered so nothing is scrapable. Assumes you can wait until ~March.

**ETFA / INDIN / CASE — the three IES conferences.** ETFA explicitly wants *"full regular papers
(6–8 pages) … original research"* and auto-rejects anything under 5 pages; final papers are capped
at 8 "without exceptions". INDIN is tighter: 6 pages **including references**, 2 MB PDF, +2 pages
for a fee, three reviewers, single-blind, plagiarism-screened, WIP track at 4 pages. CASE is
6 pages incl. refs, +2 at $150/page, >8 returned without review, and its *Industry* category
requires at least one industry co-author — so this paper must go to the regular track.

**ICMLA / DSAA / ICAA.** ICMLA is the friendliest ML-venue format (8 pages incl. refs) but
double-blind, and double-blind hurts here: your artefact is a named internal system, and the
"we built a twin at our college" framing is exactly what anonymisation strips. DSAA gives 7 pages
of content plus free references and uses OpenReview. ICAA (10 pages incl. refs, EDAS) has no live
2026/27 CFP I could verify — treat as dormant.

**SE-for-ML workshops.** ICSE 2027 runs a **DTwiSE — Digital Twin Software Engineering** workshop
whose topic list is almost a paraphrase of this paper: *"Deployment, monitoring, observability, and
maintenance of DT software"*, *"empirical studies, industrial experience reports, metrics, and
evaluation methods for DT engineering"*. Full papers 8 pages incl. refs, IEEEtran 10pt, single-blind,
HotCRP, published in the ICSE 2027 Companion. Its deadline (20 Nov 2026) has passed; notification
is 11 Dec 2026. **This is the correct home for the observability framing — target the next edition.**
DeepTest is a poor fit (testing DL systems, double-blind, ACM sigconf). NeurIPS/ICML industrial-ML
workshops are non-archival and typically 4–9 pages excluding references, but ML-for-Systems is about
systems performance, not diagnosis; a workshop there would not know what to do with a 0.5607 top-1.

**Simulation venues.** WSC accepts 12 pages including a 150-word abstract, archival in ACM/IEEE
proceedings plus I-Sim, and has a Modeling & Analysis of Semiconductor Manufacturing (MASM) track
that is the natural reviewer pool for a 26-machine cellular plant. PADS 2027 (Atlanta) wants a
*modelling-and-simulation* contribution — 10 pages excluding refs, two-phase review, optional
artifact badging, possible TOMACS special issue — and will read a diagnosis pipeline built on SimPy
as an application, not an M&S advance.

---

## 3. Recommendation

| | Venue | Deadline | Format | Fit | Why |
|---|---|---|---|---|---|
| **1** | **IEEE INDIN 2027** | 12 Jan 2027 | 6 pp incl. refs, +2 paid, IEEEtran, single-blind, Xplore | industrial informatics + factory twin; empirical/negative result tolerable | Only venue where the timeline fits a Dec-2026 draft, review is 5 weeks, and the audience already accepts simulated factory evidence. **0.5607 is competitive** as an "empirical characterisation" paper if the abstention gate and the 0.4595→0.6638→0.6952 ladder carry the argument. |
| **2** | **PHM 2027** | abstract 20 Dec 2026; paper 18 Apr 2027 | no page cap, PHM template, archival | strongest topical match (digital twins, smart manufacturing, trustworthy AI) | No page ceiling means the negative results and the feature-arm table survive review intact. Reviewers there reward "experimental procedures detailed enough to replicate". Highest prestige of the three; **0.5607 is competitive** because PHM routinely publishes simulation-based and prototype papers. Submit the abstract now, decide in April. |
| **3** | **IEEE ETFA 2027** | ~Apr 2027 | 6–8 pp, max 8, IEEEtran | factory automation, "AI for CPS in automation" track | Safest IEEE-branded fallback with a long window; single-blind; 8-page ceiling exactly matches the paper. **0.5607 is competitive** only if framed as a system/observability study rather than an accuracy result. |

**Deliberately not recommended as primary:** DTwiSE/ICSE (best conceptual fit, deadline gone —
hold for 2028), WSC (fallback if PHM rejects; 12 pages is generous), ICPHM (fine but redundant with
PHM and a later, less certain deadline), ICMLA/DSAA (double-blind + "where is the new algorithm").

---

## 4. Desk-reject and near-desk-reject flags

- **CASE industry track** — requires an industry co-author. Desk-reject if submitted there.
- **ETFA** — under 5 pages auto-rejected; >8 pages rejected. A 6-page paper is fine, a 4-page
  "short" version is not.
- **INDIN** — 2 MB PDF cap and a hard 6-page count that *includes* references; over-length or
  IEEE-incompatible template is rejected without review.
- **ICMLA / DSAA / ICSE workshops** — double-blind (ICMLA, DeepTest) means the system name,
  institution and repo links must go; a template deviation is an explicit desk-reject in DeepTest's CFP.
- **PADS / WSC** — no desk reject, but a "no M&S contribution" verdict is effectively fatal.
- **Any venue requiring real-plant data:** none of the CFPs above says so in writing. The risk is
  reviewer-level, and it is real at ICPHM and PHM, where "asset-specific" validation is the norm.
  Mitigate in the abstract: state up front that this is a digital twin, that the twin is the
  instrument, and that the contribution is the observability limit — not a claim about a real plant.
- **"Requires a novel algorithm"**: none states it, but ICMLA/DSAA/NeurIPS reviewers will apply it
  by default. ETFA's "significant and novel research results" phrasing is the closest written risk.

## 5. Cross-cutting compliance

- **AI disclosure** — IEEE PSPB 8.2.1.B.10 applies to ETFA, INDIN, CASE, ICMLA, DSAA and ICPHM:
  AI-generated text/figures/code must be disclosed **in the acknowledgments**, naming the system and
  the sections, with the level of use. Grammar editing is generally out of scope. Add the sentence
  now; retrofitting it at camera-ready is where people get caught. PHM Society publishes no
  equivalent gen-AI clause that I could find — say so in the cover letter rather than staying silent.
- **Data/code availability** — none of these venues *requires* it. ICSE has formal Open Science
  policies and PADS offers artifact badging; everywhere else a repository link in the abstract or a
  footnote is optional but strongly improves the odds for a negative-result paper.
- **Ethics** — no human subjects; no IRB needed anywhere. The honest-reporting obligation is
  internal: the 0.5607 and the 0.032 clean-fire rate must both appear in the abstract.
- **ORCID** — required by IEEE at DTwiSE and near-universal at IES conferences; get all authors
  registered before the INDIN deadline.

## 6. Sources (all checked 2026-12-01)

- PHM 2027 CFP — https://phm2027.phmsociety.org/phm2027/ · key dates — https://phm2027.phmsociety.org/key-dates/ · submission rules — https://phm2026.phmsociety.org/submission-instructions/ · page policy — https://papers.phmsociety.org/index.php/phmconf/about/submissions · templates — https://phmsociety.org/publications/publication-templates/
- ICPHM — https://phmconf.org/ (JS-rendered) · 8-page guidance — http://www.ieeereliability.com/PHM2024/authorresources.html · 2026 dates — http://www.wikicfp.com/cfp/servlet/event.showcfp?eventid=195473
- ETFA 2027 — https://etfa2027.ieee-ies.org/ · 2026 author rules — https://etfa2026.ieee-ies.org/for_authors/
- INDIN 2027 — https://indin2027.ieee-ies.org/for_authors/
- CASE 2026 — https://2026.ieeecase.org/call-for-papers/
- ICMLA — https://icmla-conference.org/icmla26/callforpapers.html · https://www.icmla-conference.org/icmla26/howtosubmit.html
- DSAA — https://dsaa.co/dsaa2026-calls-for-papers/
- ICSE 2027 workshops — https://conf.researchr.org/track/icse-2027/icse-2027-workshops · DTwiSE 2027 — https://conf.researchr.org/home/icse-2027/dtwise-2027 · DeepTest 2026 — https://conf.researchr.org/home/icse-2026/deeptest-2026
- PADS 2027 — https://sigsim.acm.org/conf/pads/2027/ · https://sigsim.acm.org/conf/pads/2026/blog/ifa/
- WSC — https://meetings.informs.org/wordpress/wsc2026/call-for-papers/ · 2027 dates — https://meetings.informs.org/wordpress/wsc2026/future-conferences/
- IEEE AI policy — https://open.ieee.org/author-guidelines-for-artificial-intelligence-ai-generated-text/
