# Originality check — status

Date: 2026-12-01. Paper: 8 pages, 6,538 body words.

## What was actually run

| Check | Corpus | Result | Valid? |
|---|---|---|---|
| Internal self-similarity | 245 paper sentences vs 5,283 sentences from `paper_workspace/`, `docs/`, old drafts | 4 intra-paper near-duplicates; 8 matches to own drafts | yes |
| Cited-reference abstracts | 23 of 28 DOIs (OpenAlex abstracts) | 0 shared 7-grams, 0 sentence similarity > 0.72 | yes |
| Web-wide exact phrase | 20 phrases, DuckDuckGo/Bing/public SearXNG | 0 results for every phrase | **no** — captcha/JS/quote-ignoring, not evidence |

The web result is a failed query, not a clean bill. DuckDuckGo served a captcha;
Bing ignored the quotes; public SearXNG instances were blocked or rate-limited.

## What was not run

Turnitin, iThenticate, IEEE CrossCheck, Scribbr, Copyscape: no institutional or
paid credentials in this environment.

## Ready-to-upload files

- `paper_body.txt` — full body, 6,538 words.
- `chunk1.txt` … `chunk3.txt` — ~2,300 words each, for free 2,500-word limits.

Suggested paid/authoritative checks:

| Tool | Covers | Cost |
|---|---|---|
| IEEE CrossCheck / iThenticate | publisher corpus, the IEEE standard | organizer-run; individual ~$125/manuscript (≤25k words) |
| Scribbr | Turnitin-derived | $19.95 (≤7,500 words) |
| Copyscape Premium | live web only | ~$0.66 for this paper |
| Quetext | web + academic, 1,000 words free | free scan |
| Noplag | web + OpenAlex/CORE, 2,500 words free | free scan; API $9.99/mo |

## Interpretation

- The paper is public at `github.com/BlackPool25/Verdandi`. Any web checker will
  match the authors' own PDF. That is a self-match, not plagiarism, but it will
  inflate the similarity score; exclude the repository when reading the report.
- Internal duplication to fix if a clean report matters: the conclusion opening
  repeats the introduction at 0.94 similarity; the abstract repeats two intro
  sentences (normal abstract/body overlap).
- Target for IEEE: overall < 20%, no single non-self source > 5%.

## Scripts

- `scripts/check_originality_internal.py`
- `scripts/check_originality_refs.py`
- `scripts/check_originality_web.py` (blocked in this environment; keep for a
  network that allows HTML search)
