"""Checks 1-4 on Bitcoin -> results.json. Run download_data.py first."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from engine import backtest, supertrend
from markets import run

HERE = Path(__file__).parent
q = json.loads((HERE / "data/raw_BTC-USD.json").read_text())["chart"]["result"][0]
d = pd.DataFrame({k.capitalize(): q["indicators"]["quote"][0][k] for k in ["open", "high", "low", "close"]},
                 index=pd.to_datetime(q["timestamp"], unit="s").normalize()).dropna()
d = d[d.index <= "2025-12-31"]
t = supertrend(d)


def from_red(d):
    """DeepSeek's assumption: the trend is red on day one, no warm-up."""
    x = d.copy()
    h, l, c = x.High.values, x.Low.values, x.Close.values
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(abs(h - pc), abs(l - pc)))
    atr = pd.Series(tr).ewm(alpha=0.1, adjust=False).mean().values
    up, lo = (h + l) / 2 + 3 * atr, (h + l) / 2 - 3 * atr
    s = np.full(len(d), -1)
    for i in range(1, len(d)):
        if not (up[i] < up[i - 1] or c[i - 1] > up[i - 1]): up[i] = up[i - 1]
        if not (lo[i] > lo[i - 1] or c[i - 1] < lo[i - 1]): lo[i] = lo[i - 1]
        s[i] = (1 if c[i] > up[i] else -1) if s[i - 1] == -1 else (-1 if c[i] < lo[i] else 1)
    return s


hold = d.Close.iloc[-1] / d.Close.iloc[0]
res = {"gemini_and_glm_next_open_no_fee": backtest(d, t),
       "check1_deepseek_starts_red_same_close": backtest(d, from_red(d), fill="same_close"),
       "check1_deepseek_line56_changed": backtest(d, t, fill="same_close"),
       "check3_fee_0.1pct_per_side": backtest(d, t, cost=0.001),
       "check3_fee_0.25pct_per_side": backtest(d, t, cost=0.0025),
       "check4_buy_and_hold_pct": round((hold - 1) * 100, 2),
       "check4_buy_and_hold_with_fee_pct": round((hold * 0.999 ** 2 - 1) * 100, 2)}
# year by year, 0.10% fee per side (data to 2025-12-30, same window as markets.py)
y = d[d.index <= "2025-12-30"]
eq, bh, *_ = run(y, supertrend(y), 0.001)
eq, bh, years, a, b = pd.Series(eq, y.index), pd.Series(bh, y.index), {}, 10_000.0, 10_000.0
for k in range(2018, 2026):
    e, h = eq[eq.index.year == k].iloc[-1], bh[bh.index.year == k].iloc[-1]
    years[str(k)] = {"strategy": round((e / a - 1) * 100, 2), "buy_hold": round((h / b - 1) * 100, 2)}
    a, b = e, h
res["years_with_0.1pct_fee"] = years
res = json.loads(json.dumps(res, default=float))
(HERE / "results.json").write_text(json.dumps(res, indent=2))
print(json.dumps(res, indent=2))
