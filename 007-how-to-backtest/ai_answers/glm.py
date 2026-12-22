#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Supertrend strategy backtest - Bitcoin (BTC-USD), daily candles, long only.

Strategy
--------
* Indicator : Supertrend with ATR period 10 and multiplier 3
              (ATR = Wilder-smoothed true range, as in the original indicator)
* BUY  all-in    when the Supertrend turns green (flip to uptrend)
* SELL everything when the Supertrend turns red  (flip to downtrend)
* The flip is detected on a day's close and the order is filled at the NEXT
  day's open -> no look-ahead bias.
* Long only, 100 % of equity per trade, no leverage, no shorting.
* Fees default to zero (set COMMISSION_PCT, e.g. 0.001 for 0.1 % per side).
* A position still open on the last bar is marked to market at the last close.

Requirements : pip install yfinance pandas numpy
Usage        : python supertrend_btc_backtest.py
"""

import time

import numpy as np
import pandas as pd
import yfinance as yf

# ------------------------------- settings -----------------------------------
TICKER         = "BTC-USD"
START          = "2018-01-01"
END            = "2026-01-01"      # yfinance 'end' is EXCLUSIVE -> includes 2025-12-31
ATR_PERIOD     = 10
MULTIPLIER     = 3.0
INITIAL_CASH   = 10_000.0
COMMISSION_PCT = 0.0               # per side, e.g. 0.001 = 0.1 %
PRINT_TRADES   = False             # True -> print the full trade log
# -----------------------------------------------------------------------------


def supertrend(df: pd.DataFrame, period: int, mult: float):
    """Classic Supertrend.

    Returns
    -------
    line      : pd.Series - Supertrend values
    direction : pd.Series - +1 uptrend (green) / -1 downtrend (red)
    """
    high  = df["High"].to_numpy(float)
    low   = df["Low"].to_numpy(float)
    close = df["Close"].to_numpy(float)
    n = len(df)

    # Wilder's ATR: RMA of true range (ewm with alpha = 1/period)
    prev_close = np.concatenate(([close[0]], close[:-1]))
    tr = np.maximum(high - low,
                    np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    atr = pd.Series(tr).ewm(alpha=1.0 / period, adjust=False).mean().to_numpy()

    hl2         = (high + low) / 2.0
    basic_upper = hl2 + mult * atr
    basic_lower = hl2 - mult * atr

    final_upper = basic_upper.copy()
    final_lower = basic_lower.copy()
    direction   = np.ones(n, dtype=int)          # green on the first bar
    line        = np.empty(n)

    for i in range(1, n):
        # A band may only tighten in the direction of the trend (carry-forward):
        # otherwise it is held at its previous value.
        if basic_upper[i] < final_upper[i - 1] or close[i - 1] > final_upper[i - 1]:
            final_upper[i] = basic_upper[i]
        else:
            final_upper[i] = final_upper[i - 1]
        if basic_lower[i] > final_lower[i - 1] or close[i - 1] < final_lower[i - 1]:
            final_lower[i] = basic_lower[i]
        else:
            final_lower[i] = final_lower[i - 1]

        # The trend flips when the close crosses the active band.
        if direction[i - 1] == 1:                              # currently green
            direction[i] = -1 if close[i] < final_lower[i] else 1
        else:                                                  # currently red
            direction[i] = 1 if close[i] > final_upper[i] else -1

        line[i] = final_lower[i] if direction[i] == 1 else final_upper[i]

    line[0] = basic_lower[0]
    return (pd.Series(line, index=df.index, name="Supertrend"),
            pd.Series(direction, index=df.index, name="Direction"))


def run_backtest(df: pd.DataFrame, direction: pd.Series) -> dict:
    close = df["Close"].to_numpy(float)
    open_ = df["Open"].to_numpy(float)
    dates = df.index
    dirv  = direction.to_numpy()
    fee   = COMMISSION_PCT
    n     = len(df)

    # Flip detected at a day's CLOSE (bar 0 is initialization, not a flip):
    buy_sig  = (dirv == 1)  & (np.concatenate(([0], dirv[:-1])) == -1)  # turned green
    sell_sig = (dirv == -1) & (np.concatenate(([0], dirv[:-1])) == 1)   # turned red

    cash, qty = INITIAL_CASH, 0.0
    entry_price, entry_date, entry_cost = np.nan, None, 0.0
    trades = []
    in_market = np.zeros(n, dtype=bool)
    equity = np.empty(n)

    for i in range(n):
        if i > 0:  # fill yesterday's signal at TODAY'S OPEN
            if sell_sig[i - 1] and qty > 0:
                proceeds = qty * open_[i] * (1.0 - fee)
                cash += proceeds
                trades.append(dict(entry_date=entry_date, exit_date=dates[i],
                                   entry=entry_price, exit=open_[i],
                                   pnl=proceeds - entry_cost,
                                   ret=proceeds / entry_cost - 1.0))
                qty = 0.0
            elif buy_sig[i - 1] and qty == 0:
                entry_cost = cash
                qty = cash * (1.0 - fee) / open_[i]
                entry_price, entry_date = open_[i], dates[i]
                cash = 0.0

        in_market[i] = qty > 0
        equity[i] = cash + qty * close[i]

    if qty > 0:  # still holding at the end -> mark to market at the last close
        proceeds = qty * close[-1] * (1.0 - fee)
        trades.append(dict(entry_date=entry_date, exit_date=dates[-1],
                           entry=entry_price, exit=close[-1],
                           pnl=proceeds - entry_cost,
                           ret=proceeds / entry_cost - 1.0,
                           note="open at data end (marked to market)"))
        cash = proceeds
        equity[-1] = cash

    tdf = pd.DataFrame(trades)
    n_trades = len(tdf)
    wins     = int((tdf["pnl"] > 0).sum()) if n_trades else 0

    peak   = np.maximum.accumulate(equity)
    max_dd = float((equity / peak - 1.0).min())

    return {
        "trades": tdf,
        "n_trades": n_trades,
        "wins": wins,
        "win_rate": wins / n_trades if n_trades else float("nan"),
        "final_balance": cash,
        "total_return": cash / INITIAL_CASH - 1.0,
        "buy_hold_return": close[-1] / close[0] - 1.0,
        "max_drawdown": max_dd,
        "exposure": float(in_market.mean()),
    }


def main():
    print(f"Downloading {TICKER} daily data ({START} through 2025-12-31)...")
    df = None
    for attempt in range(1, 4):
        try:
            raw = yf.download(TICKER, start=START, end=END, interval="1d",
                              auto_adjust=True, progress=False)
        except Exception as exc:
            raw = None
            print(f"  attempt {attempt} failed: {exc}")
        if raw is not None and not raw.empty:
            df = raw
            break
        time.sleep(2)
    if df is None:
        raise SystemExit("Could not download data. Check your internet "
                         "connection or try again later.")

    if isinstance(df.columns, pd.MultiIndex):  # newer yfinance returns 2-level columns
        df.columns = df.columns.get_level_values(0)
    missing = {"Open", "High", "Low", "Close"} - set(df.columns)
    if missing:
        raise SystemExit(f"Downloaded data is missing columns: {missing}")
    df = df[["Open", "High", "Low", "Close"]].astype(float).dropna().sort_index()
    if len(df) < ATR_PERIOD + 2:
        raise SystemExit("Not enough bars returned by yfinance.")

    _, direction = supertrend(df, ATR_PERIOD, MULTIPLIER)
    r = run_backtest(df, direction)

    first, last = df.index[0].date(), df.index[-1].date()
    line = "-" * 62
    print()
    print(line)
    print(f" SUPERTREND BACKTEST  |  {TICKER} daily  |  {first} -> {last}")
    print(f" ATR period {ATR_PERIOD}, multiplier {MULTIPLIER}  |  long only  |  fills at next open")
    print(line)
    print(f" Initial balance : ${INITIAL_CASH:>14,.2f}")
    print(f" Final balance   : ${r['final_balance']:>14,.2f}")
    print(f" Total return    : {r['total_return'] * 100:>13.2f} %   "
          f"(buy & hold: {r['buy_hold_return'] * 100:.2f} %)")
    print(f" Number of trades: {r['n_trades']:>16d}")
    wr = f"{r['win_rate'] * 100:.2f} %" if r["n_trades"] else "n/a"
    print(f" Win rate        : {wr:>14}")
    print(line)
    print(f" Max drawdown    : {r['max_drawdown'] * 100:>13.2f} %   "
          f"(time in market: {r['exposure'] * 100:.1f} %)")

    tdf = r["trades"]
    if len(tdf):
        held = (tdf["exit_date"] - tdf["entry_date"]).dt.days
        print(f" Avg trade       : {tdf['ret'].mean() * 100:>13.2f} %   "
              f"(best {tdf['ret'].max() * 100:.1f} % / worst {tdf['ret'].min() * 100:.1f} %)")
        print(f" Avg hold time   : {held.mean():>13.1f} days")

    if PRINT_TRADES and len(tdf):
        print()
        print(tdf.to_string(index=False))
    print(line)


if __name__ == "__main__":
    main()
