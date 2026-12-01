"""VERIFY gate: re-measure the shipped tau on exclude-held served data.

Reads artifacts/calibration.json (served-margin refit) and recomputes
coverage/risk at the shipped tau from the same served-margin collection
used by scripts/fit_calibration.py. Numpy/pandas-only, CPU-light,
read-only. Prints VERIFY verdict; exit 0 always (verdict is evidence for
the implementer, not a gate on itself).
"""

import json
import sys

sys.path.insert(0, ".")
from scripts.fit_calibration import collect_served
from src.confidence import platt_predict


def main():
    with open("artifacts/calibration.json", encoding="utf-8") as f:
        art = json.load(f)
    margins, correct, held, info = collect_served()
    conf_h = platt_predict(margins[held == 1], art["a"], art["b"])
    corr_h = correct[held == 1]
    cov_m = conf_h >= art["tau"]
    cov = float(cov_m.mean()) if len(conf_h) else 0.0
    risk = float(1 - corr_h[cov_m].mean()) if cov_m.sum() else 1.0
    print(f"served refit: a={art['a']:.4f} b={art['b']:.4f} tau={art['tau']}")
    print(f"recomputed on exclude-held served episodes (n={len(corr_h)}): "
          f"coverage={cov:.3f} risk={risk:.3f} n_covered={int(cov_m.sum())}")
    print(f"recorded: coverage={art['verify']['coverage']:.3f} "
          f"risk={art['verify']['risk']:.3f} "
          f"verdict={art['verify']['verdict']}")
    assert abs(cov - art["verify"]["coverage"]) < 0.01, "coverage drift"
    assert abs(risk - art["verify"]["risk"]) < 0.02 or (
        cov_m.sum() == 0 and art["verify"]["n_covered"] == 0), "risk drift"
    verdict = ("SERVE" if risk <= art["risk_target"]
               else "RE-PICK-or-RE-SCOPE")
    print(f"VERIFY verdict on shipped tau: risk={risk:.3f} -> {verdict}")
    with open("artifacts/verify-calibration.json", "w", encoding="utf-8") as f:
        json.dump({"tau": art["tau"], "coverage": cov, "risk": risk,
                   "n": len(corr_h), "n_covered": int(cov_m.sum()),
                   "budget": art["risk_target"], "verdict": verdict,
                   "served_episodes": info["n_served"],
                   "skipped": info["n_skipped"]}, f, indent=2)
    print("saved artifacts/verify-calibration.json")


if __name__ == "__main__":
    main()
