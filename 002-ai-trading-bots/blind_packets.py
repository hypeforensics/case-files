"""Builds one blind decision packet per test month for the Claude stock-picking agents.

Two kinds:
- 'live': Jul-Oct 2026, after the model's knowledge cutoff (June 2026). Real tickers, data only up to the month start.
- 'anon': 20 months from 2016-2025. Tickers replaced by random IDs, no dates, prices normalised. Memory can't help.

Each packet lists the "sold-off" candidates (>= 20% below 3-month high, price >= $5), like the original video's screen,
with only information available at the month start. The answer key (real tickers, outcomes) is stored separately.
"""
import json, math, random
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).parent
OUT = HERE / "blind"; OUT.mkdir(exist_ok=True)
KEY = HERE / "blind_key"; KEY.mkdir(exist_ok=True)

px = pd.read_pickle(HERE / "data" / "stocks_close.pkl").dropna(axis=1, how="all")
uni = json.load(open(HERE / "universe.json"))
sector = {x["t"]: x["s"] for k in uni for x in uni[k]}
members = sorted(set(sector) & set(px.columns))
rets = np.log(px).diff()
vol = rets.rolling(60).std() * math.sqrt(252)
hi63 = px.rolling(63).max()
ma200 = px.rolling(200).mean()
spy = px["SPY"]

LIVE = ["2026-07", "2026-08", "2026-09", "2026-10"]
rnd = random.Random(2026)
pool = [f"{y}-{m:02d}" for y in range(2016, 2026) for m in range(1, 13)]
must = ["2020-03", "2022-06", "2018-12", "2020-11", "2023-11"]  # crashes and rallies on purpose
ANON = sorted(set(must + rnd.sample([p for p in pool if p not in must], 15)))


def first_day(ym):
    return px.loc[ym].index[0]


def ret(series_or_df, a, days):
    i = px.index.get_loc(a)
    return series_or_df.iloc[i] / series_or_df.iloc[max(0, i - days)] - 1


def packet(ym, anon):
    a = first_day(ym)
    i = px.index.get_loc(a)
    prev = px.index[i - 1]  # decide on the PREVIOUS close: nothing from the month itself
    elig = [t for t in members if pd.notna(px.at[prev, t]) and px.at[prev, t] >= 5 and pd.notna(hi63.at[prev, t])
            and px.at[prev, t] <= 0.8 * hi63.at[prev, t] and pd.notna(vol.at[prev, t]) and pd.notna(ma200.at[prev, t])]
    rows = []
    for t in elig:
        p = px[t]
        rows.append({
            "ticker": t, "sector": sector.get(t, ""),
            "ret1m": round(float(ret(p, prev, 21)) * 100, 1), "ret3m": round(float(ret(p, prev, 63)) * 100, 1),
            "ret6m": round(float(ret(p, prev, 126)) * 100, 1), "ret12m": round(float(ret(p, prev, 252)) * 100, 1),
            "offHigh3m": round(float(p.at[prev] / hi63.at[prev, t] - 1) * 100, 1),
            "vol60d": round(float(vol.at[prev, t]) * 100, 0),
            "vs200dma": round(float(p.at[prev] / ma200.at[prev, t] - 1) * 100, 1),
        })
    rnd.shuffle(rows)
    mkt = {"sp500_ret1m": round(float(ret(spy, prev, 21)) * 100, 1), "sp500_ret3m": round(float(ret(spy, prev, 63)) * 100, 1),
           "sp500_ret12m": round(float(ret(spy, prev, 252)) * 100, 1),
           "sp500_vs200dma": round(float(spy.at[prev] / spy.rolling(200).mean().at[prev] - 1) * 100, 1),
           "sp500_vol60d": round(float(vol.at[prev, "SPY"]) * 100, 0)}
    key = {}
    if anon:
        for n, r in enumerate(rows, 1):
            key[f"S{n:03d}"] = r["ticker"]; r["ticker"] = f"S{n:03d}"
    else:
        key = {r["ticker"]: r["ticker"] for r in rows}
    pid = f"{'live' if not anon else 'anon'}_{ym}" if not anon else f"anon_{len(list(OUT.glob('anon_*')))+1:02d}"
    header = {"packet": pid, "month": ym if not anon else "hidden", "decisionDate": str(prev.date()) if not anon else "hidden",
              "market": mkt, "candidates": len(rows)}
    lines = ["ID,sector,ret1m%,ret3m%,ret6m%,ret12m%,offHigh3m%,vol60d%,vs200dma%"]
    lines += [f"{r['ticker']},{r['sector']},{r['ret1m']},{r['ret3m']},{r['ret6m']},{r['ret12m']},{r['offHigh3m']},{r['vol60d']},{r['vs200dma']}" for r in rows]
    (OUT / f"{pid}.txt").write_text(json.dumps(header) + "\n" + "\n".join(lines), encoding="utf-8")
    (KEY / f"{pid}.json").write_text(json.dumps({"month": ym, "start": str(a.date()), "prev": str(prev.date()), "map": key}), encoding="utf-8")
    return pid, len(rows)


for f in list(OUT.glob("*")) + list(KEY.glob("*")):
    f.unlink()
for ym in LIVE:
    print(packet(ym, anon=False))
for ym in ANON:
    print(packet(ym, anon=True))
