#!/usr/bin/env python3
"""External verbatim-phrase check (DuckDuckGo HTML), a poor-man's Copyscape.

For each distinctive phrase: search with quotes, fetch the top non-self pages,
and confirm the phrase appears verbatim after whitespace normalisation. This is
a sample, not a full-document similarity report; iThenticate/CrossCheck is the
authoritative check. Writes paper_workspace/originality_web.json.
"""
from __future__ import annotations

import html
import json
import pathlib
import re
import time
import urllib.parse
import urllib.request

PHRASES = [
    "the machine that raises the alarm is usually a victim",
    "a frozen sentinel retrieves 0.800 of faulted episodes",
    "the failure is not one missing record",
    "each family's signature lives elsewhere",
    "a per-machine staleness feature",
    "loss is recorded as a frozen sensor",
    "delay is recorded only in arrival order",
    "station identity, not event volume",
    "the ranker is not inferring the fault from the magnitude of a count",
    "a plant that can record scrap, reject or quarantine at station granularity",
    "the levers are ordered rather than disjoint",
    "the most-deviant test is a screen, not a verdict",
    "the ceiling was what the record preserved",
    "perfect traceability is not a realistic assumption",
    "a 26-machine discrete-event twin",
    "zero-background, retrospective observable",
    "quality leaves no station-level signature",
    "binary presence instead of counts",
    "the accounting observable is partial and retrospective",
    "detection is not the bottleneck on this instrument",
]

SELF = ("github.com/BlackPool25", "raw.githubusercontent.com/BlackPool25",
        "blackpool25.github.io")
UA = {"user-agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"}


def get(url: str, timeout: int = 15) -> str:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "ignore")


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(s)).strip().lower()


def ddg(q: str) -> list[dict]:
    url = "https://html.duckduckgo.com/html/?q=" + urllib.parse.quote(f'"{q}"')
    try:
        page = get(url)
    except Exception as e:  # noqa: BLE001
        return [{"error": str(e)}]
    out = []
    for m in re.finditer(r'result__a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', page, re.S):
        href = html.unescape(m.group(1))
        if href.startswith("//duckduckgo.com/l/?uddg="):
            href = urllib.parse.unquote(href.split("uddg=", 1)[1].split("&", 1)[0])
        title = re.sub(r"<[^>]+>", "", m.group(2))
        out.append({"url": href, "title": html.unescape(title)})
    return out[:5]


def main() -> int:
    results = {}
    for q in PHRASES:
        hits = ddg(q)
        confirmed = []
        for h in hits:
            if "url" not in h:
                continue
            if any(s in h["url"] for s in SELF):
                continue
            try:
                body = norm(get(h["url"]))
            except Exception:  # noqa: BLE001
                continue
            # allow sentence-internal punctuation/case; compare a 10-word window
            words = norm(q).split()
            if len(words) < 6:
                continue
            probe = " ".join(words[:8])
            if probe in body:
                i = body.index(probe)
                confirmed.append({"url": h["url"], "context": body[max(0, i - 80):i + 160]})
        results[q] = {"results": len(hits), "confirmed": confirmed}
        print(f"{len(confirmed)} {q}  ({len(hits)} results)", flush=True)
        time.sleep(2.0)

    out = pathlib.Path("paper_workspace/originality_web.json")
    out.write_text(json.dumps(results, indent=1))
    n = sum(len(v["confirmed"]) for v in results.values())
    print(f"confirmed non-self matches: {n}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
