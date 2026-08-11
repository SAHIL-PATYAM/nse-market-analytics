import pandas as pd
import yfinance as yf
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from datetime import datetime
from dotenv import load_dotenv
import os

load_dotenv()

url = URL.create(
    drivername="mysql+pymysql",
    username="root",
    password=os.getenv("DB_PASSWORD"),
    host="localhost",
    port=3306,
    database="nse_market_analytics"
)
engine = create_engine(url)
stocks_df = pd.read_sql("SELECT symbol FROM stocks", con=engine)
symbols = stocks_df["symbol"].tolist()
tickers = [s + ".NS" for s in symbols]
data = yf.download(tickers, period="1d", interval="5m", group_by="ticker", progress=False)
all_rows = []
failed = []
for symbol, ticker in zip(symbols, tickers):
    try:
        stock_data = data[ticker].reset_index()
        stock_data["symbol"] = symbol
        stock_data = stock_data.rename(columns={
            "Datetime": "timestamp",
            "Open": "open", "High": "high", "Low": "low", "Close": "close", "Volume": "volume"
        })
        all_rows.append(stock_data[["symbol", "timestamp", "open", "high", "low", "close", "volume"]])
    except Exception:
        failed.append(symbol)
if all_rows:
    final_df = pd.concat(all_rows, ignore_index=True)
    final_df["timestamp"] = final_df["timestamp"].dt.tz_localize(None)
    final_df = final_df.dropna()
    records = final_df.to_dict(orient="records")
    insert_query = text("""
        INSERT IGNORE INTO price_ticks (symbol, timestamp, open, high, low, close, volume)
        VALUES (:symbol, :timestamp, :open, :high, :low, :close, :volume)
    """)
    with engine.begin() as conn:
        conn.execute(insert_query, records)
    print(f"[{datetime.now()}] Processed {len(records)} rows, {len(failed)} symbols failed")
else:
    print(f"[{datetime.now()}] No data pulled")
if failed:
    print("Failed symbols:", failed)
