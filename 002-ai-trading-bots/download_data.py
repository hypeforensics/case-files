"""Downloads the data used in Case #002 into ./data (not included in the repo).

1. BTCUSDT spot 5-minute candles, Jan 2020 - Oct 2026, from Binance's free public archive (data.binance.vision)
   -> data/btc5m/BTCUSDT-5m-YYYY-MM.zip   (used by mrc_backtest.py)
2. Daily adjusted closes for ~1,500 US stocks (S&P 500 + 400 + 600 members in universe.json) plus a few ETFs,
   2015 - Nov 2026, from Yahoo Finance (yfinance)
   -> data/stocks_close.pkl                 (used by claude_month_sim.py, blind_packets.py, blind_eval.py)

Yahoo occasionally revises history, so stock numbers can move slightly between downloads.
"""
import json, time, urllib.request, warnings
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE / "data"


def btc():
    out = DATA / "btc5m"; out.mkdir(parents=True, exist_ok=True)
    for y in range(2020, 2027):
        for m in range(1, 13):
            if (y, m) > (2026, 10):
                return
            name = f"BTCUSDT-5m-{y}-{m:02d}.zip"
            if (out / name).exists():
                continue
            url = f"https://data.binance.vision/data/spot/monthly/klines/BTCUSDT/5m/{name}"
            for k in range(5):
                try:
                    urllib.request.urlretrieve(url, out / name); print("ok", name); break
                except Exception as e:
                    print("retry", name, e); time.sleep(3)


def stocks():
    import pandas as pd, yfinance as yf
    warnings.filterwarnings("ignore")
    u = json.load(open(HERE / "universe.json"))
    tick = sorted({x["t"] for k in u for x in u[k]} | {"OSCR", "NBIS", "NOW", "HIMS", "MP", "NOK", "SPY", "QQQ", "IWM"})
    parts = []
    for i in range(0, len(tick), 100):
        chunk = tick[i:i + 100]
        for k in range(5):
            try:
                d = yf.download(chunk, start="2015-01-01", end="2026-11-27", interval="1d", progress=False, auto_adjust=True, threads=True)["Close"]
                if len(d):
                    break
            except Exception as e:
                print("retry", e); time.sleep(5)
        parts.append(d); print(i + len(chunk), "/", len(tick))
    px = pd.concat(parts, axis=1)
    px = px.loc[:, ~px.columns.duplicated()]
    DATA.mkdir(exist_ok=True)
    px.to_pickle(DATA / "stocks_close.pkl")
    print("stocks", px.shape)


if __name__ == "__main__":
    btc()
    stocks()
