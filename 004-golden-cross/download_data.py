"""Downloads daily OHLC data for Case #004:
  ./data/daily.pkl  the 20 markets, 2010 - Nov 2026
  ./data/extra.pkl  SPY since 1993 (plus the #003 extras)
  ./data/irx.pkl    13-week T-bill yield (^IRX), interest on cash while out of the market
  ./data/gspc.pkl   S&P 500 index since 1950 (the 1987 crash)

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

    extra = {}
    for key, tk, start, end in [("C", "C", "2000-01-01", END), ("AIG", "AIG", "2000-01-01", END),
                                ("QQQ99", "QQQ", "1999-03-01", "2009-12-31"), ("SPY93", "SPY", "1993-01-01", END)]:
        df = yf.download(tk, start=start, end=end, interval="1d", progress=False, auto_adjust=True)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        df = df[["Open", "High", "Low", "Close"]].dropna()
        extra[key] = df[(df > 0).all(axis=1)]
        print(f"{key:18s} {len(extra[key]):5d} bars  {extra[key].index[0].date()} -> {extra[key].index[-1].date()}", file=sys.stderr)
    with open(HERE / "data" / "extra.pkl", "wb") as f:
        pickle.dump(extra, f)

    irx = yf.download("^IRX", start="1993-01-01", end=END, interval="1d", progress=False, auto_adjust=True)
    if isinstance(irx.columns, pd.MultiIndex):
        irx.columns = irx.columns.get_level_values(0)
    with open(HERE / "data" / "irx.pkl", "wb") as f:
        pickle.dump(irx["Close"].dropna(), f)
    gspc = yf.download("^GSPC", start="1950-01-01", end=END, interval="1d", progress=False, auto_adjust=True)
    if isinstance(gspc.columns, pd.MultiIndex):
        gspc.columns = gspc.columns.get_level_values(0)
    with open(HERE / "data" / "gspc.pkl", "wb") as f:
        pickle.dump(gspc.dropna(), f)


if __name__ == "__main__":
    main()
