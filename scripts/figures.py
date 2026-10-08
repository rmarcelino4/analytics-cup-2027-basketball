#!/usr/bin/env python3
"""README figure 2 (the animation is figure 1).

Basketball: (A) who moves whom: dyad hierarchy with game-clustered CIs;
            (B) within-game consistency: first vs second half.
Usage: python scripts/figures.py
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _paths import ANALYSIS, FIGURES
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK, MUTED, GRID, ACCENT, NULL = "#1f2328", "#6b7280", "#e5e7eb", "#1d4ed8", "#9ca3af"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": INK, "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False})
OUT = FIGURES
AN = ANALYSIS


def boot_mean(x, n=2000, seed=0):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    if len(x) < 3:
        return np.nan, np.nan, np.nan
    rng = np.random.default_rng(seed)
    b = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(n)]
    return x.mean(), np.percentile(b, 2.5), np.percentile(b, 97.5)


def panel_label(ax, s):
    ax.text(-0.08, 1.06, s, transform=ax.transAxes, fontsize=12, fontweight="bold", color=INK, va="bottom")



def basketball():
    summ = pd.read_csv(AN / "dyad_summary.csv")
    sh = pd.read_csv(AN / "splithalf_lead_share.csv")
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw=dict(width_ratios=[1.5, 0.9]))
    ax = axes[0]
    d = summ[(summ.run == "r0")].copy()
    d["kind"] = d.kind.fillna("")
    lab = {("attacker vs assigned defender", ""): "attacker  vs  the defender guarding them",
           ("ball handler vs own defender", "dribble"): "dribbler  vs  own defender",
           ("driver vs own defender (drive)", ""): "driver  vs  own defender (drive)",
           ("ball handler vs closing defender (closeout)", ""): "ball handler  vs  closing-out defender",
           ("screener vs screener's defender (pick)", ""): "screener  vs  screener's defender (pick)",
           ("ball handler vs teammate", "dribble"): "dribbler  vs  teammates",
           ("ball handler vs other defender", "dribble"): "dribbler  vs  other defenders",
           ("ball handler vs teammate", "catch"): "player receiving a pass  vs  teammates",
           ("ball handler vs other defender", "catch"): "player receiving a pass  vs  other defenders"}
    d["label"] = [lab.get((a, b)) for a, b in zip(d.label, d.kind)]
    d = d.dropna(subset=["label"]).sort_values("a_leads", ascending=True)
    y = np.arange(len(d))
    ax.axvline(0.5, color=MUTED, lw=1, ls="--", zorder=1)
    ax.hlines(y, d.ci_low, d.ci_high, color=ACCENT, lw=2, zorder=2)
    ax.plot(d.a_leads, y, "o", ms=7, color=ACCENT, mec="white", mew=1, zorder=3)
    for yi, (v, n) in enumerate(zip(d.a_leads, d.n_dyads)):
        ax.text(1.015, yi, f"n = {int(n):,}", va="center", ha="left", fontsize=7.5, color=MUTED, clip_on=False)
    ax.set_yticks(y); ax.set_yticklabels(d.label, fontsize=8.5)
    ax.set_xlabel("share of synchronous time in which the first-named player moves first  (0.5 = chance)")
    ax.set_xlim(0.25, 1.0); ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True)
    ax.set_title("Who moves whom (10 ACB games, 95% CI clustered by game)", loc="left", fontsize=10, color=INK)
    panel_label(ax, "A")

    ax = axes[1]
    g = sh[sh.rel == "opponents"].pivot_table(index=["game", "player_id"], columns="half", values="lead_share").dropna()
    r = np.corrcoef(g[0], g[1])[0, 1]
    lo, hi = 0.3, 0.7
    ax.plot([lo, hi], [lo, hi], color=GRID, lw=1, zorder=1)
    ax.axhline(0.5, color=MUTED, lw=0.8, ls="--"); ax.axvline(0.5, color=MUTED, lw=0.8, ls="--")
    ax.scatter(g[0], g[1], s=18, color=ACCENT, alpha=0.6, edgecolor="white", lw=0.5, zorder=3)
    ax.set_xlabel("lead share vs opponents, 1st half"); ax.set_ylabel("2nd half")
    ax.set_xlim(lo, hi); ax.set_ylim(lo, hi); ax.set_aspect("equal")
    ax.text(0.03, 0.95, f"r = {r:.2f}\n{len(g)} player-games", transform=ax.transAxes, va="top", color=INK)
    ax.set_title("Same player, same game, other half", loc="left", fontsize=10, color=INK)
    panel_label(ax, "B")
    fig.tight_layout(w_pad=2.5)
    for ext in ("png", "pdf"):
        fig.savefig(OUT / f"fig2.{ext}", dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("fig2_basketball written; split-half r =", round(r, 3))


if __name__ == "__main__":
    basketball()
