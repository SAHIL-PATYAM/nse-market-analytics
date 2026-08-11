"""
NSE Market Analytics — Power BI Data Source Script
===================================================
Usage: Power BI Desktop → Get Data → Python Script → Paste this script

This script connects to your MySQL database, pulls stocks + price_ticks,
computes all derived analytics, and outputs 4 DataFrames that Power BI
will auto-detect and let you import as tables:

  • df_ticks        — Raw intraday ticks with computed columns
  • df_overview     — Stock-level daily summary
  • df_sectors      — Sector-level aggregated metrics
  • df_correlation  — Sector return correlation matrix
"""

import pandas as pd
import numpy as np
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

# ─────────────────────────────────────────────
# 1. CONNECT TO MYSQL
# ─────────────────────────────────────────────
url = URL.create(
    drivername="mysql+pymysql",
    username="root",
    password="Trader##123",
    host="localhost",
    port=3306,
    database="nse_market_analytics"
)
engine = create_engine(url)

# ─────────────────────────────────────────────
# 2. PULL RAW DATA
# ─────────────────────────────────────────────
stocks = pd.read_sql("SELECT * FROM stocks", con=engine)
ticks = pd.read_sql("SELECT * FROM price_ticks ORDER BY symbol, timestamp", con=engine)

# ─────────────────────────────────────────────
# 3. ENRICH TICKS (df_ticks)
# ─────────────────────────────────────────────
ticks["date"] = ticks["timestamp"].dt.date
ticks["hour"] = ticks["timestamp"].dt.hour
ticks["time_slot"] = ticks["timestamp"].dt.strftime("%H:%M")
ticks["candle_body"] = ticks["close"] - ticks["open"]
ticks["is_bullish"] = ticks["close"] >= ticks["open"]
ticks["price_range"] = ticks["high"] - ticks["low"]

# Merge sector info
df_ticks = ticks.merge(stocks[["symbol", "sector"]], on="symbol", how="left")

# ─────────────────────────────────────────────
# 4. STOCK DAILY SUMMARY (df_overview)
# ─────────────────────────────────────────────
daily = df_ticks.groupby(["symbol", "sector", "date"]).agg(
    open_price=("open", "first"),
    close_price=("close", "last"),
    high_price=("high", "max"),
    low_price=("low", "min"),
    total_volume=("volume", "sum"),
    avg_volume=("volume", "mean"),
    tick_count=("close", "count"),
    # VWAP = sum(typical_price * volume) / sum(volume)
    vwap_numerator=("close", lambda x: ((df_ticks.loc[x.index, "high"] + df_ticks.loc[x.index, "low"] + df_ticks.loc[x.index, "close"]) / 3 * df_ticks.loc[x.index, "volume"]).sum()),
    vwap_denominator=("volume", "sum"),
).reset_index()

daily["vwap"] = np.where(
    daily["vwap_denominator"] > 0,
    daily["vwap_numerator"] / daily["vwap_denominator"],
    0
)
daily["daily_return_pct"] = ((daily["close_price"] - daily["open_price"]) / daily["open_price"]) * 100
daily["day_range_pct"] = ((daily["high_price"] - daily["low_price"]) / daily["low_price"]) * 100

# Volume spike: today's volume vs stock's average daily volume
stock_avg_vol = daily.groupby("symbol")["total_volume"].mean().reset_index()
stock_avg_vol.columns = ["symbol", "avg_daily_volume"]
daily = daily.merge(stock_avg_vol, on="symbol", how="left")
daily["volume_spike_ratio"] = np.where(
    daily["avg_daily_volume"] > 0,
    daily["total_volume"] / daily["avg_daily_volume"],
    1
)

df_overview = daily[[
    "symbol", "sector", "date",
    "open_price", "close_price", "high_price", "low_price",
    "total_volume", "avg_volume", "vwap",
    "daily_return_pct", "day_range_pct", "volume_spike_ratio",
    "tick_count"
]].copy()

# ─────────────────────────────────────────────
# 5. SECTOR SUMMARY (df_sectors)
# ─────────────────────────────────────────────
df_sectors = df_overview.groupby(["sector", "date"]).agg(
    stock_count=("symbol", "nunique"),
    avg_return=("daily_return_pct", "mean"),
    median_return=("daily_return_pct", "median"),
    return_std=("daily_return_pct", "std"),
    total_volume=("total_volume", "sum"),
    avg_volume_spike=("volume_spike_ratio", "mean"),
    best_return=("daily_return_pct", "max"),
    worst_return=("daily_return_pct", "min"),
).reset_index()

# Find best/worst stock per sector per day
best_stocks = df_overview.loc[df_overview.groupby(["sector", "date"])["daily_return_pct"].idxmax()][["sector", "date", "symbol"]].rename(columns={"symbol": "best_stock"})
worst_stocks = df_overview.loc[df_overview.groupby(["sector", "date"])["daily_return_pct"].idxmin()][["sector", "date", "symbol"]].rename(columns={"symbol": "worst_stock"})

df_sectors = df_sectors.merge(best_stocks, on=["sector", "date"], how="left")
df_sectors = df_sectors.merge(worst_stocks, on=["sector", "date"], how="left")

# ─────────────────────────────────────────────
# 6. SECTOR CORRELATION MATRIX (df_correlation)
# ─────────────────────────────────────────────
sector_returns = df_overview.groupby(["sector", "date"])["daily_return_pct"].mean().reset_index()
sector_pivot = sector_returns.pivot(index="date", columns="sector", values="daily_return_pct")
corr_matrix = sector_pivot.corr().round(2)

# Flatten into a table for Power BI (sector_1, sector_2, correlation)
df_correlation = corr_matrix.reset_index().melt(
    id_vars="sector",
    var_name="sector_2",
    value_name="correlation"
)
df_correlation.columns = ["sector_1", "sector_2", "correlation"]

# ─────────────────────────────────────────────
# Power BI will auto-detect these DataFrames:
#   • df_ticks
#   • df_overview
#   • df_sectors
#   • df_correlation
# ─────────────────────────────────────────────
print(f"df_ticks:       {df_ticks.shape[0]:>6,} rows × {df_ticks.shape[1]} cols")
print(f"df_overview:    {df_overview.shape[0]:>6,} rows × {df_overview.shape[1]} cols")
print(f"df_sectors:     {df_sectors.shape[0]:>6,} rows × {df_sectors.shape[1]} cols")
print(f"df_correlation: {df_correlation.shape[0]:>6,} rows × {df_correlation.shape[1]} cols")
