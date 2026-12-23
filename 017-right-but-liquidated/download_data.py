"""1-minute BTCUSDT perpetual futures candles from Binance's public archive (data.binance.vision), January 2020 to November 2026, packed into one file."""
import io, time, urllib.request, zipfile
from pathlib import Path
import numpy as np, pandas as pd
D = Path(__file__).parent / "data"; D.mkdir(exist_ok=True); P = []
for m in pd.period_range("2020-01", "2026-11", freq="M"):
    u = f"https://data.binance.vision/data/futures/um/monthly/klines/BTCUSDT/1m/BTCUSDT-1m-{m}.zip"
    for k in range(5):
        try: b = urllib.request.urlopen(u, timeout=60).read(); break
        except Exception as e: err = e; time.sleep(2)
    else: print("missing", m, err); continue
    z = zipfile.ZipFile(io.BytesIO(b)); x = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0, 1, 2, 3, 4], low_memory=False); x = x[pd.to_numeric(x[0], errors="coerce").notna()].astype(float); P.append(x.values); print(m, len(x), flush=True)
a = np.concatenate(P); a = a[np.argsort(a[:, 0])]; np.savez_compressed(D / "btc_1m.npz", t=a[:, 0].astype(np.int64), o=a[:, 1], h=a[:, 2], l=a[:, 3], c=a[:, 4]); print(len(a))
