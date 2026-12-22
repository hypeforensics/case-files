import yfinance as yf
import pandas as pd
import numpy as np

# ============================================================
# 1. Download data
# ============================================================
ticker = "BTC-USD"
start_date = "2018-01-01"
end_date = "2025-12-31"

df = yf.download(ticker, start=start_date, end=end_date, progress=False, auto_adjust=True)

# Handle yfinance MultiIndex columns (newer versions)
if isinstance(df.columns, pd.MultiIndex):
    df.columns = df.columns.get_level_values(0)

df = df[["High", "Low", "Close"]].dropna().copy()

# ============================================================
# 2. Supertrend indicator (ATR period=10, multiplier=3)
# ============================================================
period = 10
multiplier = 3.0

high = df["High"].values
low = df["Low"].values
close = df["Close"].values
n = len(df)

# True Range
tr = np.maximum(
    high - low,
    np.maximum(
        np.abs(high - np.roll(close, 1)),
        np.abs(low - np.roll(close, 1))
    )
)
tr[0] = high[0] - low[0]  # first bar has no previous close

# ATR using Wilder's smoothing (EMA with alpha = 1/period)
atr = pd.Series(tr).ewm(alpha=1/period, adjust=False).mean().values

# Basic bands
hl2 = (high + low) / 2.0
basic_upper = hl2 + multiplier * atr
basic_lower = hl2 - multiplier * atr

# Final bands and trend direction
final_upper = np.zeros(n)
final_lower = np.zeros(n)
trend = np.zeros(n, dtype=int)  # +1 = uptrend (green), -1 = downtrend (red)

final_upper[0] = basic_upper[0]
final_lower[0] = basic_lower[0]
trend[0] = -1  # start bearish, consistent with TradingView

for i in range(1, n):
    # Final upper band: can only move down while close stays below it
    if basic_upper[i] < final_upper[i-1] or close[i-1] > final_upper[i-1]:
        final_upper[i] = basic_upper[i]
    else:
        final_upper[i] = final_upper[i-1]

    # Final lower band: can only move up while close stays above it
    if basic_lower[i] > final_lower[i-1] or close[i-1] < final_lower[i-1]:
        final_lower[i] = basic_lower[i]
    else:
        final_lower[i] = final_lower[i-1]

    # Trend flip logic
    if trend[i-1] == -1:
        # Was bearish: flip to bullish if close breaks above final upper band
        trend[i] = 1 if close[i] > final_upper[i] else -1
    else:
        # Was bullish: flip to bearish if close breaks below final lower band
        trend[i] = -1 if close[i] < final_lower[i] else 1

df["trend"] = trend

# ============================================================
# 3. Backtest: long-only, buy on green flip, sell on red flip
# ============================================================
initial_capital = 10_000.0
cash = initial_capital
position = 0.0  # amount of BTC held
entry_price = 0.0
trades = []

for i in range(1, n):
    signal = trend[i]
    prev_signal = trend[i-1]
    price = close[i]

    # Buy when Supertrend turns green (flip from -1 to +1)
    if prev_signal == -1 and signal == 1 and position == 0:
        position = cash / price
        entry_price = price
        cash = 0.0

    # Sell when Supertrend turns red (flip from +1 to -1)
    elif prev_signal == 1 and signal == -1 and position > 0:
        cash = position * price
        exit_price = price
        pnl_pct = (exit_price - entry_price) / entry_price
        trades.append({
            "entry_price": entry_price,
            "exit_price": exit_price,
            "pnl_pct": pnl_pct,
        })
        position = 0.0

# If still holding at the end, mark-to-market (do not count as closed trade)
if position > 0:
    final_balance = position * close[-1]
else:
    final_balance = cash

# ============================================================
# 4. Metrics
# ============================================================
num_trades = len(trades)
win_rate = (sum(1 for t in trades if t["pnl_pct"] > 0) / num_trades * 100) if num_trades > 0 else 0.0
total_return = (final_balance - initial_capital) / initial_capital * 100

print(f"Ticker: {ticker}")
print(f"Period: {start_date} to {end_date}")
print(f"Supertrend: ATR({period}), multiplier={multiplier}")
print("-" * 50)
print(f"Total Return:   {total_return:.2f}%")
print(f"Win Rate:       {win_rate:.2f}%")
print(f"Number of Trades: {num_trades}")
print(f"Final Balance:  ${final_balance:,.2f}")