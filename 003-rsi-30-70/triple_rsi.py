"""Case #003, claim 2 - the "91% win rate" RSI strategy.

Claim (The Robust Trader / Quantified Strategies, "Triple RSI", SPY since 1993):
  91% winners, +1.4% average per trade, ~6 days per trade.
The page's own summary of the rules ("as_written") does not reproduce it (41 trades, 78%).
Larry Connors' original Triple RSI rules ("connors") do (92 trades, 89% before costs), so we test those:
  - 5-day RSI below 30
  - 5-day RSI down three days in a row
  - 5-day RSI was below 60 three days ago
  - close above the 200-day moving average
  - exit when the 5-day RSI rises above 50

We run it two ways:
  close : enter/exit at the signal day's close (how the source tests it)
  next  : enter/exit at the next day's open (our standard, no look-ahead)
Cost: 0.2% round trip in both. Also run on the 20 markets of rsi_backtest.py.

Output: triple_results.json
"""
import json, pickle, warnings
from pathlib import Path
import numpy as np
import pandas as pd
import yfinance as yf
from rsi_backtest import rsi

warnings.filterwarnings("ignore")
HERE = Path(__file__).parent
COST = 0.002


def load(tk, start="1993-01-01", end="2026-12-01"):
    df = yf.download(tk, start=start, end=end, progress=False, auto_adjust=True)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    df = df[["Open", "High", "Low", "Close"]].dropna()
    return df[(df > 0).all(axis=1)]


def run(df, fill="close", cost=COST, rules="connors"):
    c, o, low = df["Close"].values, df["Open"].values, df["Low"].values
    r5 = rsi(df["Close"], 5).values
    sma = df["Close"].rolling(200).mean().values
    n = len(df)
    dates = df.index
    trades, i = [], 200
    while i < n - 1:
        if rules == "connors":
            sig = r5[i] < 30 and r5[i] < r5[i - 1] < r5[i - 2] < r5[i - 3] and r5[i - 3] < 60 and c[i] > sma[i]
        else:  # as_written
            sig = r5[i] < 30 and c[i] < c[i - 1] < c[i - 2] < c[i - 3] and c[i] < c[i - 63] and c[i] > sma[i]
        if not sig:
            i += 1
            continue
        ei = i if fill == "close" else i + 1
        entry = c[i] if fill == "close" else o[i + 1]
        j = i + 1
        while j < n - 1 and not r5[j] > 50:
            j += 1
        if fill == "close":
            xi, px = j, c[j]
        else:
            xi = min(j + 1, n - 1)
            px = o[xi]
        ret = px / entry - 1 - cost
        trades.append({"in": str(dates[ei].date()), "out": str(dates[xi].date()), "bars": int(xi - ei),
                       "ret": float(ret), "worst": float(low[ei:xi + 1].min() / entry - 1)})
        i = xi + 1
    return trades


def summarize(trades, df):
    if not trades:
        return {"trades": 0}
    r = np.array([t["ret"] for t in trades])
    eq = np.cumprod(1 + r)
    peak = np.maximum.accumulate(np.concatenate([[1], eq]))
    years = (df.index[-1] - df.index[200]).days / 365.25
    bh = df["Close"].iloc[-1] / df["Close"].iloc[200] - 1
    return {
        "trades": len(trades), "winRate": float((r > 0).mean()), "avgRet": float(r.mean()),
        "avgWin": float(r[r > 0].mean()) if (r > 0).any() else None,
        "avgLoss": float(r[r <= 0].mean()) if (r <= 0).any() else None,
        "worstTrade": float(r.min()), "avgBars": float(np.mean([t["bars"] for t in trades])),
        "total": float(eq[-1] - 1), "cagr": float(eq[-1] ** (1 / years) - 1),
        "maxDD_closedTrades": float((np.concatenate([[1], eq]) / peak - 1).min()),
        "buyHold": float(bh), "buyHoldCAGR": float((1 + bh) ** (1 / years) - 1),
        "timeInMarket": float(sum(t["bars"] for t in trades) / (len(df) - 200)),
        "trades_per_year": len(trades) / years, "years": round(years, 1),
    }


def main():
    out = {}
    # SPY since 1993 from download_data.py (extra.pkl); download only if it is missing
    ex = HERE / "data" / "extra.pkl"
    spy = pickle.load(open(ex, "rb")).get("SPY93") if ex.exists() else None
    if spy is None or len(spy) < 1000:
        spy = load("SPY")
    assert len(spy) > 1000, "SPY download failed: run download_data.py first"
    for rules, fill, cost in (("as_written", "close", 0.0), ("connors", "close", 0.0), ("connors", "close", COST),
                              ("connors", "next", 0.0), ("connors", "next", COST)):
            tr = run(spy, fill, cost, rules)
            s = summarize(tr, spy)
            key = f"SPY_{rules}_{fill}_cost{cost}"
            out[key] = s
            print(key, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in s.items()})
    # since-1993 SPY: how many trades fell in the last 10 years, rolling win rates
    tr = run(spy, "next")
    out["SPY_next_trades"] = tr
    w = np.array([t["ret"] > 0 for t in tr])
    out["SPY_next_worst5"] = sorted(tr, key=lambda t: t["ret"])[:5]
    # 20 markets
    data = pickle.load(open(HERE / "data" / "daily.pkl", "rb"))
    rows, allt = [], []
    for tk, v in data.items():
        tr = run(v["df"], "next")
        s = summarize(tr, v["df"])
        s.update({"ticker": tk, "name": v["name"]})
        rows.append(s)
        allt += tr
        if s["trades"]:
            print(f"{v['name']:17s} n={s['trades']:3d} win={s['winRate']:.0%} avg={s['avgRet']:+.2%} worst={s['worstTrade']:+.1%} "
                  f"cagr={s['cagr']:+.1%} bhcagr={s['buyHoldCAGR']:+.1%} inMkt={s['timeInMarket']:.0%}")
    r = np.array([t["ret"] for t in allt])
    out["markets"] = rows
    out["markets_total"] = {"trades": len(allt), "winRate": float((r > 0).mean()), "avgRet": float(r.mean()),
                            "marketsAbove90": int(sum(s.get("winRate", 0) >= 0.9 for s in rows if s["trades"])),
                            "marketsBeatBH": int(sum(s["cagr"] > s["buyHoldCAGR"] for s in rows if s["trades"]))}
    print(out["markets_total"])
    print("worst SPY trades:", out["SPY_next_worst5"])
    (HERE / "triple_results.json").write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
