"""
NSE Market Analytics — Page 1: Market Overview
================================================
Power BI: Insert → Python Visual → drag these columns into Values:
  From df_overview: symbol, sector, date, daily_return_pct, total_volume, close_price, vwap
Then paste this script.

Style: Clean white background, olive green + gray, corporate minimalist.
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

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

# ─────────────────────────────────────────────
# DATA PREP (uses 'dataset' from Power BI)
# ─────────────────────────────────────────────
df = dataset.copy()
df["date"] = pd.to_datetime(df["date"])
latest_date = df["date"].max()
df_latest = df[df["date"] == latest_date].copy()

# Sector performance
sector_perf = df_latest.groupby("sector")["daily_return_pct"].mean().sort_values()

# Top gainers / losers
top_gainers = df_latest.nlargest(10, "daily_return_pct")
top_losers = df_latest.nsmallest(5, "daily_return_pct")

# KPIs
avg_return = df_latest["daily_return_pct"].mean()
total_vol = df_latest["total_volume"].sum()
top_gainer_row = df_latest.loc[df_latest["daily_return_pct"].idxmax()]
top_loser_row = df_latest.loc[df_latest["daily_return_pct"].idxmin()]

# Daily volume trend
vol_trend = df.groupby("date")["total_volume"].sum().sort_index()

# ─────────────────────────────────────────────
# FIGURE LAYOUT
# ─────────────────────────────────────────────
fig = plt.figure(figsize=(18, 11), facecolor=BG_WHITE)
gs = gridspec.GridSpec(3, 2, height_ratios=[0.8, 2.5, 2.5], hspace=0.35, wspace=0.3,
                       left=0.05, right=0.95, top=0.92, bottom=0.05)

# Title
fig.text(0.05, 0.96, "NSE Market Analytics", fontsize=22, fontweight="bold",
         color=DARK_GRAY, fontfamily=FONT_FAMILY)
fig.text(0.05, 0.935, "Overview", fontsize=14, color=GRAY, fontfamily=FONT_FAMILY)
fig.text(0.95, 0.96, latest_date.strftime("%d %b %Y"), fontsize=12,
         color=GRAY, ha="right", fontfamily=FONT_FAMILY)

# ─────── KPI CARDS (Row 0, spans both columns) ───────
ax_kpi = fig.add_subplot(gs[0, :])
ax_kpi.set_xlim(0, 10)
ax_kpi.set_ylim(0, 1)
ax_kpi.axis("off")

kpis = [
    ("Avg Return", f"{avg_return:+.2f}%", GREEN if avg_return >= 0 else RED),
    ("Total Volume", f"{total_vol/1e6:.1f}M", DARK_GREEN),
    ("Top Gainer", f"{top_gainer_row['symbol']}  {top_gainer_row['daily_return_pct']:+.2f}%", GREEN),
    ("Top Loser", f"{top_loser_row['symbol']}  {top_loser_row['daily_return_pct']:+.2f}%", RED),
]

for i, (label, value, color) in enumerate(kpis):
    x = i * 2.5 + 0.25
    # Card background
    rect = plt.Rectangle((x, 0.05), 2.2, 0.85, facecolor=BG_LIGHT, edgecolor=BORDER_GRAY,
                          linewidth=1, transform=ax_kpi.transData, zorder=1)
    ax_kpi.add_patch(rect)
    # Label
    ax_kpi.text(x + 1.1, 0.68, label, ha="center", va="center", fontsize=9,
                color=GRAY, fontweight="normal", zorder=2)
    # Value
    ax_kpi.text(x + 1.1, 0.35, value, ha="center", va="center", fontsize=15,
                color=color, fontweight="bold", zorder=2)

# ─────── SECTOR PERFORMANCE BAR CHART (Row 1, Left) ───────
ax_sector = fig.add_subplot(gs[1, 0])
colors = [GREEN if v >= 0 else RED for v in sector_perf.values]
bars = ax_sector.barh(range(len(sector_perf)), sector_perf.values, color=colors, height=0.6, edgecolor="none")
ax_sector.set_yticks(range(len(sector_perf)))
ax_sector.set_yticklabels(sector_perf.index, fontsize=8, color=DARK_GRAY)
ax_sector.set_xlabel("Avg Daily Return %", fontsize=9, color=GRAY)
ax_sector.set_title("Sector Performance", fontsize=12, fontweight="bold", color=DARK_GRAY, loc="left", pad=10)
ax_sector.axvline(x=0, color=BORDER_GRAY, linewidth=0.8, linestyle="-")
ax_sector.spines["top"].set_visible(False)
ax_sector.spines["right"].set_visible(False)

# Add value labels
for bar, val in zip(bars, sector_perf.values):
    x_pos = bar.get_width()
    align = "left" if val >= 0 else "right"
    offset = 0.02 if val >= 0 else -0.02
    ax_sector.text(x_pos + offset, bar.get_y() + bar.get_height()/2,
                   f"{val:+.2f}%", va="center", ha=align, fontsize=8,
                   color=GREEN if val >= 0 else RED, fontweight="bold")

# ─────── TOP GAINERS TABLE (Row 1, Right) ───────
ax_table = fig.add_subplot(gs[1, 1])
ax_table.axis("off")
ax_table.set_title("Top Gainers / Losers", fontsize=12, fontweight="bold",
                    color=DARK_GRAY, loc="left", pad=10)

# Headers
headers = ["Symbol", "Sector", "Return %", "Volume", "VWAP"]
header_x = [0.02, 0.18, 0.50, 0.68, 0.86]
for hx, h in zip(header_x, headers):
    ax_table.text(hx, 0.95, h, fontsize=9, fontweight="bold", color=DARK_GRAY,
                  transform=ax_table.transAxes)

# Divider line under header
ax_table.axhline(y=0.93, xmin=0.01, xmax=0.99, color=BORDER_GRAY, linewidth=0.8,
                 transform=ax_table.transAxes)

# Rows
display_stocks = pd.concat([top_gainers.head(7), top_losers.head(3)])
row_height = 0.085
for i, (_, row) in enumerate(display_stocks.iterrows()):
    y = 0.88 - i * row_height
    bg_color = BG_LIGHT if i % 2 == 0 else BG_WHITE
    rect = plt.Rectangle((0.01, y - 0.03), 0.98, row_height - 0.005,
                          facecolor=bg_color, edgecolor="none",
                          transform=ax_table.transAxes, zorder=0)
    ax_table.add_patch(rect)

    ret_color = GREEN if row["daily_return_pct"] >= 0 else RED
    ax_table.text(header_x[0], y, str(row["symbol"]), fontsize=8, color=DARK_GRAY,
                  transform=ax_table.transAxes)
    ax_table.text(header_x[1], y, str(row["sector"])[:18], fontsize=7, color=GRAY,
                  transform=ax_table.transAxes)
    ax_table.text(header_x[2], y, f"{row['daily_return_pct']:+.2f}%", fontsize=8.5,
                  color=ret_color, fontweight="bold", transform=ax_table.transAxes)
    ax_table.text(header_x[3], y, f"{row['total_volume']/1e6:.1f}M", fontsize=8,
                  color=DARK_GRAY, transform=ax_table.transAxes)
    ax_table.text(header_x[4], y, f"₹{row['vwap']:,.0f}", fontsize=8,
                  color=DARK_GRAY, transform=ax_table.transAxes)

# ─────── DAILY VOLUME TREND (Row 2, spans both) ───────
ax_vol = fig.add_subplot(gs[2, :])
dates = vol_trend.index
volumes = vol_trend.values / 1e6
bars = ax_vol.bar(range(len(dates)), volumes, color=DARK_GREEN, alpha=0.7, width=0.6, edgecolor="none")
avg_line = np.mean(volumes)
ax_vol.axhline(y=avg_line, color=GRAY, linewidth=1.2, linestyle="--", label=f"Avg: {avg_line:.0f}M")

# Trend line
z = np.polyfit(range(len(dates)), volumes, 1)
p = np.poly1d(z)
ax_vol.plot(range(len(dates)), p(range(len(dates))), color=RED, linewidth=1.5, linestyle="-",
            alpha=0.7, label="Trend")

ax_vol.set_xticks(range(len(dates)))
ax_vol.set_xticklabels([d.strftime("%d %b") for d in dates], fontsize=8, rotation=0, color=DARK_GRAY)
ax_vol.set_ylabel("Volume (Millions)", fontsize=9, color=GRAY)
ax_vol.set_title("Daily Volume Trend", fontsize=12, fontweight="bold", color=DARK_GRAY, loc="left", pad=10)
ax_vol.legend(fontsize=8, frameon=False, loc="upper right")
ax_vol.spines["top"].set_visible(False)
ax_vol.spines["right"].set_visible(False)

# Value labels on bars
for i, v in enumerate(volumes):
    ax_vol.text(i, v + max(volumes) * 0.02, f"{v:.0f}M", ha="center", fontsize=7.5,
                color=DARK_GRAY, fontweight="bold")

plt.show()
