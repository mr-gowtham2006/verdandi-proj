"""SOTA external-validity benchmark: frozen Verdandi detector head on SWAT 2015.

READ-ONLY vs repo: imports src.detect from the frozen base worktree, modifies nothing.
Method-frozen: fit_quantile_thresholds(q_high=0.99) + detect_exceedance +
veto/attribute_top1 logic, per-episode CAL_WIN=120 calibration, lat_gate=3.
Threshold NUMBERS are domain-calibrated (twin obs units != physical units;
literal twin numbers cannot transfer -- demonstrated in-method, not claimed).
No threshold/method tuning on SWAT. Deterministic (no RNG).
"""
import json
import sys

import numpy as np
import pandas as pd

BASE = "/home/shreyas/projects/Verdandi-worktrees/m0b-t-build"
sys.path.insert(0, BASE)
from src import detect  # noqa: E402

# ---- mapping: 25 continuous SWAT sensors (stage order) + MV101 -> 26 roster slots
SENSORS = ["FIT101", "LIT101", "AIT201", "AIT202", "AIT203", "FIT201",
           "DPIT301", "FIT301", "LIT301", "AIT401", "AIT402", "FIT401", "LIT401",
           "AIT501", "AIT502", "AIT503", "AIT504", "FIT501", "FIT502", "FIT503",
           "FIT504", "PIT501", "PIT502", "PIT503", "FIT601", "MV101"]
MACHINES = ["A0", "A1", "A2", "A7", "A8", "A9", "B0", "B1", "B2", "B7P", "B7S",
            "B8", "B9", "C0", "C1", "C2", "C6", "C7", "PKG0", "PKG1", "PKG2",
            "ASM0", "ASM1", "INSP0", "ASM2", "RWK0"]
CHAN2STAGE = {}
for s in SENSORS:
    d = "".join(c for c in s if c.isdigit())[:3]
    CHAN2STAGE[s] = "P" + d[0]
CHAN2STAGE["MV101"] = "P1(act)"
CAL = 120
LAT_GATE = 3  # frozen twin operating point (ticks)

lab = pd.read_parquet("/tmp/sota-benchmark/swat_labels.parquet")
Xall = pd.read_parquet("/tmp/sota-benchmark/swat_numeric.parquet")
ts = pd.to_datetime(lab["ts"])
y = lab["y"].to_numpy()
X = Xall[SENSORS].to_numpy(float)

d = np.diff(y)
starts = np.flatnonzero(d == 1) + 1
ends = np.flatnonzero(d == -1) + 1
if y[0]:
    starts = np.r_[0, starts]
if y[-1]:
    ends = np.r_[ends, len(y)]
segs = [(int(s), int(e)) for s, e in zip(starts, ends)]

episodes, skipped = [], []
for i, (s, e) in enumerate(segs):
    # calibration: last CAL normal ticks strictly before s
    pre = np.flatnonzero(y[max(0, s - 20000):s] == 0) + max(0, s - 20000)
    if len(pre) < 30:
        skipped.append(i)
        continue
    cal_idx = pre[-CAL:] if len(pre) >= CAL else pre
    cal_obs = X[cal_idx][:, :]
    thr = detect.fit_quantile_thresholds(cal_obs, MACHINES)
    lo, hi = max(0, s - CAL), min(len(y), e + 300)
    alarms, scores = detect.detect_exceedance(X[lo:hi], thr, MACHINES)
    rel = lambda t: t - lo  # noqa: E731
    seg_al = alarms[rel(s):rel(e)]
    post3 = alarms[rel(e):rel(e) + LAT_GATE]
    lat = None
    hit3 = bool(seg_al.any() or post3.any())
    if seg_al.any():
        lat = int(np.flatnonzero(seg_al)[0])
    elif post3.any():
        lat = int(e - s + np.flatnonzero(post3)[0])
    # full ranking by peak margin over segment + 8 (attribute_top1 window logic)
    win = scores[rel(s):rel(e) + 8]
    peaks = {m: float(win[:, j].max()) for j, m in enumerate(MACHINES)}
    order = sorted(peaks, key=peaks.get, reverse=True)
    top_veto, _ = detect.attribute_top1(scores, rel(s), e - s, MACHINES)
    episodes.append({
        "seg": i, "start": str(ts[s]), "len": e - s, "cal_n": len(cal_idx),
        "hit_frozen_lat3": hit3, "latency_ticks": lat,
        "fired_anywhere_in_seg": bool(seg_al.any()),
        "alarm_ticks_in_seg": int(seg_al.sum()),
        "top1_machine": order[0], "top1_swat": SENSORS[MACHINES.index(order[0])],
        "top1_stage": CHAN2STAGE[SENSORS[MACHINES.index(order[0])]],
        "top1_veto": top_veto,
        "n_alarm_post300": int(alarms[rel(e):rel(e) + 300].sum()),
    })

