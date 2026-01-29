import pandas as pd
import yfinance as yf

def get_nasdaq_weekly_price(start: str = "2026-01-10") -> pd.DataFrame:
    """
    Fetch NASDAQ-100 proxy price data and align it to COT frequency.

    This function:
    - Downloads daily price data for QQQ (NASDAQ-100 ETF)
    - Converts daily prices to a weekly time series
    - Uses Friday close ("W-FRI") to match COT report cadence
    - Returns a clean DataFrame ready to merge with COT features

    Parameters
    ----------
    start : str, default "2026-01-10"
        Start date for price history (YYYY-MM-DD).
        Should be earlier than the first COT date you intend to analyze.

    Returns
    -------
    pd.DataFrame
        Weekly NASDAQ price data with columns:
        - date  : pd.Timestamp (Friday close)
        - price : float (weekly closing price)

    Notes
    -----
    - QQQ is used as a liquid and widely accepted NASDAQ-100 proxy
    - Weekly resampling is mandatory to avoid misalignment with COT data
    - Price data is contextual, not a signal generator
    """
    price = yf.download("QQQ", start=start, progress=True)[["Close"]]
    price = price.rename(columns={"Close": "price"})
    price.index = pd.to_datetime(price.index)

    weekly = (
        price
        .resample("W-FRI")
        .last()
        .reset_index()
        .rename(columns={"index": "date"})
    )

    return weekly



import time
import random
from datetime import datetime, timedelta
import pandas as pd

import yfinance as yf
import requests
from sqlalchemy import create_engine, text

# -----------------------------
# Data sources
# -----------------------------
def fetch_yfinance_daily(symbol: str, start: str) -> pd.DataFrame:
    df = yf.download(symbol, start=start, progress=False, auto_adjust=False)
    if df is None or df.empty:
        return pd.DataFrame()
    df = df.reset_index()
    # yfinance columns: Date, Open, High, Low, Close, Adj Close, Volume
    df = df.rename(columns={
        "Date": "date",
        "Close": "close",
        "Adj Close": "adj_close",
        "Volume": "volume",
    })
    df["date"] = pd.to_datetime(df["date"]).dt.date
    keep = ["date", "close", "adj_close", "volume"]
    return df[keep].copy()


def fetch_stooq_daily(symbol: str, start: str) -> pd.DataFrame:
    """
    Stooq provides CSV daily history. For QQQ it's usually 'qqq.us'.
    Returns a dataframe with date/close/volume and optional adj_close if available.
    """
    stooq_symbol = "qqq.us" if symbol.upper() == "QQQ" else f"{symbol.lower()}.us"
    url = f"https://stooq.com/q/d/l/?s={stooq_symbol}&i=d"
    r = requests.get(url, timeout=20)
    r.raise_for_status()

    df = pd.read_csv(pd.compat.StringIO(r.text))
    if df.empty:
        return pd.DataFrame()

    # Stooq columns typically: Date, Open, High, Low, Close, Volume
    df = df.rename(columns={
        "Date": "date",
        "Close": "close",
        "Volume": "volume",
    })
    df["date"] = pd.to_datetime(df["date"]).dt.date

    # incremental filter
    start_date = pd.to_datetime(start).date()
    df = df[df["date"] >= start_date].copy()

    # no adj_close from stooq in many cases; keep it as None
    df["adj_close"] = None
    keep = ["date", "close", "adj_close", "volume"]
    return df[keep].copy()


# -----------------------------
# Retry wrapper with backoff
# -----------------------------
def with_retries(fn, *, attempts: int = 5, base_sleep: float = 1.0, jitter: float = 0.4):
    last_err = None
    for i in range(attempts):
        try:
            return fn()
        except Exception as e:
            last_err = e
            sleep_s = base_sleep * (2 ** i) + random.random() * jitter
            time.sleep(sleep_s)
    raise last_err


# -----------------------------
# MySQL helpers
# -----------------------------
def get_last_date(engine, table: str, symbol: str) -> pd.Timestamp | None:
    q = text(f"SELECT MAX(date) AS last_date FROM {table} WHERE symbol = :symbol")
    with engine.connect() as conn:
        row = conn.execute(q, {"symbol": symbol}).mappings().first()
    if not row or row["last_date"] is None:
        return None
    return pd.to_datetime(row["last_date"])


