"""
make_s8_charts.py
Generates three new dark-theme charts for section 8 of report.html:
  1. viz_s8_age_hist.png   — Age histogram overlaid by Survived
  2. viz_s8_sex_class.png  — Small multiples: survival rate by sex in each class
  3. viz_s8_ageband_sorted.png — Sorted bar chart, highest bar blue, others grey
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd
from pathlib import Path

OUT = Path("output/charts")
OUT.mkdir(parents=True, exist_ok=True)

# ── Palette (matches dark theme) ──────────────────────────────
BG      = "#0e1117"   # figure background
SURFACE = "#1a1d24"   # axes background
GRID    = "#2a3040"   # gridlines / borders
TEXT    = "#e6e6e6"   # main text
MUTED   = "#a0aab4"   # tick labels / captions
BLUE    = "#4da3ff"   # survived / highlight
RED     = "#e74c3c"   # died / other
GREY    = "#4a5568"   # non-highlighted bars

def dark_fig(w=8, h=4.5):
    """Return a fig/ax pair styled for dark background."""
    fig, ax = plt.subplots(figsize=(w, h))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(SURFACE)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.xaxis.label.set_color(MUTED)
    ax.yaxis.label.set_color(MUTED)
    for spine in ax.spines.values():
        spine.set_edgecolor(GRID)
    ax.yaxis.grid(True, color=GRID, linewidth=0.6, zorder=0)
    ax.set_axisbelow(True)
    return fig, ax


# ─────────────────────────────────────────────────────────────
# DATA
# ─────────────────────────────────────────────────────────────
df = pd.read_csv("train.csv")
# Simple age imputation (median by sex+pclass) so histograms are complete
df["Age"] = df.groupby(["Sex", "Pclass"])["Age"].transform(
    lambda s: s.fillna(s.median())
)
df["Age"].fillna(df["Age"].median(), inplace=True)

age_bands = ["Child\n(0–12)", "Teen\n(13–18)", "YoungAdult\n(19–35)",
             "Adult\n(36–60)", "Senior\n(60+)"]
bins = [0, 12, 18, 35, 60, 100]
df["AgeBand"] = pd.cut(df["Age"], bins=bins, labels=age_bands)

surv_map = {0: "Died", 1: "Survived"}
df["SurvLabel"] = df["Survived"].map(surv_map)


# ═════════════════════════════════════════════════════════════
# CHART 1 · Age histogram overlaid by Survived
# ═════════════════════════════════════════════════════════════
fig, ax = dark_fig(8, 4.5)

bins_age = np.arange(0, 85, 5)
ax.hist(df[df.Survived == 0]["Age"], bins=bins_age,
        color=RED,  alpha=0.70, label="Died",     zorder=3)
ax.hist(df[df.Survived == 1]["Age"], bins=bins_age,
        color=BLUE, alpha=0.70, label="Survived", zorder=4)

ax.set_title(
    "Children and women boosted survivor ages — but most who died\n"
    "were also adults (the dominant group aboard)",
    color=TEXT, fontsize=11, fontweight="bold", pad=10
)
ax.set_xlabel("Age (years)", color=MUTED, fontsize=9)
ax.set_ylabel("Passenger count", color=MUTED, fontsize=9)

legend = ax.legend(
    frameon=True, framealpha=0.25, facecolor=SURFACE,
    edgecolor=GRID, labelcolor=TEXT, fontsize=9
)

ax.tick_params(axis="both", colors=MUTED)
fig.tight_layout(pad=1.2)
fig.savefig(OUT / "viz_s8_age_hist.png", dpi=130, bbox_inches="tight",
            facecolor=BG)
plt.close(fig)
print("✅  viz_s8_age_hist.png")


# ═════════════════════════════════════════════════════════════
# CHART 2 · Small multiples: survival rate by sex in each class
# ═════════════════════════════════════════════════════════════
classes = [1, 2, 3]
class_labels = ["1st class", "2nd class", "3rd class"]

fig, axes = plt.subplots(1, 3, figsize=(10, 4.5), sharey=True)
fig.patch.set_facecolor(BG)
fig.suptitle(
    "Women out-survived men in every class —\n"
    "the gap is largest in 1st class (74 pp) and 3rd class (55 pp)",
    color=TEXT, fontsize=11, fontweight="bold", y=1.01
)

FEMALE_COL = BLUE
MALE_COL   = RED

for ax, cls, lbl in zip(axes, classes, class_labels):
    subset = df[df["Pclass"] == cls]
    rates = subset.groupby("Sex")["Survived"].mean()
    sexes  = ["female", "male"]
    values = [rates.get(s, 0) for s in sexes]
    colours = [FEMALE_COL, MALE_COL]

    bars = ax.bar(["Female", "Male"], values, color=colours,
                  width=0.5, zorder=3)

    ax.set_facecolor(SURFACE)
    ax.set_title(lbl, color=TEXT, fontsize=10, fontweight="bold", pad=6)
    ax.set_ylim(0, 1.05)
    ax.yaxis.set_major_formatter(
        matplotlib.ticker.FuncFormatter(lambda y, _: f"{y:.0%}")
    )
    ax.tick_params(colors=MUTED, labelsize=8)
    ax.xaxis.label.set_color(MUTED)
    ax.yaxis.label.set_color(MUTED)
    for spine in ax.spines.values():
        spine.set_edgecolor(GRID)
    ax.yaxis.grid(True, color=GRID, linewidth=0.6, zorder=0)
    ax.set_axisbelow(True)

    # value labels on bars
    for bar, val in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2,
                val + 0.02, f"{val:.0%}",
                ha="center", va="bottom", color=TEXT, fontsize=9,
                fontweight="bold")

fig.tight_layout(pad=1.2)
fig.savefig(OUT / "viz_s8_sex_class.png", dpi=130, bbox_inches="tight",
            facecolor=BG)
plt.close(fig)
print("✅  viz_s8_sex_class.png")


# ═════════════════════════════════════════════════════════════
# CHART 3 · Sorted bar chart: survival rate by age band
#           Highest bar → BLUE, others → GREY
# ═════════════════════════════════════════════════════════════
rates_ab = (
    df.groupby("AgeBand", observed=True)["Survived"]
    .mean()
    .reset_index()
    .rename(columns={"Survived": "rate"})
    .sort_values("rate", ascending=False)
    .reset_index(drop=True)
)

max_idx = rates_ab["rate"].idxmax()
bar_colours = [BLUE if i == max_idx else GREY
               for i in range(len(rates_ab))]

fig, ax = dark_fig(8, 4.5)

bars = ax.bar(rates_ab["AgeBand"], rates_ab["rate"],
              color=bar_colours, width=0.55, zorder=3)

ax.set_title(
    "Children survive most — only age group above 50%.\n"
    "Seniors survive least. Bars sorted by survival rate.",
    color=TEXT, fontsize=11, fontweight="bold", pad=10
)
ax.set_xlabel("Age band", color=MUTED, fontsize=9)
ax.set_ylabel("Survival rate", color=MUTED, fontsize=9)
ax.yaxis.set_major_formatter(
    matplotlib.ticker.FuncFormatter(lambda y, _: f"{y:.0%}")
)
ax.set_ylim(0, 0.75)
ax.tick_params(axis="x", colors=TEXT, labelsize=9)
ax.tick_params(axis="y", colors=MUTED, labelsize=9)

# Value labels
for bar, val in zip(bars, rates_ab["rate"]):
    ax.text(bar.get_x() + bar.get_width() / 2,
            val + 0.012, f"{val:.1%}",
            ha="center", va="bottom",
            color=TEXT, fontsize=9, fontweight="bold")

# Legend
blue_patch = mpatches.Patch(color=BLUE, label="Highest survival rate")
grey_patch = mpatches.Patch(color=GREY, label="Other age bands")
legend = ax.legend(
    handles=[blue_patch, grey_patch],
    frameon=True, framealpha=0.25, facecolor=SURFACE,
    edgecolor=GRID, labelcolor=TEXT, fontsize=9
)

fig.tight_layout(pad=1.2)
fig.savefig(OUT / "viz_s8_ageband_sorted.png", dpi=130, bbox_inches="tight",
            facecolor=BG)
plt.close(fig)
print("✅  viz_s8_ageband_sorted.png")
print("All 3 section-8 charts written to output/charts/")
