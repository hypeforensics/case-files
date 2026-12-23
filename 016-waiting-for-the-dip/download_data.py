"""Daily closes from Yahoo Finance's chart endpoint, and Shiller's monthly S&P data with dividends and CPI (datahub mirror)."""
import json, time, urllib.parse, urllib.request
from pathlib import Path
import pandas as pd
D = Path(__file__).parent / "data"; D.mkdir(exist_ok=True)
def get(u):
    for k in range(6):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read()
        except Exception as e: err = e; time.sleep(2)
    raise err
for name, t in {"sp500": "^GSPC", "sp500_tr": "^SP500TR", "nasdaq": "^IXIC", "nikkei": "^N225", "btc": "BTC-USD"}.items():
    r = json.loads(get(f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(t)}?period1=-1400000000&period2={int(time.time())}&interval=1d"))["chart"]["result"][0]
    x = pd.Series(r["indicators"]["quote"][0]["close"], index=pd.to_datetime(pd.Series(r["timestamp"]) + r["meta"].get("gmtoffset", 0), unit="s").dt.normalize(), name="close").dropna(); x = x[~x.index.duplicated()]; x.index.name = "date"
    x.to_csv(D / f"{name}.csv"); print(name, len(x), x.index[0].date(), x.index[-1].date(), round(x.iloc[-1], 2), flush=True)
(D / "shiller.csv").write_bytes(get("https://raw.githubusercontent.com/datasets/s-and-p-500/main/data/data.csv"))
