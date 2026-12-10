"""Case #004: $10,000 in SPY from November 1993, four ways.
Buy and hold / golden cross (50/200) / 200-day rule / 10-month rule.
Same fills and costs as gc_backtest.py (next open, 0.2% round trip), and cash earns the
13-week T-bill rate while out of the market (the fair version).
Also: the 1987 crash on the S&P 500 index.
Writes spy93_tbill_results.json."""
import json, pickle
from pathlib import Path
import numpy as np, pandas as pd
from gc_backtest import COST, maxdd, DATA
from ma200_backtest import daily_rule, monthly_rule

HERE = Path(__file__).parent

# S&P 500 (SPY) since Nov 1993, cash earns the T-bill rate while out
spy = pickle.load(open(DATA / "extra.pkl", "rb"))["SPY93"]
irx = pickle.load(open(DATA / "irx.pkl", "rb"))
rf = (irx.reindex(spy.index).ffill() / 100 / 252).fillna(0).values
S = 210
df = spy.iloc[S:]; r = rf[S:]
def sim(pos):
    o, c = df["Open"].values, df["Close"].values; n = len(df); v = 1.0; eq = np.ones(n); held = False; base = 1.0; entry = 1.0
    for i in range(1, n):
        want = bool(pos[i - 1])
        if want and not held: held = True; entry = o[i] * (1 + COST / 2); base = v
        elif not want and held: v = base * o[i] * (1 - COST / 2) / entry; held = False
        if not held: v *= 1 + r[i]
        eq[i] = base * c[i] / entry if held else v
    return eq
gcpos = (spy["Close"].rolling(50).mean() > spy["Close"].rolling(200).mean()).values
pos = {"d200": np.array(daily_rule(spy), bool)[S:], "gc": gcpos[S:], "m10": np.array(monthly_rule(spy), bool)[S:]}
eqs = {k: sim(p) for k, p in pos.items()}
bh = df["Close"].values / df["Open"].values[1]; bh[0] = 1
wk = np.arange(1, len(df), 5)  # weekly points
race = {"dates": [str(df.index[i].date()) for i in wk], "bh": [round(10000 * bh[i]) for i in wk]}
for k in eqs: race[k] = [round(10000 * eqs[k][i]) for i in wk]
for k in pos: race[k + "In"] = [int(pos[k][i - 1]) for i in wk]
race["final"] = {"bh": round(10000 * bh[-1]), **{k: round(10000 * eqs[k][-1]) for k in eqs}}
race["dd"] = {"bh": maxdd(bh[1:]), **{k: maxdd(eqs[k][1:]) for k in eqs}}


res = {"final_usd": race["final"], "max_drawdown": race["dd"],
       "entries_200day": int(sum(1 for i in range(1, len(pos["d200"])) if pos["d200"][i] and not pos["d200"][i - 1])),
       "start": str(df.index[1].date()), "end": str(df.index[-1].date())}
g = pickle.load(open(DATA / "gspc.pkl", "rb"))
c = g["Close"]; s200 = c.rolling(200).mean(); s50 = c.rolling(50).mean()
w = c["1987-09-01":"1987-12-31"]
below = [str(d.date()) for d in w.index if c[d] < s200[d]]
dc = [str(d.date()) for d in w.index if s50[d] < s200[d] and s50.shift(1)[d] >= s200.shift(1)[d]]
res["1987"] = {"first_close_below_200day": below[0] if below else None, "death_cross": dc[0] if dc else None,
               "oct19_change": round(float(c["1987-10-19"] / c["1987-10-16"] - 1), 4)}
(HERE / "spy93_tbill_results.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
print(json.dumps(res, indent=1))
