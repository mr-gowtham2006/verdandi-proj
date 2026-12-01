#!/usr/bin/env python3
"""Summarise the second-configuration battery from committed JSONs."""
from __future__ import annotations

import json
import pathlib

SRC = pathlib.Path("paper_workspace/probes/seed2")
DST = pathlib.Path("paper_workspace/probes/seed2_summary.json")

st = json.loads((SRC / "station-ablation.json").read_text())
lk = json.loads((SRC / "leakage-robustness.json").read_text())
rw = json.loads((SRC / "raw_window.json").read_text())
out = {"note": "second plant configuration (rebalanced-funnel-seeded), seed 1"}
out["baseline"] = st["baseline"]
out["station"] = st["with_station"]
out["station_delta"] = st["delta"]
out["station_ci"] = st["ci"]
out["attrib50"] = lk["attrib50"]["pooled"]
out["loss"] = {"sensor": st["per_family_baseline"]["loss"],
               "exact": st["per_family_with_station"]["loss"],
               "attrib50": lk["attrib50"]["per"]["loss"]}
out["quality"] = {"sensor": st["per_family_baseline"]["quality"],
                  "exact": st["per_family_with_station"]["quality"],
                  "attrib50": lk["attrib50"]["per"]["quality"]}
out["raw_window"] = {k: {"auc": v["auc"], "auc_ci": v["auc_ci"], "top1": v["top1"]}
                     for k, v in rw["families"].items()}
DST.write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
