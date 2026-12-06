"""Case #003 - does a stop loss fix "buy at RSI 30, sell at 70"?

Same rule as rsi_backtest.py (RSI 14 < 30 buy next open, RSI > 70 sell next open, 0.2% cost),
plus a fixed stop loss below the entry price. If a day opens below the stop, the fill is that open (gap).
Run on the 20 markets (2010-2026) and on Citigroup / AIG (2000-2026) and the Nasdaq 100 (1999-2009).

Output: stop_results.json
"""
import json, pickle
from pathlib import Path
import numpy as np
import rsi_backtest as rb

HERE = Path(__file__).parent
STOPS = [None, 0.05, 0.10, 0.15, 0.20, 0.30]


def run_stop(df, stop):
    if stop is None:
        return rb.run(df, "A")
    r = rb.rsi(df["Close"]).values
    o, c, low = df["Open"].values, df["Close"].values, df["Low"].values
    n, trades, i = len(df), [], rb.WARMUP
    while i < n - 1:
        if not r[i] < 30:
            i += 1
            continue
        ei = i + 1
        entry = o[ei]
        sp = entry * (1 - stop)
        px, xi, j, kind = None, None, ei, "open"
        while j < n - 1:
            if low[j] <= sp:
                px, xi, kind = min(o[j], sp), j, "stop"
                break
            if r[j] > 70:
                xi = j + 1
                px, kind = o[xi], "rsi"
                break
            j += 1
        if px is None:
            xi, px = n - 1, c[-1]
        trades.append({"ret": float(px / entry - 1 - rb.COST), "ei": ei, "xi": xi, "kind": kind,
                       "open": kind == "open"})
        i = xi + 1
    return trades


def main():
    data = pickle.load(open(HERE / "data" / "daily.pkl", "rb"))
    extra = pickle.load(open(HERE / "data" / "extra.pkl", "rb"))
    out = []
    for stop in STOPS:
        allr, beat, prof, stops_hit = [], 0, 0, 0
        for v in data.values():
            df = v["df"]
            tr = run_stop(df, stop)
            r = np.array([t["ret"] for t in tr])
            eq = np.prod(1 + r) - 1
            bh = df["Close"].iloc[-1] / df["Open"].iloc[rb.WARMUP + 1] - 1
            beat += eq > bh
            prof += eq > 0
            allr += list(r)
            stops_hit += sum(t.get("kind") == "stop" for t in tr)
        allr = np.array(allr)
        row = {"stop": stop, "trades": len(allr), "winRate": float((allr > 0).mean()),
               "avgWin": float(allr[allr > 0].mean()), "avgLoss": float(allr[allr <= 0].mean()),
               "stopsHit": stops_hit, "marketsProfitable": int(prof), "marketsBeatBH": int(beat)}
        for k, df in extra.items():
            tr = run_stop(df, stop)
            r = np.array([t["ret"] for t in tr])
            row[k] = {"total": float(np.prod(1 + r) - 1), "worstTrade": float(r.min()), "trades": len(r)}
        out.append(row)
        print(f"stop={stop}: n={row['trades']} win={row['winRate']:.0%} avgW={row['avgWin']:+.1%} avgL={row['avgLoss']:+.1%} "
              f"stops={stops_hit} profitable={prof}/20 beatBH={beat}/20 | "
              + " ".join(f"{k}:{row[k]['total']:+.0%}(worst {row[k]['worstTrade']:+.0%})" for k in extra))
    (HERE / "stop_results.json").write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
