"""Case #003 - "Buy when RSI hits 30, sell when it hits 70."

Rules tested (daily candles, RSI 14 with Wilder smoothing, long only, no leverage):
  A  classic      : buy when RSI closes below 30, sell when RSI closes above 70
  B  confirmation : buy when RSI crosses back ABOVE 30, sell when RSI closes above 70
Execution: every signal is filled at the NEXT day's open (no look-ahead).
Cost: 0.2% round trip per trade (commission + slippage).
No stop loss - the rule as it is usually taught has none.
Trades still open at the end are closed at the last close and flagged as "open".

Benchmarks:
  - buy & hold over the same period
  - random entries: same number of trades and the same holding times as the rule,
    but entry days picked at random (2,000 runs per market)

Output: rsi_results.json, rsi_trades.csv (every trade of rule A)
"""
import json, pickle, sys
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).parent
COST = 0.002
N = 14
WARMUP = 100
RANDOM_RUNS = 2000
rng = np.random.default_rng(3)


def rsi(close, n=N):
    d = close.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn)


def run(df, mode="A", lo=30, hi=70):
    r = rsi(df["Close"]).values
    o, c, low = df["Open"].values, df["Close"].values, df["Low"].values
    dates = df.index
    n = len(df)
    trades, i = [], WARMUP
    while i < n - 1:
        if mode == "A":
            sig = r[i] < lo
        else:
            sig = r[i] > lo and r[i - 1] <= lo
        if not sig:
            i += 1
            continue
        ei = i + 1
        entry = o[ei]
        j = ei
        while j < n - 1 and not r[j] > hi:
            j += 1
        is_open = not (r[j] > hi and j < n - 1)
        xi = n - 1 if is_open else j + 1
        exit_px = c[-1] if is_open else o[xi]
        worst = low[ei:xi + 1].min() / entry - 1  # worst drawdown while holding
        ret = exit_px / entry - 1 - COST
        trades.append({"in": str(dates[ei].date()), "out": str(dates[xi].date()), "ei": ei, "xi": xi,
                       "days": int((dates[xi] - dates[ei]).days), "ret": float(ret), "worst": float(worst),
                       "open": bool(is_open)})
        i = xi + 1 if not is_open else n
    return trades


def summarize(trades, df):
    c = df["Close"].values
    o = df["Open"].values
    first = WARMUP + 1
    years = (df.index[-1] - df.index[first]).days / 365.25
    bh = c[-1] / o[first] - 1
    if not trades:
        return {"trades": 0, "buyHold": float(bh), "years": years}
    closed = [t for t in trades if not t["open"]]
    rets = np.array([t["ret"] for t in trades])
    cr = np.array([t["ret"] for t in closed]) if closed else np.array([])
    eq = float(np.prod(1 + rets) - 1)
    in_mkt = sum(t["xi"] - t["ei"] for t in trades) / (len(df) - first)
    wins, losses = cr[cr > 0], cr[cr <= 0]
    return {
        "trades": len(trades),
        "openAtEnd": int(sum(t["open"] for t in trades)),
        "winRate": float((cr > 0).mean()) if len(cr) else None,
        "avgWin": float(wins.mean()) if len(wins) else None,
        "avgLoss": float(losses.mean()) if len(losses) else None,
        "avgDays": float(np.mean([t["days"] for t in trades])),
        "maxDays": int(max(t["days"] for t in trades)),
        "worstDuringTrade": float(min(t["worst"] for t in trades)),
        "strategyReturn": eq,
        "strategyCAGR": float((1 + eq) ** (1 / years) - 1) if eq > -1 else -1.0,
        "buyHold": float(bh),
        "buyHoldCAGR": float((1 + bh) ** (1 / years) - 1),
        "timeInMarket": float(in_mkt),
        "years": round(years, 1),
    }


