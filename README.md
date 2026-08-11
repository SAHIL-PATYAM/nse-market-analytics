# NSE Sector Analytics Pipeline & Dashboard

An automated, near-real-time data pipeline and Power BI dashboard analyzing relationships between sectors of the Indian stock market (NSE) — built as a portfolio project demonstrating end-to-end data engineering and analytics, not just a static analysis.

## Goal

Most portfolio dashboards show "here's some data." This project is built to answer a sharper question: **how do different sectors of the Indian market relate to each other** — which are leading, which are lagging, and which move together or in opposite directions — using data the pipeline collects itself, automatically, rather than a downloaded CSV.

Built specifically to:
- Demonstrate a real, unattended data pipeline (not just one-off analysis)
- Show comfort across the full stack: Python, SQL, automation, and BI
- Support freelance work targeting trading educators, where market-relevant content is directly useful
- Stand apart from a separate personal trading-performance dashboard project

## Tech stack

| Layer | Tool |
|---|---|
| Data source | `yfinance` (Python library, NSE price data) |
| Ingestion & processing | Python (pandas, SQLAlchemy) |
| Database | MySQL |
| Automation | Windows Task Scheduler |
| Analysis / prototyping | Jupyter Notebook |
| Visualization | Power BI Desktop |
| Reference data | Excel |

## Architecture

```
yfinance (NSE data)
      ↓
ingest.py  →  runs every 5 min via Task Scheduler
      ↓
MySQL (nse_market_analytics)
  ├── stocks                    50 NSE stocks, 15 sectors
  ├── price_ticks                5-min OHLCV, growing continuously
  ├── stock_daily_returns         per-stock daily % return
  ├── sector_performance_long     per-sector daily % return
  ├── sector_performance_index    per-sector cumulative index (base 100)
  └── sector_correlation          15×15 sector return correlation matrix
      ↓
Power BI (DAX measures + 3-page dashboard)
```

## Dashboard pages

1. **Sector Leaderboard** — KPI cards (leading/lagging sector, sectors/stocks tracked, pipeline health), sector ranking chart, performance trend chart
2. **Sector Relationships** — full correlation matrix between all 15 sectors
3. **Stock Drill-Down** — top gainers/losers among individual stocks, linked back to sector filters

## Notable engineering details

- Duplicate-safe ingestion (`UNIQUE KEY` + `INSERT IGNORE`) — safe to re-run without corrupting data
- Pipeline health measure that's aware of NSE market hours, avoiding false "stale data" alerts outside trading hours
- Task Scheduler configured to survive logouts, battery power, and (where supported) sleep — not just "works when the laptop's plugged in and open"

## Status

Pipeline live and self-sustaining. Data model and DAX measures complete. Dashboard visuals in progress.
