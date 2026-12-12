# Case #005: YouTube's 10 most viral trading strategies, one test

**The claims:** ten strategy videos with almost 14 million views combined ("86% win rate", "88.89% winning rate", "turned $1000 into $50000", "proven 100x", "130% in just 2 months", ...).
**Our test:** the same 20 markets and the same rules for all ten. Daily candles 2010 to November 2026 (the first 260 candles are warm-up, so results start in 2011; younger markets start later). Signal on the close, filled at the next day's open, 0.2% cost per round trip, long only, no leverage, the whole account in each trade, cash earns 0%. Opponent: buy and hold from the same day.

**Verdict: OVERHYPED.** In the 18 markets where buy and hold went up, 178 of 180 tests trailed buy and hold. The two exceptions were both Ethereum.

## Ranking (by the typical market = median of 20)
| # | Strategy | Channel | Win rate (closed trades) | Profit | Beat buy & hold | Typical market | Typical worst fall | Time in market | Exit rule |
|---|---|---|---|---|---|---|---|---|---|
| 1 | CCI + EMA 10/30 | Trader DNA | 25.4% of 1,221 | 18/20 | 3/20 | +152% | -40% | 37% | ours |
| 2 | DEMA 200 + Supertrend | TradingLab | 48.1% of 756 | 19/20 | 3/20 | +140% | -35% | 36% | video |
| 3 | Ichimoku cloud | Trade Pro | 44.7% of 1,034 | 16/20 | 2/20 | +123% | -30% | 28% | video |
| 4 | Donchian + 200 SMA | Trading Rush | 54.3% of 289 | 15/20 | 2/20 | +56% | -32% | 19% | video |
| 5 | RSI(10) pullback | Rayner Teo | 75.3% of 454 | 18/20 | 2/20 | +48% | -14% | 2.6% | video |
| 6 | MACD + 200 EMA | TradingLab | 50.5% of 537 | 13/20 | 2/20 | +47% | -33% | 22% | video |
| 7 | Stochastic + RSI + MACD | Data Trader | 49.7% of 511 | 13/20 | 2/20 | +27% | -41% | 23% | video |
| 8 | Bollinger + RSI | TradingLab | 67.5% of 209 | 15/20 | 1/20 | +19% | -30% | 6% | ours |
| 9 | Heikin Ashi + Stochastic | TradingLab | 39.1% of 1,268 | 11/20 | 2/20 | +6% | -26% | 8% | ours |
| 10 | Bollinger re-entry | Trade Pro | 45.5% of 1,969 | 1/20 | 1/20 | -28% | -38% | 2% | video |

Buy and hold, typical market: +2,001%. "Exit rule: ours" means the video gives no exit and we chose one (see below).

## The scoreboard
- 10 strategies × 20 markets = 200 tests. A strategy beat buy and hold in 20 of them.
- 18 of those 20 came in the two markets where buy and hold **lost** money: EUR/USD (−18%) and oil (USO, −56%). In 12 of the 20, the strategy lost money too, just less (e.g. MACD on EUR/USD −9%).
- The other 2: Ethereum. DEMA + Supertrend +2,865% and CCI +661%, vs buy and hold +258%.
- The highest win rate (RSI pullback, 75.3%) ranked 5th: average win +3.4%, average loss −3.6%, typically in the market under 3% of the time (median 2.6%). The lowest win rate (CCI, 25.4%) ranked 1st: average win +19.2%, average loss −2.6%.

## What differs from the videos (read this before you judge)
- **Timeframe:** five videos trade 15-minute, 30-minute or 1-hour charts (Bollinger re-entry, Stochastic + RSI + MACD and Donchian 30 min; DEMA + Supertrend 15 min on crypto; Ichimoku 1 hour). We tested daily candles.
- **Long only:** eight of the videos also go short. We did not.
- **Sizing:** the videos risk a fixed amount per trade, which with tight stops means leverage. We put the whole account in each trade, no leverage.
- **Our exits** (the video gives none): Bollinger + RSI sells at the middle band; Heikin Ashi sells on the first red Heikin Ashi candle, stop under the last 5 candles; CCI sells when EMA 10 crosses below EMA 30, stop under the last 10 candles (683 of its 1,221 closed trades ended at the stop).
- **DEMA + Supertrend** has no intraday stop here; it exits when the Supertrend flips on the close.
- **Cash at 0%:** paying 3% a year on cash moves the "beat buy and hold" count from about 20 to 21 (approximate side check, not in the published code; the flip is Bollinger re-entry on EUR/USD).
- **Data:** Yahoo Finance, split/dividend adjusted. About 120 EUR/USD candles have high/low values inconsistent with open/close (a Yahoo data issue); the effect is small.
- On faster charts, with shorting and leverage, these strategies might do better. We did not test that.

## 20 markets
SPY, QQQ, Apple, Microsoft, Amazon, Nvidia, Tesla, Google, Meta, JPMorgan, GLD, Bitcoin, Ethereum, EUR/USD, BIST 100, Turkish Airlines, Aselsan, Garanti BBVA, DAX, USO.

## Files
| File | What it does |
|---|---|
| `download_data.py` | Downloads the data from Yahoo Finance into `./data` (not included) |
| `backtest10.py` | All 10 strategies on 20 markets → `results10.json`, `trades10.csv` |
| `results10.json` | Per strategy and market: trades, win rate, return, buy and hold, worst fall, time in market |
| `trades10.csv` | Every trade: strategy, market, entry/exit date and price, return, exit reason |

```
pip install -r requirements.txt
python download_data.py
python backtest10.py
```
The numbers in the video and in `results10.json` come from a download made in early December 2026. Yahoo revises dividend adjustments, so a fresh download moves a few numbers slightly. In our own re-download test the changes were in Nvidia and some Turkish stocks: Ichimoku's typical market +123% → +122%, Bollinger re-entry 1,969 → 1,970 trades, Stochastic + RSI + MACD 49.7% → 49.8%, Donchian 54.3% → 54.4%. Every count in the verdict stayed the same: 178 of 180, the two Ethereum exceptions, and each strategy's beat and profit counts.

The source videos are linked in the YouTube description. Not financial advice. Hype Forensics is independent and not affiliated with any channel mentioned here.
