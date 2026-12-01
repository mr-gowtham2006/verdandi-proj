#!/usr/bin/env python3
"""Internal originality check: final paper vs repo drafts/docs and itself.

Not a web plagiarism check. It catches recycled prose from earlier drafts and
duplicated sentences inside the paper. External phrase matching is separate.
"""
from __future__ import annotations

import difflib
import glob
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
PAPER = ROOT / "paper" / "sections"

STOP = set("the a an of and or to in on for with by is are was were be been that this these those we our it its as at from not but can may".split())


def sentences(text: str) -> list[str]:
    text = re.sub(r"(?m)%.*$", "", text)
    text = re.sub(r"\\begin\{(figure|table)\}.*?\\end\{\1\}", " ", text, flags=re.S)
    text = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?(?:\{[^{}]*\})?", " ", text)
    text = re.sub(r"[{}$\\]", " ", text)
    text = re.sub(r"\s+", " ", text)
    out = []
    for s in re.split(r"(?<=[.!?])\s+", text):
        s = s.strip()
        if 8 <= len(s.split()) <= 80:
            out.append(s)
    return out


def toks(s: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in STOP and len(w) > 2}


def main() -> int:
    paper = []
    for p in sorted(PAPER.glob("*.tex")):
        paper += [(p.name, s) for s in sentences(p.read_text())]

    corpus = []
    for pat in ("paper_workspace/**/*.md", "docs/**/*.md", "*.md",
                "research-paper/**/*.md", "research-paper/**/*.tex"):
        for f in glob.glob(str(ROOT / pat), recursive=True):
            try:
                corpus += [(str(pathlib.Path(f).relative_to(ROOT)), s)
                           for s in sentences(pathlib.Path(f).read_text(errors="ignore"))]
            except OSError:
                pass
    print(f"paper sentences: {len(paper)}  corpus sentences: {len(corpus)}")

    # intra-paper duplicates
    print("\n== intra-paper near-duplicates ==")
    seen = 0
    for i, (fa, a) in enumerate(paper):
        ta = toks(a)
        for fb, b in paper[i + 1:]:
            tb = toks(b)
            if len(ta & tb) / max(1, len(ta | tb)) < 0.6:
                continue
            r = difflib.SequenceMatcher(None, a.lower(), b.lower()).ratio()
            if r > 0.72:
                print(f"{r:.2f} {fa} <> {fb}\n  {a[:110]}\n  {b[:110]}")
                seen += 1
    print("duplicates:", seen)

    # paper vs corpus
    print("\n== paper vs repo drafts/docs (top 15) ==")
    hits = []
    for fa, a in paper:
        ta = toks(a)
        for fc, c in corpus:
            tc = toks(c)
            if len(ta & tc) / max(1, len(ta | tc)) < 0.55:
                continue
            r = difflib.SequenceMatcher(None, a.lower(), c.lower()).ratio()
            if r > 0.70:
                hits.append((r, fa, fc, a, c))
    hits.sort(reverse=True)
    for r, fa, fc, a, c in hits[:15]:
        print(f"{r:.2f} {fa} <- {fc}\n  {a[:120]}")
    print("matches:", len(hits))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
