import json, sys
from src.twin import run_episode
faults = [
    {"class": "spike", "origin": "A0", "t0": 150, "dur": 8, "mag_sigma": 4.0,
     "mag_rung": "caricature", "id": "P1", "rep": False, "sev": 4.0, "extra": {}},
    {"class": "bias", "origin": "B2", "t0": 205, "dur": 8, "mag_sigma": 4.0,
     "mag_rung": "caricature", "id": "P2", "rep": False, "sev": 4.0, "extra": {}},
]
out = []
for seed in (70001, 70002, 70003):
    rec = run_episode(seed=seed, fault=faults, enable_natural_breakdown=False)
    out.append({"seed": seed, "root_id": rec.get("root_id"),
                "root_ids": rec.get("strat", {}).get("root_ids"),
                "n_faults": len(rec.get("faults", []))})
print(json.dumps(out, indent=1))
