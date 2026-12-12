"""Downloads daily OHLC data for Case #005:
  ./data/daily.pkl  the 20 markets, 2010 - Nov 2026

Source: Yahoo Finance via yfinance (split/dividend adjusted). Yahoo occasionally revises history,
so numbers can move slightly between downloads.
"""
import pickle, sys, warnings
from pathlib import Path
import pandas as pd
import yfinance as yf

warnings.filterwarnings("ignore")
HERE = Path(__file__).parent
START, END = "2010-01-01", "2026-12-01"

ASSETS = {
    "SPY": "S&P 500 (SPY)", "QQQ": "Nasdaq 100 (QQQ)", "AAPL": "Apple", "MSFT": "Microsoft",
    "AMZN": "Amazon", "NVDA": "Nvidia", "TSLA": "Tesla", "GOOGL": "Google", "META": "Meta",
    "JPM": "JPMorgan", "GLD": "Gold (GLD)", "BTC-USD": "Bitcoin", "ETH-USD": "Ethereum",
    "EURUSD=X": "EUR/USD", "XU100.IS": "BIST 100", "THYAO.IS": "Turkish Airlines", "ASELS.IS": "Aselsan",
    "GARAN.IS": "Garanti BBVA", "^GDAXI": "DAX", "USO": "Oil (USO)",
}


def main():
    out = {}
    for tk, name in ASSETS.items():
        df = yf.download(tk, start=START, end=END, interval="1d", progress=False, auto_adjust=True)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        df = df[["Open", "High", "Low", "Close"]].dropna()
        df = df[(df > 0).all(axis=1)]
        print(f"{name:18s} {len(df):5d} bars  {df.index[0].date()} -> {df.index[-1].date()}", file=sys.stderr)
        out[tk] = {"name": name, "df": df}
    (HERE / "data").mkdir(exist_ok=True)
    with open(HERE / "data" / "daily.pkl", "wb") as f:
        pickle.dump(out, f)



if __name__ == "__main__":
    main()
