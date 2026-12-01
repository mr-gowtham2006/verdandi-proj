"""Honest full-span eval: rolling recalibration (refresh every 300 ticks from
trailing 120 normal ticks; frozen q99/fence/veto hyperparams, no tuning)."""
import sys
sys.path.insert(0, "/home/shreyas/projects/Verdandi-worktrees/m0b-t-build")
import numpy as np, pandas as pd, json
from src import detect

SENSORS = ["FIT101", "LIT101", "AIT201", "AIT202", "AIT203", "FIT201",
           "DPIT301", "FIT301", "LIT301", "AIT401", "AIT402", "FIT401", "LIT401",
           "AIT501", "AIT502", "AIT503", "AIT504", "FIT501", "FIT502", "FIT503",
           "FIT504", "PIT501", "PIT502", "PIT503", "FIT601", "MV101"]
MACHINES = ["A0", "A1", "A2", "A7", "A8", "A9", "B0", "B1", "B2", "B7P", "B7S",
            "B8", "B9", "C0", "C1", "C2", "C6", "C7", "PKG0", "PKG1", "PKG2",
            "ASM0", "ASM1", "INSP0", "ASM2", "RWK0"]
CAL, STEP = 120, 300
lab = pd.read_parquet("/tmp/sota-benchmark/swat_labels.parquet")
X = pd.read_parquet("/tmp/sota-benchmark/swat_numeric.parquet")[SENSORS].to_numpy(float)
y = lab["y"].to_numpy()
n = len(y)
d = np.diff(y); S = np.flatnonzero(d == 1) + 1; E = np.flatnonzero(d == -1) + 1
segs = [(int(s), int(e)) for s, e in zip(S, E)]
s0 = CAL
alarm = np.zeros(n, bool)
peak = np.full((n, len(MACHINES)), -np.inf)
thr = None
t = s0
nrefit = 0
while t < n:
    b = min(n, t + STEP)
    # refit on trailing CAL normal ticks before t (strictly before block)
    pre = np.flatnonzero(y[max(0, t - 20000):t] == 0) + max(0, t - 20000)
    if len(pre) >= 30:
        thr = detect.fit_quantile_thresholds(X[pre[-CAL:]], MACHINES)
        nrefit += 1
    if thr is not None:
        al, sc = detect.detect_exceedance(X[t:b], thr, MACHINES)
        alarm[t:b] = al.any(axis=1)
        peak[t:b] = sc
    t = b
print("refits:", nrefit)
T = y == 1
tp, fp, fn = int((alarm & T).sum()), int((alarm & ~T).sum()), int(((~alarm) & T).sum())
pr, rc = tp / max(1, tp + fp), tp / max(1, tp + fn)
f1 = 2 * pr * rc / max(1e-9, pr + rc)
print(f"FULL-SPAN point-wise: tp={tp} fp={fp} fn={fn} P={pr:.4f} R={rc:.4f} F1={f1:.4f}")
h3 = h60 = h300 = hany = 0; lats = []
for s, e in segs:
    r = np.flatnonzero(alarm[s:e + 300])
    if len(r) and r[0] <= (e - s) + 3 and (alarm[s:e].any() or alarm[e:e + 3].any()):
        pass
    fires = np.flatnonzero(alarm[s:e])
    lat = int(fires[0]) if len(fires) else None
    post = np.flatnonzero(alarm[e:e + 3])
    hit3 = (lat is not None and lat <= 3) or (len(fires) == 0 and len(post) > 0)
    if lat is not None:
        hany += 1; lats.append(lat)
        h3 += lat <= 3; h60 += lat <= 60; h300 += lat <= 300
print(f"segments hit_any={hany}/35 hit@3={h3} hit@60={h60} hit@300={h300} lat_med={np.median(lats)}")
# clean-fire on normal era tiling (pre-attack), 300-tick windows
free = np.flatnonzero(y[:segs[0][0]] == 0)
rng = np.random.RandomState(0)
fires = sum(bool(alarm[int(cs) - 300:int(cs)].any())
            for cs in rng.choice(free[free > CAL + 300], size=200, replace=False))
print(f"clean-fire: {fires}/200")
json.dump({"tp": tp, "fp": fp, "fn": fn, "P": pr, "R": rc, "F1": f1,
           "hit_any": hany, "h3": h3, "h60": h60, "h300": h300,
           "lat_med": float(np.median(lats)), "cleanfire": fires},
          open("/tmp/sota-benchmark/swat_fullspan.json", "w"), indent=1)
