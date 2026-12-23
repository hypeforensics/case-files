"""Hourly BTC/USDT candles from Binance's public market-data endpoint (UTC)."""
import json, time, urllib.request
from pathlib import Path
import pandas as pd
D = Path(__file__).parent / "data"; D.mkdir(exist_ok=True); out = []; t = 1502942400000
while True:
    u = f"https://data-api.binance.vision/api/v3/klines?symbol=BTCUSDT&interval=1h&startTime={t}&limit=1000"
    for k in range(6):
        try: r = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read()); break
        except Exception as e: err = e; time.sleep(2)
    else: raise err
    if not r: break
    out += [(q[0], float(q[1]), float(q[2]), float(q[3]), float(q[4])) for q in r]; t = r[-1][0] + 3600000
    if len(r) < 1000: break
x = pd.DataFrame(out, columns=["t", "o", "h", "l", "c"]); x["t"] = pd.to_datetime(x.t, unit="ms"); x = x.iloc[:-1]; x.to_csv(D / "btc_1h.csv", index=False); print(len(x), x.t.iloc[0], x.t.iloc[-1], "missing hours", int((x.t.iloc[-1] - x.t.iloc[0]).total_seconds() / 3600 + 1 - len(x)))
