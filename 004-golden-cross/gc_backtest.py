"""Case #004 - "Golden cross: buy when the 50-day average crosses above the 200-day, sell on the death cross."

Rules (daily candles, long only, no leverage, no stop):
  SMA : simple 50/200 moving averages (the textbook version)
  EMA : exponential 50/200 (a common variant)
Signal on the close, filled at the NEXT day's open. Cost 0.2% round trip.
Out of the market = cash at 0% (conservative; no interest credited).

Benchmarks: buy & hold over the same period; random entries with the same
holding lengths (2,000 runs). Also: max drawdown, whipsaws (trades < 60 days),
and how late the signal is after the bottom / top.
Data: ./data/daily.pkl (run download_data.py first) (20 markets, 2010 - Nov 2026), extra.pkl (SPY since 1993).
"""
import json, pickle
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).parent
DATA = HERE / "data"
COST, FAST, SLOW, RUNS = 0.002, 50, 200, 2000
rng = np.random.default_rng(4)


def ma(c, n, kind):
    return c.rolling(n).mean() if kind == "SMA" else c.ewm(span=n, adjust=False).mean()


def run(df, kind):
    c, o = df["Close"], df["Open"].values
    f, s = ma(c, FAST, kind).values, ma(c, SLOW, kind).values
    n, start = len(df), SLOW  # first bar with a valid 200 average
    pos = np.zeros(n, bool)  # in market during bar i (from open i)
    trades, inside, ei = [], False, None
    for i in range(start, n - 1):
        up = f[i] > s[i]
        if not inside and up and f[i - 1] <= s[i - 1]:
            inside, ei = True, i + 1
        elif inside and not up:
            xi = i + 1
            trades.append((ei, xi, False))
            inside = False
    if inside:
        trades.append((ei, n - 1, True))
    return trades, start


def equity(df, trades, start):
    """Daily equity curve: in a trade from open[ei] to open[xi] (or last close)."""
    o, c = df["Open"].values, df["Close"].values
    n = len(df)
    eq = np.ones(n)
    v = 1.0
    cur = {ei: (xi, op) for ei, xi, op in trades}
    i = start + 1
    while i < n:
        if i in cur:
            xi, op = cur[i]
            entry = o[i] * (1 + COST / 2)
            for j in range(i, xi + 1 if op else xi):
                eq[j] = v * c[j] / entry
            if op:
                v = v * c[n - 1] / entry
                eq[i:] = v * 0 + eq[i:]
                return eq, v
            v = v * o[xi] * (1 - COST / 2) / entry
            eq[xi] = v
            i = xi + 1
            continue
        eq[i] = v
        i += 1
    return eq, v


def maxdd(x):
    peak = np.maximum.accumulate(x)
    return float((x / peak - 1).min())


def random_bench(df, trades, start):
    o, c = df["Open"].values, df["Close"].values
    n = len(df)
    lens = [xi - ei for ei, xi, _ in trades]
    free = (n - 1) - (start + 1) - sum(lens)
    if free < 0 or not lens:
        return None
    res = []
    for _ in range(RUNS):
        order = rng.permutation(len(lens))
        cuts = np.sort(rng.integers(0, free + 1, size=len(lens)))
        gaps = np.diff(np.concatenate([[0], cuts]))
        p, v = start + 1, 1.0
        for k, g in zip(order, gaps):
            p += g
            ei, xi = p, p + lens[k]
            px = c[-1] if xi >= n - 1 else o[xi]
            v *= px / o[ei] * (1 - COST)
            p = xi
        res.append(v - 1)
    return np.array(res)


def stats(df, kind):
    trades, start = run(df, kind)
    o, c = df["Open"].values, df["Close"].values
    eq, v = equity(df, trades, start)
    seg = slice(start + 1, len(df))
    bh_curve = c[seg] / o[start + 1]
    years = (df.index[-1] - df.index[start + 1]).days / 365.25
    strat, bh = v - 1, c[-1] / o[start + 1] - 1
    rets = []
    for ei, xi, op in trades:
        px = c[-1] if op else o[xi]
        rets.append(px / o[ei] * (1 - COST) - 1)
    days = [int((df.index[xi] - df.index[ei]).days) for ei, xi, _ in trades]
    closed = [r for (r, t) in zip(rets, trades) if not t[2]]
    rb = random_bench(df, trades, start)
    return {
        "trades": len(trades),
        "winRate": float(np.mean([r > 0 for r in closed])) if closed else None,
        "whipsaws": int(sum(d < 60 for d, t in zip(days, trades) if not t[2])),
        "avgDays": float(np.mean(days)) if days else 0,
        "strategyReturn": float(strat), "buyHold": float(bh),
        "strategyCAGR": float((1 + strat) ** (1 / years) - 1), "buyHoldCAGR": float((1 + bh) ** (1 / years) - 1),
        "strategyMaxDD": maxdd(eq[seg]), "buyHoldMaxDD": maxdd(bh_curve),
        "timeInMarket": float(sum(xi - ei for ei, xi, _ in trades) / (len(df) - start - 1)),
        "beatsRandomPct": float((strat > rb).mean()) if rb is not None else None,
        "randomMedian": float(np.median(rb)) if rb is not None else None,
        "years": round(years, 1), "from": str(df.index[start + 1].date()),
        "list": [{"in": str(df.index[ei].date()), "out": str(df.index[xi].date()), "ret": round(r, 4), "open": op}
                 for (ei, xi, op), r in zip(trades, rets)],
    }


def main():
    data = pickle.load(open(DATA / "daily.pkl", "rb"))
    extra = pickle.load(open(DATA / "extra.pkl", "rb"))
    out = {"rules": {"fast": FAST, "slow": SLOW, "cost": COST, "fill": "next open", "cash": "0%"}}
    for kind in ("SMA", "EMA"):
        rows = []
        for tk, v in data.items():
            st = stats(v["df"], kind)
            st.update(ticker=tk, name=v["name"])
            rows.append(st)
            print(f"{kind} {v['name']:17s} n={st['trades']:2d} win={st['winRate'] or 0:4.0%} whip={st['whipsaws']:2d} "
                  f"strat={st['strategyReturn']:+8.0%} bh={st['buyHold']:+8.0%} dd={st['strategyMaxDD']:+.0%}/{st['buyHoldMaxDD']:+.0%} "
                  f"inMkt={st['timeInMarket']:.0%} beatRnd={st['beatsRandomPct'] or 0:.0%}")
        out[kind] = rows
        out[kind + "_total"] = {
            "trades": sum(r["trades"] for r in rows),
            "beatBH": sum(r["strategyReturn"] > r["buyHold"] for r in rows),
            "lowerDD": sum(r["strategyMaxDD"] > r["buyHoldMaxDD"] for r in rows),
            "beatRandom": sum((r["beatsRandomPct"] or 0) > 0.5 for r in rows),
            "profitable": sum(r["strategyReturn"] > 0 for r in rows),
            "whipsaws": sum(r["whipsaws"] for r in rows),
        }
        print(kind, out[kind + "_total"])
    st = stats(extra["SPY93"], "SMA")
    out["SPY93_SMA"] = st
    print(f"SPY since 1993 SMA: n={st['trades']} strat={st['strategyReturn']:+.0%} bh={st['buyHold']:+.0%} "
          f"cagr={st['strategyCAGR']:.1%}/{st['buyHoldCAGR']:.1%} dd={st['strategyMaxDD']:.0%}/{st['buyHoldMaxDD']:.0%} whip={st['whipsaws']}")
    (HERE / "gc_results.json").write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
