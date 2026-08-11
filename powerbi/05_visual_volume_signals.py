"""
NSE Market Analytics — Page 4: Volume & Momentum Signals
=========================================================
Power BI: Insert → Python Visual → drag these columns into Values:
  From df_overview: symbol, sector, date, daily_return_pct, total_volume, volume_spike_ratio, day_range_pct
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
AMBER = "#FF8F00"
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
# DATA PREP
# ─────────────────────────────────────────────
df = dataset.copy()
df["date"] = pd.to_datetime(df["date"])
latest_date = df["date"].max()
df_latest = df[df["date"] == latest_date].copy()

# KPIs
spike_stocks = df_latest[df_latest["volume_spike_ratio"] > 1.5]
n_spikes = len(spike_stocks)
if len(df_latest) > 0:
    highest_spike = df_latest.loc[df_latest["volume_spike_ratio"].idxmax()]
    most_volatile = df_latest.loc[df_latest["day_range_pct"].idxmax()]
else:
    highest_spike = None
    most_volatile = None

# ─────────────────────────────────────────────
# FIGURE LAYOUT
# ─────────────────────────────────────────────
fig = plt.figure(figsize=(18, 11), facecolor=BG_WHITE)
gs = gridspec.GridSpec(3, 2, height_ratios=[0.8, 2.5, 2.5], hspace=0.35, wspace=0.3,
                       left=0.06, right=0.94, top=0.92, bottom=0.05)

# Title
fig.text(0.06, 0.96, "NSE Market Analytics", fontsize=22, fontweight="bold",
         color=DARK_GRAY, fontfamily=FONT_FAMILY)
fig.text(0.06, 0.935, "Volume & Momentum Signals", fontsize=14, color=GRAY,
         fontfamily=FONT_FAMILY)
fig.text(0.94, 0.96, latest_date.strftime("%d %b %Y"), fontsize=12, color=GRAY,
         ha="right", fontfamily=FONT_FAMILY)

# ─────── KPI CARDS (Row 0) ───────
ax_kpi = fig.add_subplot(gs[0, :])
ax_kpi.set_xlim(0, 10)
ax_kpi.set_ylim(0, 1)
ax_kpi.axis("off")

kpis = [
    ("Volume Spikes (>1.5x)", f"{n_spikes} stocks", RED if n_spikes > 5 else AMBER),
    ("Highest Spike",
     f"{highest_spike['symbol']}  {highest_spike['volume_spike_ratio']:.2f}x" if highest_spike is not None else "N/A",
     RED),
    ("Most Volatile",
     f"{most_volatile['symbol']}  {most_volatile['day_range_pct']:.2f}%" if most_volatile is not None else "N/A",
     AMBER),
]

for i, (label, value, color) in enumerate(kpis):
    x = i * 3.3 + 0.15
    rect = plt.Rectangle((x, 0.05), 3.0, 0.85, facecolor=BG_LIGHT, edgecolor=BORDER_GRAY,
                          linewidth=1, transform=ax_kpi.transData, zorder=1)
    ax_kpi.add_patch(rect)
    ax_kpi.text(x + 1.5, 0.68, label, ha="center", va="center", fontsize=9,
                color=GRAY, fontweight="normal", zorder=2)
    ax_kpi.text(x + 1.5, 0.35, value, ha="center", va="center", fontsize=14,
                color=color, fontweight="bold", zorder=2)

# ─────── RETURN vs VOLUME SPIKE SCATTER (Row 1, Left) ───────
ax_scatter = fig.add_subplot(gs[1, 0])

# Color by: above/below threshold
for _, row in df_latest.iterrows():
    if row["volume_spike_ratio"] > 1.5 and row["daily_return_pct"] > 0:
        color = GREEN
        alpha = 0.9
    elif row["volume_spike_ratio"] > 1.5:
        color = RED
        alpha = 0.9
    else:
        color = LIGHT_GRAY
        alpha = 0.5

    ax_scatter.scatter(row["daily_return_pct"], row["volume_spike_ratio"],
                       s=80, color=color, alpha=alpha, edgecolors="white", linewidths=0.5, zorder=3)

    # Label stocks above threshold
    if row["volume_spike_ratio"] > 1.5:
        ax_scatter.text(row["daily_return_pct"] + 0.05, row["volume_spike_ratio"] + 0.03,
                        row["symbol"], fontsize=7, color=DARK_GRAY, fontweight="bold")

# Threshold lines
ax_scatter.axhline(y=1.5, color=RED, linewidth=1, linestyle="--", alpha=0.5, label="1.5x Spike Threshold")
ax_scatter.axhline(y=1.0, color=BORDER_GRAY, linewidth=0.8, linestyle="-", alpha=0.3)
ax_scatter.axvline(x=0, color=BORDER_GRAY, linewidth=0.8, linestyle="-", alpha=0.3)

ax_scatter.set_xlabel("Daily Return %", fontsize=9, color=GRAY)
ax_scatter.set_ylabel("Volume Spike Ratio", fontsize=9, color=GRAY)
ax_scatter.set_title("Return vs Volume Spike", fontsize=12, fontweight="bold",
                      color=DARK_GRAY, loc="left", pad=10)
ax_scatter.legend(fontsize=8, frameon=False, loc="upper left")
ax_scatter.spines["top"].set_visible(False)
ax_scatter.spines["right"].set_visible(False)

# Quadrant labels
xlim = ax_scatter.get_xlim()
ylim = ax_scatter.get_ylim()
ax_scatter.text(xlim[1] * 0.7, ylim[1] * 0.92, "Breakout ↗", fontsize=9, color=GREEN,
                fontweight="bold", alpha=0.6, ha="center")
ax_scatter.text(xlim[0] * 0.7, ylim[1] * 0.92, "Distribution ↙", fontsize=9, color=RED,
                fontweight="bold", alpha=0.6, ha="center")

# ─────── VOLUME SPIKE ALERTS TABLE (Row 1, Right) ───────
ax_table = fig.add_subplot(gs[1, 1])
ax_table.axis("off")
ax_table.set_title("Volume Spike Alerts", fontsize=12, fontweight="bold",
                    color=DARK_GRAY, loc="left", pad=10)

# Headers
headers = ["Symbol", "Sector", "Spike", "Return %", "Range %"]
header_x = [0.02, 0.20, 0.52, 0.70, 0.88]
for hx, h in zip(header_x, headers):
    ax_table.text(hx, 0.95, h, fontsize=9, fontweight="bold", color=DARK_GRAY,
                  transform=ax_table.transAxes)

ax_table.axhline(y=0.93, xmin=0.01, xmax=0.99, color=BORDER_GRAY, linewidth=0.8,
                 transform=ax_table.transAxes)

# Show top spikes
alert_df = df_latest.sort_values("volume_spike_ratio", ascending=False).head(12)
row_height = 0.075
for i, (_, row) in enumerate(alert_df.iterrows()):
    y = 0.88 - i * row_height
    bg_color = BG_LIGHT if i % 2 == 0 else BG_WHITE
    rect = plt.Rectangle((0.01, y - 0.025), 0.98, row_height - 0.005,
                          facecolor=bg_color, edgecolor="none",
                          transform=ax_table.transAxes, zorder=0)
    ax_table.add_patch(rect)

    ret_color = GREEN if row["daily_return_pct"] >= 0 else RED
    spike_color = RED if row["volume_spike_ratio"] > 1.5 else (AMBER if row["volume_spike_ratio"] > 1.2 else DARK_GRAY)

    ax_table.text(header_x[0], y, str(row["symbol"]), fontsize=8, color=DARK_GRAY,
                  transform=ax_table.transAxes)
    ax_table.text(header_x[1], y, str(row["sector"])[:16], fontsize=7, color=GRAY,
                  transform=ax_table.transAxes)
    ax_table.text(header_x[2], y, f"{row['volume_spike_ratio']:.2f}x", fontsize=8.5,
                  color=spike_color, fontweight="bold", transform=ax_table.transAxes)
    ax_table.text(header_x[3], y, f"{row['daily_return_pct']:+.2f}%", fontsize=8.5,
                  color=ret_color, fontweight="bold", transform=ax_table.transAxes)
    ax_table.text(header_x[4], y, f"{row['day_range_pct']:.2f}%", fontsize=8,
                  color=DARK_GRAY, transform=ax_table.transAxes)

# ─────── SECTOR RANKING (Row 2, Left) ───────
ax_rank = fig.add_subplot(gs[2, 0])

# Average return by sector on latest date
sector_ret = df_latest.groupby("sector")["daily_return_pct"].mean().sort_values(ascending=True)
colors = [GREEN if v >= 0 else RED for v in sector_ret.values]

bars = ax_rank.barh(range(len(sector_ret)), sector_ret.values, color=colors, height=0.6, edgecolor="none")
ax_rank.set_yticks(range(len(sector_ret)))
ax_rank.set_yticklabels(sector_ret.index, fontsize=7.5, color=DARK_GRAY)
ax_rank.axvline(x=0, color=BORDER_GRAY, linewidth=0.8)
ax_rank.set_xlabel("Avg Return %", fontsize=9, color=GRAY)
ax_rank.set_title("Sector Ranking (Today)", fontsize=12, fontweight="bold",
                    color=DARK_GRAY, loc="left", pad=10)
ax_rank.spines["top"].set_visible(False)
ax_rank.spines["right"].set_visible(False)

for bar, val in zip(bars, sector_ret.values):
    x_pos = bar.get_width()
    align = "left" if val >= 0 else "right"
    offset = 0.02 if val >= 0 else -0.02
    ax_rank.text(x_pos + offset, bar.get_y() + bar.get_height()/2,
                 f"{val:+.2f}%", va="center", ha=align, fontsize=7.5,
                 color=GREEN if val >= 0 else RED, fontweight="bold")

# ─────── SIGNAL SUMMARY (Row 2, Right) ───────
ax_signals = fig.add_subplot(gs[2, 1])
ax_signals.axis("off")
ax_signals.set_title("Signal Summary", fontsize=12, fontweight="bold",
                      color=DARK_GRAY, loc="left", pad=10)

# Build signal insights
bullish_breakouts = df_latest[(df_latest["volume_spike_ratio"] > 1.5) & (df_latest["daily_return_pct"] > 0)]
bearish_dist = df_latest[(df_latest["volume_spike_ratio"] > 1.5) & (df_latest["daily_return_pct"] < 0)]
high_volatility = df_latest[df_latest["day_range_pct"] > df_latest["day_range_pct"].quantile(0.8)]

signals = [
    (GREEN, f"Bullish Breakouts: {len(bullish_breakouts)}",
     f"High volume + positive return — potential momentum plays",
     ", ".join(bullish_breakouts["symbol"].head(5).tolist()) if len(bullish_breakouts) > 0 else "None"),

    (RED, f"Bearish Distribution: {len(bearish_dist)}",
     f"High volume + negative return — potential sell-off",
     ", ".join(bearish_dist["symbol"].head(5).tolist()) if len(bearish_dist) > 0 else "None"),

    (AMBER, f"High Volatility: {len(high_volatility)}",
     f"Top 20% by day range — high intraday movement",
     ", ".join(high_volatility["symbol"].head(5).tolist()) if len(high_volatility) > 0 else "None"),
]

for i, (color, title, desc, stocks) in enumerate(signals):
    y = 0.82 - i * 0.30

    # Colored circle indicator
    circle = plt.Circle((0.05, y), 0.025, color=color, transform=ax_signals.transAxes, zorder=3)
    ax_signals.add_patch(circle)

    # Signal text
    ax_signals.text(0.10, y + 0.02, title, fontsize=11, fontweight="bold", color=DARK_GRAY,
                    transform=ax_signals.transAxes, va="center")
    ax_signals.text(0.10, y - 0.05, desc, fontsize=8.5, color=GRAY,
                    transform=ax_signals.transAxes, va="center")
    ax_signals.text(0.10, y - 0.11, f"Stocks: {stocks}", fontsize=8, color=color,
                    transform=ax_signals.transAxes, va="center", fontweight="bold",
                    style="italic")

# Border
rect = plt.Rectangle((0.02, 0.02), 0.96, 0.92, facecolor=BG_LIGHT, edgecolor=BORDER_GRAY,
                      linewidth=1, transform=ax_signals.transAxes, zorder=0)
ax_signals.add_patch(rect)

plt.show()
