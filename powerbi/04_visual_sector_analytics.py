"""
NSE Market Analytics — Page 3: Sector Analytics
=================================================
Power BI: Insert → Python Visual → drag these columns into Values:
  Visual 1 (Trends + Scatter): From df_sectors: sector, date, avg_return, return_std, total_volume, stock_count
  Visual 2 (Heatmap): From df_correlation: sector_1, sector_2, correlation
Then paste this script.

This script renders TWO chart modes. Set CHART_MODE below:
  "trends"  → Sector index trends + Risk vs Return scatter
  "heatmap" → Sector correlation heatmap

Style: Clean white background, olive green + gray, corporate minimalist.
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

# ───────── CHANGE THIS TO SWITCH BETWEEN VISUALS ─────────
# Use "trends" for sector trends + scatter plot
# Use "heatmap" for correlation heatmap
CHART_MODE = "trends"
# ──────────────────────────────────────────────────────────

# ─────────────────────────────────────────────
# STYLE CONSTANTS
# ─────────────────────────────────────────────
BG_WHITE = "#FFFFFF"
BG_LIGHT = "#F5F5F5"
GREEN = "#4CAF50"
DARK_GREEN = "#2E7D32"
RED = "#E53935"
GRAY = "#9E9E9E"
DARK_GRAY = "#424242"
LIGHT_GRAY = "#E0E0E0"
BORDER_GRAY = "#BDBDBD"
FONT_FAMILY = "Segoe UI"

# Distinct but muted palette for sectors
SECTOR_COLORS = [
    "#2E7D32", "#00897B", "#5C6BC0", "#8D6E63", "#78909C",
    "#F57C00", "#C62828", "#AD1457", "#6A1B9A", "#1565C0",
    "#00838F", "#558B2F", "#D84315", "#4527A0", "#37474F"
]

plt.rcParams.update({
    "font.family": FONT_FAMILY,
    "font.size": 10,
    "axes.facecolor": BG_WHITE,
    "figure.facecolor": BG_WHITE,
    "axes.edgecolor": LIGHT_GRAY,
    "axes.grid": True,
    "grid.color": "#F0F0F0",
    "grid.linewidth": 0.5,
})

df = dataset.copy()

# ═══════════════════════════════════════════════
# MODE 1: SECTOR TRENDS + RISK-RETURN SCATTER
# ═══════════════════════════════════════════════
if CHART_MODE == "trends":
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values(["sector", "date"])

    fig = plt.figure(figsize=(18, 11), facecolor=BG_WHITE)
    gs = gridspec.GridSpec(2, 2, height_ratios=[1.2, 1], hspace=0.35, wspace=0.3,
                           left=0.06, right=0.94, top=0.92, bottom=0.06)

    # Title
    fig.text(0.06, 0.96, "NSE Market Analytics", fontsize=22, fontweight="bold",
             color=DARK_GRAY, fontfamily=FONT_FAMILY)
    fig.text(0.06, 0.935, "Sector Analytics", fontsize=14, color=GRAY, fontfamily=FONT_FAMILY)

    # ─────── SECTOR INDEX TRENDS (Top, spans both columns) ───────
    ax_trend = fig.add_subplot(gs[0, :])

    sectors = df["sector"].unique()
    color_map = {s: SECTOR_COLORS[i % len(SECTOR_COLORS)] for i, s in enumerate(sorted(sectors))}

    for sector in sorted(sectors):
        sdf = df[df["sector"] == sector].sort_values("date")
        # Cumulative return → index starting at 100
        cum_return = (1 + sdf["avg_return"] / 100).cumprod() * 100
        ax_trend.plot(sdf["date"], cum_return, color=color_map[sector], linewidth=1.8,
                      label=sector, marker="o", markersize=3)

        # End label
        last_val = cum_return.iloc[-1]
        ax_trend.text(sdf["date"].iloc[-1], last_val,
                      f"  {sector[:12]} {last_val-100:+.1f}%",
                      fontsize=6.5, color=color_map[sector], va="center", fontweight="bold")

    ax_trend.axhline(y=100, color=BORDER_GRAY, linewidth=1, linestyle="--", alpha=0.5)
    ax_trend.set_ylabel("Index (Base = 100)", fontsize=9, color=GRAY)
    ax_trend.set_title("Sector Index Performance (Cumulative)", fontsize=12, fontweight="bold",
                        color=DARK_GRAY, loc="left", pad=10)
    ax_trend.tick_params(axis="x", labelsize=8)
    ax_trend.spines["top"].set_visible(False)
    ax_trend.spines["right"].set_visible(False)

    # ─────── RISK vs RETURN SCATTER (Bottom Left) ───────
    ax_scatter = fig.add_subplot(gs[1, 0])

    sector_stats = df.groupby("sector").agg(
        avg_ret=("avg_return", "mean"),
        volatility=("return_std", "mean"),
        tot_vol=("total_volume", "sum"),
    ).reset_index()

    for _, row in sector_stats.iterrows():
        size = max(50, row["tot_vol"] / sector_stats["tot_vol"].max() * 500)
        ax_scatter.scatter(row["avg_ret"], row["volatility"],
                           s=size, color=color_map.get(row["sector"], GRAY),
                           alpha=0.75, edgecolors="white", linewidths=1, zorder=3)
        ax_scatter.text(row["avg_ret"] + 0.02, row["volatility"] + 0.02,
                        row["sector"][:15], fontsize=7, color=DARK_GRAY)

    ax_scatter.axvline(x=0, color=BORDER_GRAY, linewidth=0.8, linestyle="-")
    ax_scatter.set_xlabel("Avg Daily Return %", fontsize=9, color=GRAY)
    ax_scatter.set_ylabel("Volatility (Std Dev)", fontsize=9, color=GRAY)
    ax_scatter.set_title("Risk vs Return", fontsize=12, fontweight="bold",
                          color=DARK_GRAY, loc="left", pad=10)
    ax_scatter.spines["top"].set_visible(False)
    ax_scatter.spines["right"].set_visible(False)

    # ─────── SECTOR VOLUME SHARE (Bottom Right) ───────
    ax_bar = fig.add_subplot(gs[1, 1])

    vol_by_sector = sector_stats.sort_values("tot_vol", ascending=True)
    vol_pct = vol_by_sector["tot_vol"] / vol_by_sector["tot_vol"].sum() * 100
    bar_colors = [color_map.get(s, GRAY) for s in vol_by_sector["sector"]]

    ax_bar.barh(range(len(vol_by_sector)), vol_pct, color=bar_colors, height=0.6, edgecolor="none")
    ax_bar.set_yticks(range(len(vol_by_sector)))
    ax_bar.set_yticklabels(vol_by_sector["sector"], fontsize=7.5, color=DARK_GRAY)
    ax_bar.set_xlabel("% of Total Volume", fontsize=9, color=GRAY)
    ax_bar.set_title("Sector Volume Share", fontsize=12, fontweight="bold",
                      color=DARK_GRAY, loc="left", pad=10)
    ax_bar.spines["top"].set_visible(False)
    ax_bar.spines["right"].set_visible(False)

    # Value labels
    for i, v in enumerate(vol_pct):
        ax_bar.text(v + 0.3, i, f"{v:.1f}%", va="center", fontsize=7.5,
                    color=DARK_GRAY, fontweight="bold")

    plt.show()

# ═══════════════════════════════════════════════
# MODE 2: SECTOR CORRELATION HEATMAP
# ═══════════════════════════════════════════════
elif CHART_MODE == "heatmap":
    fig, ax = plt.subplots(figsize=(14, 10), facecolor=BG_WHITE)

    # Pivot correlation data
    corr_pivot = df.pivot(index="sector_1", columns="sector_2", values="correlation")

    # Custom green-white-red colormap
    from matplotlib.colors import LinearSegmentedColormap
    colors_list = [RED, "#FFCDD2", BG_WHITE, "#C8E6C9", DARK_GREEN]
    cmap = LinearSegmentedColormap.from_list("custom", colors_list, N=256)

    sectors = corr_pivot.index.tolist()
    n = len(sectors)
    data = corr_pivot.values

    im = ax.imshow(data, cmap=cmap, vmin=-1, vmax=1, aspect="auto")

    # Labels
    ax.set_xticks(range(n))
    ax.set_yticks(range(n))
    ax.set_xticklabels(sectors, rotation=45, ha="right", fontsize=8, color=DARK_GRAY)
    ax.set_yticklabels(sectors, fontsize=8, color=DARK_GRAY)

    # Annotate cells
    for i in range(n):
        for j in range(n):
            val = data[i, j]
            text_color = BG_WHITE if abs(val) > 0.6 else DARK_GRAY
            ax.text(j, i, f"{val:.2f}", ha="center", va="center",
                    fontsize=7.5, color=text_color, fontweight="bold")

    # Colorbar
    cbar = plt.colorbar(im, ax=ax, shrink=0.8, pad=0.02)
    cbar.set_label("Correlation", fontsize=9, color=GRAY)
    cbar.ax.tick_params(labelsize=8, colors=DARK_GRAY)

    ax.set_title("Sector Return Correlation Matrix", fontsize=14, fontweight="bold",
                  color=DARK_GRAY, pad=15)
    fig.text(0.06, 0.96, "NSE Market Analytics", fontsize=18, fontweight="bold",
             color=DARK_GRAY, fontfamily=FONT_FAMILY)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["bottom"].set_visible(False)
    ax.spines["left"].set_visible(False)

    plt.tight_layout(rect=[0.02, 0.02, 0.98, 0.93])
    plt.show()
