"""Daily open/high/low/close from Yahoo Finance's chart endpoint, 2009 on, one warm-up year (crypto from its first day there)."""
import json, time, urllib.parse, urllib.request
from pathlib import Path
import pandas as pd
D = Path(__file__).parent / "data"; D.mkdir(exist_ok=True)
import sys
T = ["SPY", "QQQ", "IWM", "AAPL", "MSFT", "AMZN", "CLF", "^N225", "^GDAXI"] if "old" in sys.argv else ["SPY", "QQQ", "IWM", "AAPL", "MSFT", "AMZN", "NVDA", "TSLA", "META", "CLF", "GLD", "SLV", "TLT", "BTC-USD", "ETH-USD", "^N225", "^GDAXI", "EURUSD=X", "GBPUSD=X", "USDJPY=X"]
P = (946684800, 1262304000) if "old" in sys.argv else (1230768000, 1767225600); D = D / 'old' if 'old' in sys.argv else D; D.mkdir(exist_ok=True)      # old = 2000 to 2009
for t in T:
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(t)}?period1={P[0]}&period2={P[1]}&interval=1d"
    for k in range(6):
        try: r = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read())["chart"]["result"][0]; break
        except Exception as e: err = e; time.sleep(2)
    else: raise err
    q = r["indicators"]["quote"][0]; a = r["indicators"].get("adjclose", [{}])[0].get("adjclose", q["close"])
    x = pd.DataFrame({k: q[k] for k in ("open", "high", "low", "close")} | {"adj": a}, index=pd.to_datetime(pd.Series(r["timestamp"]) + r["meta"].get("gmtoffset", 0), unit="s").dt.normalize()).dropna(); f = x.adj / x.close
    for k in ("open", "high", "low", "close"): x[k] *= f            # dividends and splits included
    x = x[~x.index.duplicated()]; x.index.name = "date"; x.drop(columns="adj").to_csv(D / (t.strip("^").replace("=X", "") + ".csv")); print(t, len(x), x.index[0].date(), x.index[-1].date(), flush=True)