# point-wise metrics over attack-period span (first cal start -> last seg end+300)
s0 = max(0, segs[0][0] - CAL)
s1 = min(len(y), segs[-1][1] + 300)
pred = np.zeros(s1 - s0, bool)
for ep, (s, e) in zip(episodes, [sg for j, sg in enumerate(segs) if j not in skipped]):
    pre = np.flatnonzero(y[max(0, s - 20000):s] == 0) + max(0, s - 20000)
    cal_idx = pre[-CAL:] if len(pre) >= CAL else pre
    thr = detect.fit_quantile_thresholds(X[cal_idx], MACHINES)
    lo, hi = max(0, s - CAL), min(len(y), e + 300)
    alarms, _ = detect.detect_exceedance(X[lo:hi], thr, MACHINES)
    a, b = max(lo, s0), min(hi, s1)
    pred[a - s0:b - s0] |= alarms[a - lo:b - lo].any(axis=1) if False else (alarms[a - lo:b - lo].max(axis=1) > 0)
truth = y[s0:s1] == 1
tp = int((pred & truth).sum())
fp = int((pred & ~truth).sum())
fn = int(((~pred) & truth).sum())
pw = {"tp": tp, "fp": fp, "fn": fn,
      "precision": tp / max(1, tp + fp), "recall": tp / max(1, tp + fn)}
pw["f1"] = 2 * pw["precision"] * pw["recall"] / max(1e-9, pw["precision"] + pw["recall"])

# clean-fire: 200 pure-normal windows from normal period (before first seg)
rng_free = np.flatnonzero(y[:segs[0][0]] == 0)
rng = np.random.RandomState(0)  # window sampling only, detector stays deterministic
starts_c = rng.choice(rng_free[rng_free > CAL + 600], size=200, replace=False)
fires = 0
for cs in starts_c:
    cs = int(cs)
    thr = detect.fit_quantile_thresholds(X[cs - CAL - 600:cs - 600], MACHINES)
    alarms, _ = detect.detect_exceedance(X[cs - 600:cs], thr, MACHINES)
    fires += bool(alarms.any())

hits = sum(1 for e in episodes if e["hit_frozen_lat3"])
lats = [e["latency_ticks"] for e in episodes if e["latency_ticks"] is not None]
giant = max(episodes, key=lambda e: e["len"])
rest = [e for e in episodes if e is not giant]
hits_rest = sum(1 for e in rest if e["hit_frozen_lat3"])
out = {
    "lineage": {"base": BASE, "code": "twin-2.5.0-topology-A",
                "dataset": "kaggle vishala28/swat-dataset-secure-water-treatment-system v3",
                "detector": "src.detect fit_quantile_thresholds(q_high=0.99)+detect_exceedance, veto_margin=2.0, lat_gate=3",
                "n_segments": len(segs), "n_eval": len(episodes), "n_skip": len(skipped)},
    "n_segments": len(segs), "n_eval": len(episodes),
    "hit_frozen_lat3": hits, "hit_rate_frozen": hits / max(1, len(episodes)),
    "hit_rate_excl_giant": hits_rest / max(1, len(rest)),
    "latency_ticks_median": float(np.median(lats)) if lats else None,
    "latency_ticks_p90": float(np.quantile(lats, 0.9)) if lats else None,
    "pointwise": pw,
    "clean_fire_200x600": fires, "clean_fire_rate": fires / 200,
    "episodes": episodes,
}
json.dump(out, open("/tmp/sota-benchmark/swat_results.json", "w"), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != "episodes"}, indent=1))
