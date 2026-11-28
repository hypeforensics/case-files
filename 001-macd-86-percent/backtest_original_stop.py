"""Case #001, faithful variant: the stop goes just below the 200 EMA, exactly as the original video says.

Everything else is identical to backtest.py (entries, 1.5R target, 0.2% cost, next-candle entry).
Stop: 0.1% below the 200 EMA for longs, 0.1% above it for shorts.
Output: results_original_stop.json next to this file.
"""
import json
from pathlib import Path

import numpy as np

import backtest as B

BUFFER = 0.001


def backtest_ema_stop(df, rr=1.5):
    c = df["Close"]
    macd = B.ema(c, 12) - B.ema(c, 26)
    sig = B.ema(macd, 9)
    e200 = B.ema(c, 200)
    up = (macd > sig) & (macd.shift(1) <= sig.shift(1))
    dn = (macd < sig) & (macd.shift(1) >= sig.shift(1))
    ls = (up & (macd < 0) & (sig < 0) & (c > e200)).values
    ss = (dn & (macd > 0) & (sig > 0) & (c < e200)).values
    o, h, l, e = df["Open"].values, df["High"].values, df["Low"].values, e200.values
    trades, i, n = [], 200, len(df)
    while i < n - 1:
        side = 1 if ls[i] else (-1 if ss[i] else 0)
        if not side:
            i += 1
            continue
        entry = o[i + 1]
        stop = e[i] * (1 - BUFFER) if side == 1 else e[i] * (1 + BUFFER)
        risk = (entry - stop) * side
        if risk <= 0:
            i += 1
            continue
        target = entry + side * rr * risk
        exit_px, j = None, i + 1
        while j < n:
            if (l[j] <= stop) if side == 1 else (h[j] >= stop):
                exit_px = stop
                break
            if (h[j] >= target) if side == 1 else (l[j] <= target):
                exit_px = target
                break
            j += 1
        if exit_px is None:
            break
        net = side * (exit_px - entry) / entry - B.COST
        trades.append({"d": str(df.index[i + 1].date()), "side": side, "ret": net, "r": net * entry / risk, "win": net > 0})
        i = j + 1
    return trades


def main():
    res, everything = [], []
    for tk, name in B.ASSETS.items():
        df = B.load(tk)
        tr = backtest_ema_stop(df)
        st = B.stats(tr, df)
        if not st:
            continue
        st.update(ticker=tk, name=name)
        res.append(st)
        everything += tr
        print(f"{name:20s} trades={st['trades']:3d} win={st['winRate']:.0%} avgR={st['avgR']:+.2f}")
    w = np.array([t["win"] for t in everything])
    r = np.array([t["r"] for t in everything])
    total = {"trades": len(everything), "winRate": float(w.mean()), "avgR": float(r.mean()),
             "assetsAbove86": int(sum(a["winRate"] >= 0.86 for a in res))}
    print(total)
    (Path(__file__).parent / "results_original_stop.json").write_text(json.dumps({"assets": res, "total": total}, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
