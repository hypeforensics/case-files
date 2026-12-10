"""Case #004 add-on: the "200-day rule" (price above its 200-day average = in, below = out)
and the monthly 10-month version (Faber 2007/2013, the version in the viral 'Financial Wisdom' video).
Same costs and fills as gc_backtest.py. Cash at 0%."""
import json, pickle
from pathlib import Path
import numpy as np
import pandas as pd
from gc_backtest import DATA, COST, maxdd

HERE = Path(__file__).parent


def sim(df, inpos):
    """inpos[i]: desired position decided at close i -> held from open i+1."""
    o, c = df["Open"].values, df["Close"].values
    n = len(df)
    v, eq, held, entry, trades, base = 1.0, np.ones(n), False, None, 0, 1.0
    for i in range(1, n):
        want = bool(inpos[i - 1])
        if want and not held:
            held, entry, trades = True, o[i] * (1 + COST / 2), trades + 1
            base = v
        elif not want and held:
            v = base * o[i] * (1 - COST / 2) / entry
            held = False
        eq[i] = base * c[i] / entry if held else v
    if held:
        v = base * c[-1] / entry
    return v - 1, eq, trades


def daily_rule(df):
    c = df["Close"]
    s = c.rolling(200).mean()
    return (c > s).fillna(False).values


def monthly_rule(df):
    """Position decided only on the last trading day of each month: close > 10-month average of month-end closes."""
    c = df["Close"]
    me = c.groupby(c.index.to_period("M")).tail(1)          # month-end closes on real trading days
    flag = (me > me.rolling(10).mean())
    return flag.reindex(c.index).ffill().fillna(False).astype(bool).values


def evaluate(df, rule, start=210):
    """Rule computed on the full series, then both strategy and buy & hold measured from the same bar."""
    pos = np.array(rule(df), dtype=bool)[start:]
    df = df.iloc[start:]
    strat, eq, n = sim(df, pos)
    bh = df["Close"].values[-1] / df["Open"].values[1] - 1
    years = (df.index[-1] - df.index[1]).days / 365.25
    return {"trades": n, "strategyReturn": float(strat), "buyHold": float(bh),
            "strategyCAGR": float((1 + strat) ** (1 / years) - 1), "buyHoldCAGR": float((1 + bh) ** (1 / years) - 1),
            "strategyMaxDD": maxdd(eq[1:]), "buyHoldMaxDD": maxdd(df["Close"].values[1:] / df["Open"].values[1]),
            "timeInMarket": float(pos.mean()), "years": round(years, 1), "from": str(df.index[1].date())}


def main():
    data = pickle.load(open(DATA / "daily.pkl", "rb"))
    extra = pickle.load(open(DATA / "extra.pkl", "rb"))
    out = {}
    for name, rule in (("D200", daily_rule), ("M10", monthly_rule)):
        rows = []
        for tk, v in data.items():
            # evaluate on the full series; first 200 bars the rule is out (NaN average)
            st = evaluate(v["df"], rule)
            st.update(ticker=tk, name=v["name"])
            rows.append(st)
            print(f"{name} {v['name']:17s} n={st['trades']:3d} strat={st['strategyReturn']:+8.0%} bh={st['buyHold']:+8.0%} "
                  f"cagr={st['strategyCAGR']:+.1%}/{st['buyHoldCAGR']:+.1%} dd={st['strategyMaxDD']:+.0%}/{st['buyHoldMaxDD']:+.0%} inMkt={st['timeInMarket']:.0%}")
        out[name] = rows
        out[name + "_total"] = {"beatBH": sum(r["strategyReturn"] > r["buyHold"] for r in rows),
                                "lowerDD": sum(r["strategyMaxDD"] > r["buyHoldMaxDD"] for r in rows),
                                "trades": sum(r["trades"] for r in rows)}
        print(name, out[name + "_total"])
        st = evaluate(extra["SPY93"], rule)
        out[name + "_SPY93"] = st
        print(f"  SPY since 1993: n={st['trades']} cagr={st['strategyCAGR']:.1%}/{st['buyHoldCAGR']:.1%} dd={st['strategyMaxDD']:.0%}/{st['buyHoldMaxDD']:.0%}")
    (HERE / "ma200_results.json").write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
