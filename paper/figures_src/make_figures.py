#!/usr/bin/env python3
"""Generate the paper's data figures from committed artifacts.

Outputs vector PDFs into paper/figures/. All numbers are read, never typed.
Run from the repository root:
    PYTHONPATH=. python3 paper/figures_src/make_figures.py
"""
from __future__ import annotations

import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
FIG = ROOT / "paper" / "figures"
EXP = ROOT / "paper_workspace" / "experiments"

BLUE, ORANGE, GREEN = "#0072B2", "#E69F00", "#009E73"
VERM, GREY, DARK = "#D55E00", "#999999", "#222222"

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Liberation Serif", "DejaVu Serif"],
    "font.size": 8,
    "axes.labelsize": 8,
    "axes.titlesize": 8,
    "xtick.labelsize": 7,
    "ytick.labelsize": 7,
    "legend.fontsize": 7,
    "axes.linewidth": 0.6,
    "xtick.major.width": 0.6,
    "ytick.major.width": 0.6,
    "xtick.direction": "out",
    "ytick.direction": "out",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "savefig.bbox": None,
    "figure.dpi": 200,
})


def fig2():
    d = json.loads((ROOT / "artifacts" / "station-ablation.json").read_text())
    per = d["per_family_baseline"]
    order = sorted(per, key=per.get)
    vals = [per[k] for k in order]
    fig, ax = plt.subplots(figsize=(3.45, 2.0))
    colors = [VERM if k in ("loss", "quality") else BLUE for k in order]
    bars = ax.bar(range(len(order)), vals, color=colors, width=0.72)
    ax.axhline(1 / 26, color=DARK, lw=0.7, ls=(0, (2, 2)))
    ax.text(-0.52, 1 / 26 + 0.012, "chance = 1/26", ha="left",
            va="bottom", fontsize=6.2, color=DARK,
            bbox=dict(fc="white", ec="none", pad=0.6))
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.015, f"{v:.2f}",
                ha="center", va="bottom", fontsize=6.2)
    ax.set_xticks(range(len(order)))
    ax.set_xticklabels(order, rotation=28, ha="right")
    ax.set_ylabel("Top-1 accuracy")
    ax.set_ylim(0, 1.0)
    ax.set_xlim(-0.6, len(order) - 0.4)
    fig.tight_layout(pad=0.3)
    fig.savefig(FIG / "fig2_per_family.pdf")
    plt.close(fig)


def fig3():
    d = json.loads((EXP / "separability.json").read_text())["per_family"]
    order = sorted(d, key=lambda k: d[k]["auc_sensor"])
    s = [d[k]["auc_sensor"] for k in order]
    a = [d[k]["auc_sensor_plus_accounting"] for k in order]
    x = np.arange(len(order))
    fig, ax = plt.subplots(figsize=(3.45, 2.0))
    ax.bar(x - 0.19, s, 0.36, color=GREY, label="Sensors only")
    ax.bar(x + 0.19, a, 0.36, color=BLUE, label="+ station accounting")
    ax.axhline(0.5, color=DARK, lw=0.7, ls=(0, (2, 2)))
    ax.text(2.55, 0.512, "chance", ha="center", va="bottom",
            fontsize=6.2, color=DARK,
            bbox=dict(fc="white", ec="none", pad=0.6))
    for i, (v, w) in enumerate(zip(s, a)):
        if w - v > 0.05:
            ax.annotate("", xy=(i + 0.19, w - 0.02), xytext=(i - 0.19, v + 0.02),
                        arrowprops=dict(arrowstyle="->", lw=0.6, color=VERM))
        ax.text(i - 0.19, v + 0.012, f"{v:.2f}", ha="center", va="bottom",
                fontsize=5.6, rotation=90)
        ax.text(i + 0.19, w + 0.012, f"{w:.2f}", ha="center", va="bottom",
                fontsize=5.6, rotation=90)
    ax.set_xticks(x)
    ax.set_xticklabels(order, rotation=28, ha="right")
    ax.set_ylabel("Root-vs-other separability (AUC)")
    ax.set_ylim(0.4, 1.06)
    ax.set_xlim(-0.6, len(order) - 0.4)
    fig.tight_layout(pad=0.3)
    fig.savefig(FIG / "fig3_separability.pdf")
    plt.close(fig)


def fig4():
    lr = json.loads((ROOT / "artifacts" / "leakage-robustness.json").read_text())
    hv = json.loads((EXP / "headline_verification.json").read_text())
    base = hv["baseline_s0"]["pooled"]
    labels = ["Sensor\nonly", "25%\nattributed", "50%\nattributed",
              "Exact\n(perfect)", "Line-level", "Binary\npresence"]
    vals = [base, lr["attrib25"]["pooled"], lr["attrib50"]["pooled"],
            lr["exact"]["pooled"], lr["line"]["pooled"], lr["binary"]["pooled"]]
    keep = [False, True, True, True, False, True]
    colors = [BLUE if k else GREY for k in keep]
    fig, ax = plt.subplots(figsize=(3.45, 2.0))
    bars = ax.bar(range(len(labels)), vals, color=colors, width=0.68)
    ax.axhline(base, color=DARK, lw=0.7, ls=(0, (2, 2)))

    ax.axhline(hv["station_perfamily_s0"]["pooled"], color=VERM, lw=0.7,
               ls=(0, (1, 2)))

    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.012, f"{v:.3f}",
                ha="center", va="bottom", fontsize=6.2)
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, fontsize=6.4)
    ax.set_ylabel("Pooled top-1 accuracy")
    ax.set_ylim(0.4, 0.78)
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    handles = [Patch(fc=BLUE, label="station identity kept"),
               Patch(fc=GREY, label="identity lost"),
               Line2D([0], [0], color=DARK, ls=(0, (2, 2)), lw=0.7,
                      label=f"sensor-only ({base:.3f})"),
               Line2D([0], [0], color=VERM, ls=(0, (1, 2)), lw=0.7,
                      label=f"perfect + per-family ({hv['station_perfamily_s0']['pooled']:.3f})")]
    ax.legend(handles=handles, loc="upper left", frameon=False, ncol=2,
              fontsize=6.0, handlelength=1.3, columnspacing=1.0,
              borderaxespad=0.2)
    ax.set_xlim(-0.6, len(labels) - 0.4)
    fig.tight_layout(pad=0.3)
    fig.savefig(FIG / "fig4_ladder.pdf")
    plt.close(fig)


if __name__ == "__main__":
    FIG.mkdir(parents=True, exist_ok=True)
    fig2(); fig3(); fig4()
    print("wrote", *sorted(p.name for p in FIG.glob("*.pdf")))
