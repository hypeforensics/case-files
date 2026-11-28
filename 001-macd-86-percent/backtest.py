"""Case #001: the "86% win rate" MACD strategy, tested on 20 markets.

Rules (as described in the original viral video):
  LONG : close > 200 EMA and the MACD line crosses ABOVE the signal line while BELOW zero
  SHORT: close < 200 EMA and the MACD line crosses BELOW the signal line while ABOVE zero
  Stop : lowest low of the last 10 candles (long) / highest high (short)
         -> see backtest_original_stop.py for the original video's stop (below the 200 EMA)
  Target: 1.5x the risk (1.5R)
  Entry: open of the candle AFTER the signal candle (no look-ahead)
  Cost : 0.2% round trip per trade (commission + slippage)

Data: daily candles from Yahoo Finance via yfinance, 2010-01-01 to 2025-12-31.
Output: results.json next to this file.
"""
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import yfinance as yf

warnings.filterwarnings("ignore")

ASSETS = {
    "SPY": "S&P 500 (SPY)", "QQQ": "Nasdaq 100 (QQQ)", "AAPL": "Apple", "MSFT": "Microsoft",
    "AMZN": "Amazon", "NVDA": "Nvidia", "TSLA": "Tesla", "GOOGL": "Google", "META": "Meta",
    "JPM": "JPMorgan", "GLD": "Gold (GLD)", "BTC-USD": "Bitcoin", "ETH-USD": "Ethereum",
    "EURUSD=X": "EUR/USD", "XU100.IS": "BIST 100", "THYAO.IS": "Turkish Airlines", "ASELS.IS": "Aselsan",
    "GARAN.IS": "Garanti BBVA", "^GDAXI": "DAX", "USO": "Oil (USO)",
}
START, END = "2010-01-01", "2025-12-31"
COST = 0.002  # round trip
LOOKBACK = 10


def ema(s, n):
    return s.ewm(span=n, adjust=False).mean()


def load(ticker, tries=6):
    """Daily OHLC from Yahoo Finance. Retries because the free endpoint sometimes drops connections."""
    import time
    for attempt in range(tries):
        df = yf.download(ticker, start=START, end=END, interval="1d", progress=False, auto_adjust=True)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        if len(df) > 400:
            return df[["Open", "High", "Low", "Close"]].dropna()
        time.sleep(2 + attempt * 2)
    return df[["Open", "High", "Low", "Close"]].dropna() if len(df) else df


def backtest(df, rr=1.5, both_sides=True):
    c = df["Close"]
    macd = ema(c, 12) - ema(c, 26)
    sig = ema(macd, 9)
    e200 = ema(c, 200)
    cross_up = (macd > sig) & (macd.shift(1) <= sig.shift(1))
    cross_dn = (macd < sig) & (macd.shift(1) >= sig.shift(1))
    long_sig = cross_up & (macd < 0) & (sig < 0) & (c > e200)
    short_sig = cross_dn & (macd > 0) & (sig > 0) & (c < e200)

    o, h, l = df["Open"].values, df["High"].values, df["Low"].values
    lows = df["Low"].rolling(LOOKBACK).min().values
    highs = df["High"].rolling(LOOKBACK).max().values
    ls, ss = long_sig.values, short_sig.values
    dates = df.index
    trades = []
    i, n = 200, len(df)  # skip the first 200 candles so the 200 EMA is warmed up
    while i < n - 1:
        side = 1 if ls[i] else (-1 if (both_sides and ss[i]) else 0)
        if side == 0:
            i += 1
            continue
        entry = o[i + 1]
        stop = lows[i] if side == 1 else highs[i]
        risk = (entry - stop) * side
        if not np.isfinite(risk) or risk <= 0:
            i += 1
            continue
        target = entry + side * rr * risk
        exit_px, j = None, i + 1
        while j < n:
            hit_stop = l[j] <= stop if side == 1 else h[j] >= stop
            hit_tgt = h[j] >= target if side == 1 else l[j] <= target
            if hit_stop:  # if both are hit on the same candle, assume the worst: stop
                exit_px = stop
                break
            if hit_tgt:
                exit_px = target
                break
            j += 1
        if exit_px is None:
            break
        gross = side * (exit_px - entry) / entry
        net = gross - COST
        r_mult = net * entry / risk
        trades.append({"d": str(dates[i + 1].date()), "side": side, "ret": net, "r": r_mult, "win": net > 0})
        i = j + 1  # one position at a time
    return trades


