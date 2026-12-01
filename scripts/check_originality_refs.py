#!/usr/bin/env python3
"""Check the paper against the abstracts of its own cited references.

Catches verbatim copying from a cited abstract (a real plagiarism mode that
web search often misses). Fetches OpenAlex abstracts by DOI, compares 7-gram
overlap and sentence similarity. Writes paper_workspace/originality_refs.json.
"""
from __future__ import annotations

import difflib
import json
import pathlib
import re
import time
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
BIB = ROOT / "paper" / "references.bib"
SECT = ROOT / "paper" / "sections"
UA = {"user-agent": "Verdandi-originality-check/1.0 (mailto:shreyasjoshi2511@gmail.com)"}


def clean(s: str) -> str:
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?(?:\{[^{}]*\})?", " ", s)
    return re.sub(r"\s+", " ", s.replace("{", " ").replace("}", " ")).strip()


def sentences(text: str) -> list[str]:
    out = []
    for s in re.split(r"(?<=[.!?])\s+", clean(text)):
        if 8 <= len(s.split()) <= 80:
            out.append(s.strip())
    return out


def ngrams(s: str, n: int = 7) -> set[tuple[str, ...]]:
    w = re.findall(r"[a-z0-9]+", s.lower())
    return {tuple(w[i:i + n]) for i in range(max(0, len(w) - n + 1))}


def main() -> int:
    bib = BIB.read_text()
    dois = re.findall(r"doi\s*=\s*\{([^}]+)\}", bib)
    paper = []
    for p in sorted(SECT.glob("*.tex")):
        paper += sentences(p.read_text())

    refs = []
    for doi in dois:
        try:
            u = "https://api.openalex.org/works/https://doi.org/" + doi
            d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20))
            inv = d.get("abstract_inverted_index")
            if not inv:
                continue
            pos = {}
            for word, idxs in inv.items():
                for i in idxs:
                    pos[i] = word
            abstract = " ".join(pos[i] for i in sorted(pos))
            refs.append({"doi": doi, "title": d.get("title"), "abstract": abstract})
        except Exception:  # noqa: BLE001
            continue
        time.sleep(0.12)

    print(f"references with abstracts: {len(refs)}/{len(dois)}")
    hits = []
    for r in refs:
        a_ng = ngrams(r["abstract"])
        a_sents = sentences(r["abstract"])
        for s in paper:
            inter = ngrams(s) & a_ng
            if len(inter) >= 3:
                hits.append({"doi": r["doi"], "title": r["title"], "sentence": s,
                             "shared_7grams": len(inter)})
            else:
                for a in a_sents:
                    ratio = difflib.SequenceMatcher(None, s.lower(), a.lower()).ratio()
                    if ratio > 0.72:
                        hits.append({"doi": r["doi"], "title": r["title"], "sentence": s,
                                     "abstract_sentence": a, "ratio": round(ratio, 3)})
    hits.sort(key=lambda h: (-h.get("shared_7grams", 0), -h.get("ratio", 0)))
    out = ROOT / "paper_workspace" / "originality_refs.json"
    out.write_text(json.dumps({"n_refs": len(refs), "hits": hits}, indent=1))
    print(f"flagged overlaps: {len(hits)}")
    for h in hits[:12]:
        print(f"  {h.get('shared_7grams', h.get('ratio'))} {h['doi']} :: {h['sentence'][:100]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
