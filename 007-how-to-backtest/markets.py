"""Check 5: the same Supertrend(10,3) rule on 20 markets. Signal at the close, trade at the next open, long only.
Costs per side: crypto 0.10%, stocks/ETFs 0.05%, FX 0.01%, futures/indices 0.02%. Buy-and-hold pays the same.
Prices adjusted for dividends and splits (Yahoo adjclose). 2018-01-01 to 2025-12-30. Run download_data.py first.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from engine import supertrend

HERE = Path(__file__).parent
MARKETS = [  # (ticker, name, class)
    ("BTC-USD", "Bitcoin", "crypto"), ("ETH-USD", "Ethereum", "crypto"),
    ("SPY", "S&P 500", "etf"), ("QQQ", "Nasdaq 100", "etf"), ("IWM", "Russell 2000", "etf"),
    ("GLD", "Gold", "etf"), ("SLV", "Silver", "etf"), ("TLT", "US 20y bonds", "etf"),
    ("AAPL", "Apple", "stock"), ("MSFT", "Microsoft", "stock"), ("NVDA", "Nvidia", "stock"),
    ("TSLA", "Tesla", "stock"), ("AMZN", "Amazon", "stock"), ("META", "Meta", "stock"),
    ("EURUSD=X", "EUR/USD", "fx"), ("GBPUSD=X", "GBP/USD", "fx"), ("USDJPY=X", "USD/JPY", "fx"),
    ("CL=F", "Crude oil", "future"), ("^GDAXI", "DAX", "index"), ("^N225", "Nikkei 225", "index"),
]
COST = {"crypto": 0.001, "etf": 0.0005, "stock": 0.0005, "fx": 0.0001, "future": 0.0002, "index": 0.0002}
END = "2025-12-30"


def load(ticker):
    f = HERE / "data" / f"raw_{ticker.replace('=', '').replace('^', '')}.json"
    r = json.loads(f.read_text())["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    d = pd.DataFrame({k.capitalize(): q[k] for k in ["open", "high", "low", "close"]},
                     index=pd.to_datetime(r["timestamp"], unit="s").normalize())
    adj = r["indicators"].get("adjclose", [{}])[0].get("adjclose")
    if adj is not None:
        ratio = pd.Series(adj, index=d.index) / d.Close
        for c in ["Open", "High", "Low", "Close"]:
            d[c] = d[c] * ratio
    d = d[~d.index.duplicated(keep="last")].dropna()
    d = d[(d.High >= d.Low) & (d.Close > 0)]
    return d[d.index <= END]


def run(d, t, cost):
    """Daily equity curves: strategy and buy-and-hold. Trades fill at the next open."""
    o, c = d.Open.values, d.Close.values
    n = len(d)
    eq = np.empty(n); cash, units, inpos = 10_000.0, 0.0, False
    trades, wins, entry_val, days_in = 0, 0, 0.0, 0
    pending = None  # 'buy' / 'sell' at the next open
    for i in range(n):
        if pending == "buy" and not inpos:
            entry_val = cash; units = cash * (1 - cost) / o[i]; cash = 0.0; inpos = True
        elif pending == "sell" and inpos:
            cash = units * o[i] * (1 - cost); trades += 1; wins += cash > entry_val; units = 0.0; inpos = False
        pending = None
        if i >= 1:
            if t[i - 1] == -1 and t[i] == 1: pending = "buy"
            elif t[i - 1] == 1 and t[i] == -1: pending = "sell"
        days_in += inpos
        eq[i] = cash + units * c[i]
    if inpos:
        cash = units * c[-1] * (1 - cost); trades += 1; wins += cash > entry_val; eq[-1] = cash
    bh = 10_000.0 * (1 - cost) * c / o[1]
    bh[0] = 10_000.0
    bh[-1] *= (1 - cost)
    return eq, bh, trades, wins, days_in / n


def max_dd(eq):
    peak = np.maximum.accumulate(eq)
    return float(((eq / peak) - 1).min() * 100)


if __name__ == "__main__":
    rows = []
    for tk, name, cls in MARKETS:
        d = load(tk)
        t = supertrend(d)
        eq, bh, ntr, wins, tim = run(d, t, COST[cls])
        rows.append({"ticker": tk, "name": name, "class": cls, "cost_side_pct": COST[cls] * 100,
                     "first": str(d.index[0].date()), "last": str(d.index[-1].date()), "bars": len(d),
                     "strategy_ret_pct": round((eq[-1] / 10_000 - 1) * 100, 2), "buy_hold_ret_pct": round((bh[-1] / 10_000 - 1) * 100, 2),
                     "strategy_maxdd_pct": round(max_dd(eq), 2), "buy_hold_maxdd_pct": round(max_dd(bh), 2),
                     "trades": ntr, "win_rate_pct": round(wins / ntr * 100, 1) if ntr else 0.0, "time_in_market_pct": round(tim * 100, 1)})
    beat = [r for r in rows if r["strategy_ret_pct"] > r["buy_hold_ret_pct"]]
    prof = [r for r in rows if r["strategy_ret_pct"] > 0]
    lower_dd = [r for r in rows if r["strategy_maxdd_pct"] > r["buy_hold_maxdd_pct"]]
    summary = {"markets": len(rows), "profitable": len(prof), "beat_buy_hold": len(beat), "smaller_max_drawdown": len(lower_dd),
               "beat_buy_hold_names": [r["name"] for r in beat]}
    out = {"rules": __doc__, "summary": summary, "markets": rows}
    (HERE / "markets_results.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    df = pd.DataFrame(rows)[["name", "strategy_ret_pct", "buy_hold_ret_pct", "strategy_maxdd_pct", "buy_hold_maxdd_pct", "trades", "win_rate_pct", "time_in_market_pct", "first"]]
    print(df.to_string(index=False)); print(json.dumps(summary, indent=1))
