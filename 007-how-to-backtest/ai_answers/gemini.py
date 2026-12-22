import numpy as np
import pandas as pd
import yfinance as yf


def compute_supertrend(
    df: pd.DataFrame, atr_period: int = 10, multiplier: float = 3.0
) -> pd.DataFrame:
    """Compute Supertrend indicator, bands, and trend direction (1=green, -1=red)."""
    out = df.copy()

    high = out["High"]
    low = out["Low"]
    close = out["Close"]

    # True Range (TR) and Wilder's ATR
    prev_close = close.shift(1)
    tr = pd.concat(
        [
            high - low,
            (high - prev_close).abs(),
            (low - prev_close).abs(),
        ],
        axis=1,
    ).max(axis=1)

    atr = tr.ewm(alpha=1.0 / atr_period, adjust=False, min_periods=atr_period).mean()

    hl2 = (high + low) / 2.0
    basic_upper = hl2 + multiplier * atr
    basic_lower = hl2 - multiplier * atr

    n = len(out)
    final_upper = np.full(n, np.nan, dtype=float)
    final_lower = np.full(n, np.nan, dtype=float)
    supertrend = np.full(n, np.nan, dtype=float)
    direction = np.zeros(n, dtype=int)  # 1 = uptrend (green), -1 = downtrend (red)

    start_idx = atr_period
    if start_idx >= n:
        raise ValueError("Not enough data points for the requested ATR period.")

    final_upper[start_idx] = basic_upper.iloc[start_idx]
    final_lower[start_idx] = basic_lower.iloc[start_idx]
    direction[start_idx] = 1 if close.iloc[start_idx] >= final_upper[start_idx] else -1
    supertrend[start_idx] = (
        final_lower[start_idx] if direction[start_idx] == 1 else final_upper[start_idx]
    )

    for i in range(start_idx + 1, n):
        c_prev = close.iloc[i - 1]
        c_curr = close.iloc[i]
        bu = basic_upper.iloc[i]
        bl = basic_lower.iloc[i]
        fu_prev = final_upper[i - 1]
        fl_prev = final_lower[i - 1]

        final_upper[i] = bu if (bu < fu_prev or c_prev > fu_prev) else fu_prev
        final_lower[i] = bl if (bl > fl_prev or c_prev < fl_prev) else fl_prev

        prev_st = supertrend[i - 1]
        prev_dir = direction[i - 1]

        if prev_dir == -1 and c_curr > final_upper[i]:
            direction[i] = 1
        elif prev_dir == 1 and c_curr < final_lower[i]:
            direction[i] = -1
        else:
            direction[i] = prev_dir

        supertrend[i] = final_lower[i] if direction[i] == 1 else final_upper[i]

    out["ATR"] = atr
    out["Supertrend"] = supertrend
    out["Direction"] = direction
    return out


def backtest_supertrend_long_only(
    ticker: str = "BTC-USD",
    start: str = "2018-01-01",
    end: str = "2025-12-31",
    atr_period: int = 10,
    multiplier: float = 3.0,
    initial_capital: float = 10_000.0,
) -> dict:
    # yfinance end date is exclusive, so add 1 day to include 2025-12-31
    end_inclusive = (pd.to_datetime(end) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")

    data = yf.download(
        ticker,
        start=start,
        end=end_inclusive,
        interval="1d",
        auto_adjust=False,
        progress=False,
    )

    if data.empty:
        raise RuntimeError(f"No data downloaded for {ticker}.")

    # Handle newer yfinance MultiIndex columns if present
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)

    data = data[["Open", "High", "Low", "Close"]].dropna().copy()
    data = compute_supertrend(data, atr_period=atr_period, multiplier=multiplier)

    cash = initial_capital
    shares = 0.0
    entry_price = 0.0
    trades = []

    # Signals are detected on bar i close; orders execute at bar i+1 open to avoid lookahead bias.
    for i in range(atr_period + 1, len(data) - 1):
        prev_dir = data["Direction"].iloc[i - 1]
        curr_dir = data["Direction"].iloc[i]
        next_open = float(data["Open"].iloc[i + 1])
        next_date = data.index[i + 1]

        # Turned green (uptrend) -> Buy all-in
        if prev_dir != 1 and curr_dir == 1 and shares == 0.0:
            shares = cash / next_open
            entry_price = next_open
            entry_date = next_date
            cash = 0.0

        # Turned red (downtrend) -> Sell entire position
        elif prev_dir != -1 and curr_dir == -1 and shares > 0.0:
            exit_price = next_open
            proceeds = shares * exit_price
            pnl = proceeds - (shares * entry_price)
            trades.append(
                {
                    "entry_date": entry_date,
                    "exit_date": next_date,
                    "entry_price": entry_price,
                    "exit_price": exit_price,
                    "pnl": pnl,
                    "win": pnl > 0,
                }
            )
            cash = proceeds
            shares = 0.0
            entry_price = 0.0

    # Mark-to-market final balance at last available close
    final_close = float(data["Close"].iloc[-1])
    final_balance = cash + (shares * final_close)

    total_return_pct = ((final_balance - initial_capital) / initial_capital) * 100.0
    num_trades = len(trades)
    wins = sum(1 for t in trades if t["win"])
    win_rate_pct = (wins / num_trades * 100.0) if num_trades > 0 else 0.0

    return {
        "total_return_pct": total_return_pct,
        "win_rate_pct": win_rate_pct,
        "num_trades": num_trades,
        "final_balance": final_balance,
        "open_position_shares": shares,
    }


if __name__ == "__main__":
    results = backtest_supertrend_long_only(
        ticker="BTC-USD",
        start="2018-01-01",
        end="2025-12-31",
        atr_period=10,
        multiplier=3.0,
        initial_capital=10_000.0,
    )

    print(f"Total Return:     {results['total_return_pct']:.2f}%")
    print(f"Win Rate:         {results['win_rate_pct']:.2f}%")
    print(f"Number of Trades: {results['num_trades']}")
    print(f"Final Balance:    ${results['final_balance']:,.2f}")
