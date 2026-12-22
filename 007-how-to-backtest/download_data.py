"""Downloads daily candles from Yahoo Finance into data/ (needed by checks.py and markets.py)."""
import json, time, urllib.request
from pathlib import Path
from urllib.parse import quote

T = ["BTC-USD", "ETH-USD", "SPY", "QQQ", "IWM", "GLD", "SLV", "TLT", "AAPL", "MSFT", "NVDA", "TSLA", "AMZN", "META",
     "EURUSD=X", "GBPUSD=X", "USDJPY=X", "CL=F", "^GDAXI", "^N225"]
OUT = Path(__file__).parent / "data"
OUT.mkdir(exist_ok=True)
for t in T:
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(t)}?period1=1514764800&period2=1767225600&interval=1d"
    raw = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read()
    n = len(json.loads(raw)["chart"]["result"][0]["timestamp"])
    (OUT / f"raw_{t.replace('=', '').replace('^', '')}.json").write_bytes(raw)
    print(t, n, "candles")
    time.sleep(1)