def upsert_prices_mysql(engine, table: str, symbol: str, df: pd.DataFrame, source: str) -> int:
    if df.empty:
        return 0

    out = df.copy()
    out["symbol"] = symbol
    out["source"] = source

    # Build a multi-row INSERT ... ON DUPLICATE KEY UPDATE
    cols = ["symbol", "date", "close", "adj_close", "volume", "source"]
    values = [tuple(out[c].iloc[i] for c in cols) for i in range(len(out))]

    placeholders = ", ".join(["(%s,%s,%s,%s,%s,%s)"] * len(values))
    sql = f"""
        INSERT INTO {table} ({",".join(cols)})
        VALUES {placeholders}
        ON DUPLICATE KEY UPDATE
            close=VALUES(close),
            adj_close=VALUES(adj_close),
            volume=VALUES(volume),
            source=VALUES(source),
            updated_at=CURRENT_TIMESTAMP
    """

    flat = []
    for v in values:
        flat.extend(v)

    with engine.begin() as conn:
        conn.exec_driver_sql(sql, flat)

    return len(out)


# -----------------------------
# Main sync function
# -----------------------------
def sync_nasdaq_proxy_to_mysql(
    mysql_url: str,
    symbol: str = "QQQ",
    table: str = "nasdaq_qqq_daily",
    initial_start: str = "2000-01-01",
    overlap_days: int = 5,
) -> int:
    """
    Incrementally sync daily QQQ data into MySQL with retries and fallback source.

    - Reads last stored date
    - Pulls from (last_date - overlap_days) to today to catch revisions/missed days
    - Uses yfinance first; if it fails/empty, falls back to stooq
    """
    engine = create_engine(mysql_url, pool_pre_ping=True)

    last_dt = get_last_date(engine, table, symbol)
    if last_dt is None:
        start = initial_start
    else:
        start = (last_dt - pd.Timedelta(days=overlap_days)).strftime("%Y-%m-%d")

    # Try yfinance with retries
    def _try_yf():
        return fetch_yfinance_daily(symbol, start=start)

    df = pd.DataFrame()
    source = None
    try:
        df = with_retries(_try_yf, attempts=5, base_sleep=1.2)
        if not df.empty:
            source = "yfinance"
    except Exception:
        pass

    # Fallback to stooq if needed
    if df.empty:
        def _try_stooq():
            return fetch_stooq_daily(symbol, start=start)
        df = with_retries(_try_stooq, attempts=5, base_sleep=1.2)
        source = "stooq"

    # Keep only <= today (defensive)
    today = datetime.utcnow().date()
    df = df[df["date"] <= today].copy()

    # Upsert
    return upsert_prices_mysql(engine, table, symbol, df, source=source)


# -----------------------------
# Weekly series helper (from DB)
# -----------------------------
def get_weekly_from_mysql(mysql_url: str, table: str = "nasdaq_qqq_daily", symbol: str = "QQQ") -> pd.DataFrame:
    engine = create_engine(mysql_url, pool_pre_ping=True)
    q = text(f"SELECT date, close FROM {table} WHERE symbol = :symbol ORDER BY date ASC")
    df = pd.read_sql(q, engine, params={"symbol": symbol})
    df["date"] = pd.to_datetime(df["date"])
    df = df.set_index("date")[["close"]].rename(columns={"close": "price"})
    weekly = df.resample("W-FRI").last().reset_index()
    weekly = weekly.rename(columns={"date": "date"})
    return weekly


#CREATE TABLE IF NOT EXISTS nasdaq_qqq_daily (
#  date DATE NOT NULL,
#  symbol VARCHAR(16) NOT NULL,
#  close DOUBLE NULL,
#  adj_close DOUBLE NULL,
#  volume BIGINT NULL,
#  source VARCHAR(32) NULL,
#  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
#  PRIMARY KEY (symbol, date)
#);

# Example MySQL URL (choose driver you have installed)
# pip install sqlalchemy pymysql
MYSQL_URL = "mysql+pymysql://user:password@127.0.0.1:3306/yourdb?charset=utf8mb4"

rows = sync_nasdaq_proxy_to_mysql(
    mysql_url=MYSQL_URL,
    symbol="QQQ",
    table="nasdaq_qqq_daily",
    initial_start="2010-01-01",
)

print("Upserted rows:", rows)

weekly = get_weekly_from_mysql(MYSQL_URL)
print(weekly.tail())
