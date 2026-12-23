"""Daily open, close and adjusted close from Yahoo Finance's chart endpoint."""
import json, time, urllib.parse, urllib.request
from pathlib import Path
import pandas as pd
D = Path(__file__).parent / "data"; D.mkdir(exist_ok=True)
def get(u):
    for k in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read()
        except Exception as e: err = e; time.sleep(5)
    raise err
for t in ("SPY", "QQQ", "IWM", "DIA", "EFA", "GLD", "TLT", "AAPL", "MSFT", "NVDA", "TSLA", "GME"):
    r = json.loads(get(f"https://query1.finance.yahoo.com/v8/finance/chart/{t}?period1=0&period2=1798000000&interval=1d"))["chart"]["result"][0]; q = r["indicators"]["quote"][0]
    x = pd.DataFrame(dict(open=q["open"], close=q["close"], adj=r["indicators"]["adjclose"][0]["adjclose"]), index=pd.to_datetime(pd.Series(r["timestamp"]) + r["meta"].get("gmtoffset", 0), unit="s").dt.normalize()).dropna(); x = x[~x.index.duplicated()][:"2026-12-22"]; x.index.name = "date"
    x.to_csv(D / f"{t}.csv"); print(t, len(x), x.index[0].date(), x.index[-1].date(), flush=True); time.sleep(1)