def random_benchmark(trades, df):
    """Same holding lengths (in bars), random non-overlapping entry days."""
    o, c = df["Open"].values, df["Close"].values
    n = len(df)
    lens = [t["xi"] - t["ei"] for t in trades]
    total = sum(lens)
    free = n - 1 - (WARMUP + 1) - total
    if free < 0:
        return None
    res, wr = [], []
    for _ in range(RANDOM_RUNS):
        order = rng.permutation(len(lens))
        # random gaps that sum to `free`: stars and bars
        cuts = np.sort(rng.integers(0, free + 1, size=len(lens)))
        gaps = np.diff(np.concatenate([[0], cuts]))
        pos, eq, w = WARMUP + 1, 1.0, []
        for k, g in zip(order, gaps):
            pos += g
            ei, xi = pos, pos + lens[k]
            px = c[-1] if xi >= n - 1 else o[xi]
            r = px / o[ei] - 1 - COST
            eq *= 1 + r
            w.append(r > 0)
            pos = xi
        res.append(eq - 1)
        wr.append(np.mean(w))
    res = np.array(res)
    return {"medianReturn": float(np.median(res)), "medianWinRate": float(np.median(wr)), "beatsShare": None, "_all": res}


def main():
    data = pickle.load(open(HERE / "data" / "daily.pkl", "rb"))
    out = {"rules": {"rsi": N, "cost": COST, "fill": "next open", "stop": None}, "A": [], "B": []}
    allA, allB = [], []
    for tk, v in data.items():
        df = v["df"]
        for mode, bucket, allt in (("A", out["A"], allA), ("B", out["B"], allB)):
            tr = run(df, mode)
            st = summarize(tr, df)
            rb = random_benchmark(tr, df) if tr else None
            if rb:
                st["randomMedianReturn"] = rb["medianReturn"]
                st["randomMedianWinRate"] = rb["medianWinRate"]
                st["beatsRandomPct"] = float((st["strategyReturn"] > rb["_all"]).mean())
            st.update({"ticker": tk, "name": v["name"]})
            bucket.append(st)
            allt += [dict(t, tk=tk) for t in tr]
        a = out["A"][-1]
        print(f"{v['name']:17s} A n={a['trades']:3d} win={a['winRate'] or 0:.0%} avgW={a['avgWin'] or 0:+.1%} "
              f"avgL={a['avgLoss'] or 0:+.1%} days={a['avgDays']:.0f}/{a['maxDays']} worst={a['worstDuringTrade']:+.0%} "
              f"strat={a['strategyReturn']:+.0%} bh={a['buyHold']:+.0%} rnd={a.get('randomMedianReturn', 0):+.0%} "
              f"beatRnd={a.get('beatsRandomPct', 0):.0%} inMkt={a['timeInMarket']:.0%}")
    for key, allt in (("A", allA), ("B", allB)):
        rows = out[key]
        closed = [t for t in allt if not t["open"]]
        cr = np.array([t["ret"] for t in closed])
        out[key + "_total"] = {
            "trades": len(allt),
            "winRate": float((cr > 0).mean()),
            "avgWin": float(cr[cr > 0].mean()),
            "avgLoss": float(cr[cr <= 0].mean()),
            "medianDays": float(np.median([t["days"] for t in allt])),
            "over1Year": int(sum(t["days"] > 365 for t in allt)),
            "marketsProfitable": int(sum(r["strategyReturn"] > 0 for r in rows if r["trades"])),
            "marketsBeatBH": int(sum(r["strategyReturn"] > r["buyHold"] for r in rows if r["trades"])),
            "marketsBeatRandom": int(sum(r.get("beatsRandomPct", 0) > 0.5 for r in rows if r["trades"])),
            "worstTrade": min(({"ret": t["ret"], "worst": t["worst"], "tk": t["tk"], "in": t["in"], "out": t["out"], "days": t["days"]}
                               for t in allt), key=lambda x: x["worst"]),
            "longestTrade": max(({"tk": t["tk"], "in": t["in"], "out": t["out"], "days": t["days"], "ret": t["ret"]}
                                 for t in allt), key=lambda x: x["days"]),
        }
        print(key, json.dumps(out[key + "_total"], indent=1))
    (HERE / "rsi_results.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    rows = ["market,ticker,entry,exit,days,return,worst_during_trade,open_at_end"]
    names = {tk: v["name"] for tk, v in data.items()}
    for t in allA:
        rows.append(f'"{names[t["tk"]]}",{t["tk"]},{t["in"]},{t["out"]},{t["days"]},{t["ret"]:.4f},{t["worst"]:.4f},{int(t["open"])}')
    (HERE / "rsi_trades.csv").write_text("\n".join(rows) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
