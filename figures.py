"""Figures for the INST414 final report. Run analysis.py first (or just run this)."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from analysis import main, LABELS

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")

SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK2 = "#52514e"
MUTED = "#8a8880"
GRID = "#e5e4df"
SERIES = ["#2a78d6", "#eb6834", "#1baf7a"]   # chart colors

plt.rcParams.update({
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE,
    "savefig.facecolor": SURFACE,
    "font.family": "DejaVu Sans", "font.size": 10,
    "text.color": INK, "axes.labelcolor": INK2, "axes.edgecolor": GRID,
    "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.axisbelow": True,
})


def title(ax, t, sub=None):
    ax.set_title(t, loc="left", fontsize=13, fontweight="bold",
                 color=INK, pad=18 if sub else 10)
    if sub:
        ax.text(0, 1.02, sub, transform=ax.transAxes, fontsize=9.5,
                color=INK2, va="bottom")


# ----------------------------------------------------------------- fig 1
def fig_pca(feat):
    fig, ax = plt.subplots(figsize=(9, 6.2))
    for c in sorted(feat.cluster.unique()):
        s = feat[feat.cluster == c]
        ax.scatter(s.pc1, s.pc2, s=40 + 90 * np.log1p(s.volume) / np.log1p(feat.volume.max()),
                   color=SERIES[c], edgecolor=SURFACE, linewidth=2,
                   label=f"{LABELS[c]}  ({len(s)} services, {int(s.volume.sum()):,} requests)",
                   zorder=3)
    # direct labels with leader lines, hand-placed to avoid collisions
    #   name: (text x, text y, ha)
    PLACE = {
        "Verification of Voter Registration":        (-2.05, -1.15, "left"),
        "Register to Vote":                          (-2.05, -0.80, "left"),
        "Maryland and Local Elected Representatives": (-2.05, -1.50, "left"),
        "Updating Voter Registration Information":   (-0.60, -2.15, "left"),
        "Voter Notification Card, Voter Notification Replacement": (-2.05, -2.55, "left"),
        "Remove a Registered Voter":                 (3.05, 0.75, "left"),
        "Removal of Deceased Family Member from Voting Rolls": (2.25, -2.62, "left"),
        "Election Results":                          (-0.55, 2.55, "left"),
        "Board of Elections 2014 Gubernatorial Primary": (2.05, 4.05, "left"),
    }
    for name, (tx, ty, ha) in PLACE.items():
        if name not in feat.index:
            continue
        row = feat.loc[name]
        short = name if len(name) <= 46 else name[:43] + "..."
        ax.annotate(short, xy=(row.pc1, row.pc2), xytext=(tx, ty), ha=ha,
                    fontsize=8.2, color=INK2, zorder=5,
                    arrowprops=dict(arrowstyle="-", color=MUTED,
                                    linewidth=0.7, shrinkA=0, shrinkB=5))
    ax.set_ylim(-2.9, 5.0)
    ax.set_xlim(-2.15, 4.9)
    ax.set_xlabel("PC1 — phone-and-information vs. web-and-casework")
    ax.set_ylabel("PC2 — fall surge vs. primary-season timing")
    title(ax, "Registration services separate into three operational groups",
          "PCA of 25 services x 7 standardized features. PC1 + PC2 explain 59.6% of variance. Marker size reflects request volume (log-scaled).")
    leg = ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(0, -0.13),
                    ncol=1, fontsize=9, handletextpad=0.6)
    for t in leg.get_texts():
        t.set_color(INK2)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig1_pca_clusters.png"), dpi=200, bbox_inches="tight")
    plt.close(fig)


# ----------------------------------------------------------------- fig 2
def fig_monthly(monthly):
    share = monthly.div(monthly.sum(axis=0), axis=1) * 100
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    fig, ax = plt.subplots(figsize=(9, 5.4))
    for c in share.columns:
        ax.plot(range(1, 13), share[c].values, color=SERIES[c], linewidth=2,
                marker="o", markersize=5, markeredgecolor=SURFACE,
                markeredgewidth=1.5, label=LABELS[c], zorder=3)
    ax.set_xticks(range(1, 13))
    ax.set_xticklabels(months)
    ax.set_ylabel("share of that group's own requests (%)")
    ax.yaxis.set_major_formatter(lambda v, p: f"{v:.0f}%")
    # direct labels at each series' peak month
    for c in share.columns:
        i = int(np.argmax(share[c].values))
        ax.annotate(LABELS[c], (i + 1, share[c].values[i]),
                    textcoords="offset points", xytext=(0, 11),
                    ha="center", fontsize=8.6, color=SERIES[c], fontweight="bold")
    title(ax, "The three groups peak in different months",
          "Front-door questions surge in October. Election-cycle questions peak in March and June, with none in September or October.")
    ax.set_ylim(0, max(share.max()) * 1.28)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig2_monthly_by_cluster.png"), dpi=200, bbox_inches="tight")
    plt.close(fig)


# ----------------------------------------------------------------- fig 3
def fig_yearly(yearly):
    tot = yearly.sum(axis=1)
    elec = {2012, 2014, 2016, 2018, 2020, 2022, 2024, 2026}
    colors = [SERIES[0] if y in elec else "#c9c8c2" for y in tot.index]
    fig, ax = plt.subplots(figsize=(9, 4.8))
    ax.bar(tot.index, tot.values, color=colors, width=0.68, zorder=3)
    for y, v in tot.items():
        if y in elec:
            ax.text(y, v + 12, f"{v:,}", ha="center", fontsize=8.4,
                    color=INK2, fontweight="bold")
    ax.set_xticks(list(tot.index))
    ax.set_xticklabels([str(y) for y in tot.index], fontsize=8.6, rotation=45)
    ax.set_ylabel("registration requests")
    title(ax, "Registration demand runs on the election cycle",
          f"Blue = federal election year. 2026 is partial (through July 1). "
          f"Off-year volume never exceeds {int(max(v for y, v in tot.items() if y not in elec))} requests.")
    ax.text(0.995, 0.93, "grey = off year", transform=ax.transAxes,
            ha="right", fontsize=9, color=MUTED)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig3_yearly_cycle.png"), dpi=200, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    feat, prof, monthly, yearly, k_tbl = main()
    monthly.columns = [int(c) for c in monthly.columns]
    yearly.columns = [int(c) for c in yearly.columns]
    fig_pca(feat)
    fig_monthly(monthly)
    fig_yearly(yearly)
    print("\nwrote:", os.listdir(FIG))
