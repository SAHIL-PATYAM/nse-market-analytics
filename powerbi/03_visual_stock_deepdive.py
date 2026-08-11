"""
NSE Market Analytics — Page 2: Stock Deep-Dive
================================================
Power BI: Insert → Python Visual → drag these columns into Values:
  From df_ticks: symbol, sector, timestamp, open, high, low, close, volume, date, hour, time_slot
  (Filter to a single stock using a Power BI slicer on the page)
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
CYAN_ACCENT = "#00897B"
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
df["timestamp"] = pd.to_datetime(df["timestamp"])
df["date"] = pd.to_datetime(df["date"])
df = df.sort_values("timestamp")

stock_name = df["symbol"].iloc[0]
sector_name = df["sector"].iloc[0] if "sector" in df.columns else ""

# Latest day data
latest_date = df["date"].max()
df_day = df[df["date"] == latest_date].copy()
df_day = df_day.sort_values("timestamp")

# KPIs
last_close = df_day["close"].iloc[-1]
first_open = df_day["open"].iloc[0]
day_change_pct = ((last_close - first_open) / first_open) * 100
day_high = df_day["high"].max()
day_low = df_day["low"].min()
total_vol = df_day["volume"].sum()

# VWAP
typical_price = (df_day["high"] + df_day["low"] + df_day["close"]) / 3
vwap = (typical_price * df_day["volume"]).sum() / df_day["volume"].sum() if df_day["volume"].sum() > 0 else 0

# Volume by hour
vol_by_hour = df_day.groupby("hour")["volume"].sum()

# Volume spike ratio (today vs average)
daily_vols = df.groupby("date")["volume"].sum()
avg_daily_vol = daily_vols.mean()
spike_ratio = total_vol / avg_daily_vol if avg_daily_vol > 0 else 1

# ─────────────────────────────────────────────
# FIGURE LAYOUT
# ─────────────────────────────────────────────
fig = plt.figure(figsize=(18, 11), facecolor=BG_WHITE)
gs = gridspec.GridSpec(3, 2, height_ratios=[0.8, 3, 2], hspace=0.35, wspace=0.3,
                       left=0.06, right=0.94, top=0.92, bottom=0.05)

# ─────── TITLE ───────
fig.text(0.06, 0.96, "NSE Market Analytics", fontsize=22, fontweight="bold",
         color=DARK_GRAY, fontfamily=FONT_FAMILY)
fig.text(0.06, 0.935, f"Stock Deep-Dive  |  {stock_name}", fontsize=14, color=GRAY,
         fontfamily=FONT_FAMILY)
fig.text(0.94, 0.96, latest_date.strftime("%d %b %Y"), fontsize=12, color=GRAY,
         ha="right", fontfamily=FONT_FAMILY)
if sector_name:
    fig.text(0.94, 0.935, sector_name, fontsize=10, color=BORDER_GRAY, ha="right",
             fontfamily=FONT_FAMILY)

# ─────── KPI CARDS (Row 0) ───────
ax_kpi = fig.add_subplot(gs[0, :])
ax_kpi.set_xlim(0, 12.5)
ax_kpi.set_ylim(0, 1)
ax_kpi.axis("off")

kpis = [
    ("Last Close", f"₹{last_close:,.2f}", DARK_GREEN),
    ("Day Change", f"{day_change_pct:+.2f}%", GREEN if day_change_pct >= 0 else RED),
    ("VWAP", f"₹{vwap:,.2f}", CYAN_ACCENT),
    ("Day High", f"₹{day_high:,.2f}", DARK_GRAY),
    ("Day Low", f"₹{day_low:,.2f}", DARK_GRAY),
]

for i, (label, value, color) in enumerate(kpis):
    x = i * 2.5 + 0.1
    rect = plt.Rectangle((x, 0.05), 2.3, 0.85, facecolor=BG_LIGHT, edgecolor=BORDER_GRAY,
                          linewidth=1, transform=ax_kpi.transData, zorder=1)
    ax_kpi.add_patch(rect)
    ax_kpi.text(x + 1.15, 0.68, label, ha="center", va="center", fontsize=9,
                color=GRAY, fontweight="normal", zorder=2)
    ax_kpi.text(x + 1.15, 0.35, value, ha="center", va="center", fontsize=14,
                color=color, fontweight="bold", zorder=2)

# ─────── INTRADAY PRICE + VOLUME CHART (Row 1, spans both) ───────
ax_price = fig.add_subplot(gs[1, :])
ax_vol = ax_price.twinx()

# Volume bars (background)
time_idx = range(len(df_day))
ax_vol.bar(time_idx, df_day["volume"].values / 1e3, color=LIGHT_GRAY, alpha=0.5,
           width=0.8, edgecolor="none", label="Volume (K)")
ax_vol.set_ylabel("Volume (K)", fontsize=9, color=BORDER_GRAY)
ax_vol.tick_params(axis="y", colors=BORDER_GRAY, labelsize=8)
ax_vol.spines["right"].set_color(LIGHT_GRAY)

# Price line
ax_price.plot(time_idx, df_day["close"].values, color=DARK_GREEN, linewidth=2, zorder=3,
              label="Close Price")

# VWAP reference line
ax_price.axhline(y=vwap, color=CYAN_ACCENT, linewidth=1, linestyle="--", alpha=0.7,
                 zorder=2, label=f"VWAP ₹{vwap:,.0f}")

# Highlight open and close
ax_price.scatter([0], [first_open], color=GREEN, s=60, zorder=4, edgecolors="white", linewidths=1.5)
ax_price.scatter([len(df_day)-1], [last_close], color=GREEN if day_change_pct >= 0 else RED,
                 s=60, zorder=4, edgecolors="white", linewidths=1.5)

# Annotations
ax_price.annotate(f"Open ₹{first_open:,.0f}", xy=(0, first_open),
                  xytext=(3, first_open + (day_high - day_low) * 0.15),
                  fontsize=8, color=DARK_GRAY, fontweight="bold",
                  arrowprops=dict(arrowstyle="-", color=GRAY, lw=0.5))

close_color = GREEN if day_change_pct >= 0 else RED
ax_price.annotate(f"Close ₹{last_close:,.0f} ({day_change_pct:+.2f}%)",
                  xy=(len(df_day)-1, last_close),
                  xytext=(len(df_day)-5, last_close + (day_high - day_low) * 0.15),
                  fontsize=8, color=close_color, fontweight="bold",
                  arrowprops=dict(arrowstyle="-", color=GRAY, lw=0.5))

# X-axis labels (show every 6th tick for readability)
tick_positions = list(range(0, len(df_day), max(1, len(df_day) // 8)))
ax_price.set_xticks(tick_positions)
ax_price.set_xticklabels([df_day["time_slot"].iloc[t] for t in tick_positions],
                          fontsize=8, color=DARK_GRAY)

ax_price.set_ylabel("Price (₹)", fontsize=9, color=DARK_GRAY)
ax_price.set_title("Intraday Price Movement", fontsize=12, fontweight="bold",
                    color=DARK_GRAY, loc="left", pad=10)
ax_price.legend(fontsize=8, frameon=False, loc="upper left")
ax_price.spines["top"].set_visible(False)

# ─────── VOLUME BY HOUR (Row 2, Left) ───────
ax_hourly = fig.add_subplot(gs[2, 0])
hours = vol_by_hour.index.astype(int)
volumes = vol_by_hour.values / 1e6
bar_colors = [DARK_GREEN if v == max(volumes) else GREEN for v in volumes]
bars = ax_hourly.bar(hours, volumes, color=bar_colors, width=0.6, edgecolor="none")

ax_hourly.set_xlabel("Hour of Day", fontsize=9, color=GRAY)
ax_hourly.set_ylabel("Volume (Millions)", fontsize=9, color=GRAY)
ax_hourly.set_title("Volume by Hour", fontsize=12, fontweight="bold", color=DARK_GRAY,
                     loc="left", pad=10)
ax_hourly.set_xticks(hours)
ax_hourly.set_xticklabels([f"{h}:00" for h in hours], fontsize=8, color=DARK_GRAY)
ax_hourly.spines["top"].set_visible(False)
ax_hourly.spines["right"].set_visible(False)

# Value labels
for bar, v in zip(bars, volumes):
    ax_hourly.text(bar.get_x() + bar.get_width()/2, bar.get_height() + max(volumes)*0.02,
                   f"{v:.1f}M", ha="center", fontsize=7.5, color=DARK_GRAY, fontweight="bold")

# ─────── VOLUME SPIKE GAUGE (Row 2, Right) ───────
ax_gauge = fig.add_subplot(gs[2, 1])
ax_gauge.axis("off")
ax_gauge.set_title("Volume Spike Analysis", fontsize=12, fontweight="bold",
                    color=DARK_GRAY, loc="left", pad=10)

# Spike ratio display
spike_color = RED if spike_ratio > 1.5 else (GREEN if spike_ratio > 1.0 else GRAY)
spike_label = "🔴 HIGH VOLUME" if spike_ratio > 1.5 else ("🟢 ABOVE AVG" if spike_ratio > 1.0 else "⚪ NORMAL")

# Large ratio number
ax_gauge.text(0.5, 0.65, f"{spike_ratio:.2f}x", ha="center", va="center",
              fontsize=48, color=spike_color, fontweight="bold",
              transform=ax_gauge.transAxes)
ax_gauge.text(0.5, 0.48, "Volume Spike Ratio", ha="center", va="center",
              fontsize=11, color=GRAY, transform=ax_gauge.transAxes)
ax_gauge.text(0.5, 0.38, spike_label, ha="center", va="center",
              fontsize=11, color=spike_color, fontweight="bold",
              transform=ax_gauge.transAxes)

# Details
details = [
    f"Today's Volume:    {total_vol/1e6:.1f}M",
    f"Average Volume:    {avg_daily_vol/1e6:.1f}M",
    f"Days Tracked:       {len(daily_vols)}",
]
for i, detail in enumerate(details):
    ax_gauge.text(0.5, 0.22 - i * 0.08, detail, ha="center", va="center",
                  fontsize=9, color=DARK_GRAY, fontfamily="Consolas",
                  transform=ax_gauge.transAxes)

# Border box
rect = plt.Rectangle((0.05, 0.02), 0.9, 0.9, facecolor=BG_LIGHT, edgecolor=BORDER_GRAY,
                      linewidth=1, transform=ax_gauge.transAxes, zorder=0)
ax_gauge.add_patch(rect)

plt.show()
