"""Supertrend backtest used to check the AI scripts. Import only; run checks.py."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent


def load(path, end=None):
    d = pd.read_csv(path, index_col=0, parse_dates=True)
    return d[d.index <= end] if end else d


def supertrend(d, period=10, mult=3.0):
    h, l, c = d.High.values, d.Low.values, d.Close.values
    pc = np.r_[np.nan, c[:-1]]
    tr = np.nanmax(np.c_[h - l, np.abs(h - pc), np.abs(l - pc)], axis=1)
    atr = pd.Series(tr).ewm(alpha=1 / period, adjust=False).mean().values
    hl2 = (h + l) / 2
    bu, bl = hl2 + mult * atr, hl2 - mult * atr
    fu, fl = np.zeros(len(d)), np.zeros(len(d))
    t = np.ones(len(d), dtype=int)
    for i in range(1, len(d)):
        fu[i] = bu[i] if (bu[i] < fu[i - 1] or c[i - 1] > fu[i - 1]) else fu[i - 1]
        fl[i] = bl[i] if (bl[i] > fl[i - 1] or c[i - 1] < fl[i - 1]) else fl[i - 1]
        if t[i - 1] == 1:
            t[i] = -1 if c[i] < fl[i] else 1
        else:
            t[i] = 1 if c[i] > fu[i] else -1
    return t


def backtest(d, t, fill="next_open", cost=0.0, start=10_000.0):
    """fill: next_open (realistic) | same_close (the signal candle's own close). cost: rate per side."""
    o, c = d.Open.values, d.Close.values
    cash, units, inpos, entry_val = start, 0.0, False, 0.0
    trades = []
    n = len(d)
    for i in range(1, n - 1):
        px = o[i + 1] if fill == "next_open" else c[i]
        if t[i - 1] == -1 and t[i] == 1 and not inpos:
            entry_val = cash
            units = cash * (1 - cost) / px
            cash, inpos = 0.0, True
        elif t[i - 1] == 1 and t[i] == -1 and inpos:
            cash = units * px * (1 - cost)
            trades.append(cash - entry_val)
            units, inpos = 0.0, False
    if inpos:
        cash = units * c[-1] * (1 - cost)
        trades.append(cash - entry_val)
    wins = sum(1 for x in trades if x > 0)
    return {"final": round(cash, 2), "ret_pct": round((cash / start - 1) * 100, 2),
            "trades": len(trades), "wins": wins, "win_rate_pct": round(wins / len(trades) * 100, 2) if trades else 0.0}


def buy_hold(d, cost=0.0, start=10_000.0):
    fin = start * (1 - cost) * d.Close.iloc[-1] / d.Open.iloc[1] * (1 - cost)
    return {"final": round(fin, 2), "ret_pct": round((fin / start - 1) * 100, 2)}