def stats(trades, df):
    if not trades:
        return None
    rets = np.array([t["ret"] for t in trades])
    rs = np.array([t["r"] for t in trades])
    wins = rets > 0
    equity = np.cumprod(1 + 0.01 * rs)  # risking 1% of capital per trade, compounded
    gp, gl = rs[rs > 0].sum(), -rs[rs < 0].sum()
    bh = df["Close"].iloc[-1] / df["Close"].iloc[200] - 1
    # best run of 14 consecutive trades: how cherry-picking a period inflates the win rate
    k = 14
    windows = [wins[s:s + k].mean() for s in range(0, max(1, len(wins) - k + 1))]
    best = max(windows) if len(wins) >= k else wins.mean()
    best_start = int(np.argmax(windows)) if len(wins) >= k else 0
    peak = np.maximum.accumulate(equity)
    return {
        "trades": int(len(trades)),
        "winRate": float(wins.mean()),
        "avgR": float(rs.mean()),
        "profitFactor": float(gp / gl) if gl > 0 else None,
        "strategyReturn": float(equity[-1] - 1),
        "maxDrawdown": float(((equity - peak) / peak).min()),
        "buyHold": float(bh),
        "best14WinRate": float(best),
        "best14From": trades[best_start]["d"],
        "years": f"{df.index[200].year}-{df.index[-1].year}",
    }


def main():
    out = {"rules": {"rr": 1.5, "cost": COST, "lookback": LOOKBACK, "start": START, "end": END}, "assets": []}
    all_trades, rr_sweep = [], {}
    for tk, name in ASSETS.items():
        try:
            df = load(tk)
        except Exception as e:
            print("skip", tk, e, file=sys.stderr)
            continue
        if len(df) < 400:
            print("skip (not enough data)", tk, file=sys.stderr)
            continue
        tr = backtest(df)
        st = stats(tr, df)
        if st is None:
            continue
        st.update({"ticker": tk, "name": name})
        out["assets"].append(st)
        all_trades += tr
        for rr in (0.3, 0.5, 1.0, 1.5, 2.0, 3.0):  # how the target size changes the win rate
            rr_sweep.setdefault(rr, []).extend(backtest(df, rr=rr))
        print(f"{name:20s} trades={st['trades']:3d} win={st['winRate']:.0%} avgR={st['avgR']:+.2f} "
              f"strategy={st['strategyReturn']:+.0%} buy&hold={st['buyHold']:+.0%} best14={st['best14WinRate']:.0%}")

    rs = np.array([t["r"] for t in all_trades])
    wins = np.array([t["win"] for t in all_trades])
    out["total"] = {
        "trades": int(len(all_trades)),
        "winRate": float(wins.mean()),
        "avgR": float(rs.mean()),
        "assetsAbove86": int(sum(a["winRate"] >= 0.86 for a in out["assets"])),
        "assetsProfitable": int(sum(a["strategyReturn"] > 0 for a in out["assets"])),
        "assetsBeatBuyHold": int(sum(a["strategyReturn"] > a["buyHold"] for a in out["assets"])),
    }
    out["targetSweep"] = [
        {"rr": rr, "winRate": float(np.mean([t["win"] for t in ts])), "avgR": float(np.mean([t["r"] for t in ts])), "trades": len(ts)}
        for rr, ts in sorted(rr_sweep.items())
    ]
    print(json.dumps(out["total"], indent=1))
    (Path(__file__).parent / "results.json").write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
