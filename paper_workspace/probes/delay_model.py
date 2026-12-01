import json, pathlib, sys
sys.path.insert(0, "paper_workspace/probes")
from raw_window_probe import load_family, evaluate, bootstrap_auc
out = {}
for bins in (60, 180):
    X, y, g = load_family("delay", bins)
    auc, top1, oof = evaluate(X, y, g)
    out[str(bins)] = {"n_features": int(X.shape[1]), "auc": round(auc, 4),
                      "auc_ci": bootstrap_auc(y, oof, g), "top1": round(top1, 4)}
    print(bins, out[str(bins)], flush=True)
pathlib.Path("paper_workspace/probes/delay_model.json").write_text(json.dumps(out, indent=1))
print("wrote delay_model.json")
