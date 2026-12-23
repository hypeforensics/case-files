# Case 021: Time Machine

A free trading game. It drops you on a hidden day in a hidden crypto market. You trade candle by candle, then it shows you the date and compares you with 1,000 coin flippers who entered at the same moments, with the same stop and target.

**To play:** download this folder and double-click `app/index.html`. No account and nothing to install. You need an internet connection, because prices are loaded from Binance's public data. It is a practice game: no real orders, no real money.

Buy, sell, limit and stop orders, risk per trade, stop and target, fees, 15 minute to 4 hour candles.

**Three charts:** each side chart has its own candle size (15 minutes, 1 hour, 4 hours, 1 day) and its own market. A is the market you trade. B, C and D are other hidden markets from the same days, to look at only; their names are shown at the end. Drag the lines between the charts to resize them. The side charts never use a candle later than the one you are on. They need a window at least 1,300 pixels wide.

Keys: B buy, S sell, X close, H close half, E break-even, Space play, right arrow one candle, C hide the panels, M one or three charts.

## The three rounds in the video
Picked because they were dramatic, not at random. Times are UTC. Stop 1.5 ATR, target twice the stop, fee 0.05% each way.

| Moment | Price | Buy | Sell |
|---|---|---|---|
| BTC, 12 March 2020, 10:15 | $7,302 | stopped in 15 min | target in 30 min |
| BTC, 11 January 2024, 15:15 | $48,039 | stopped in 30 min | target in 45 min |
| SOL, 8 November 2022, 15:15 | $27.49 | stopped in 15 min | stopped in 60 min |

Enter the third one 15 minutes earlier or later and the buyer wins.

## Luck or skill
8,100 random entries on 405 random days in 7 coins, same stop, target and fee.

| Trades | Coin flippers in profit | A trader who picks the better side 60% of the time beats at least 950 of 1,000 coin flippers |
|---|---|---|
| 5 | 49.6% | not tested |
| 10 | 42.2% | 13.5% |
| 20 | 33.2% | 19.3% |
| 50 | 22.1% | 32.0% |
| 100 | 14.5% | 49.8% |
| 200 | 7.0% | 77.0% |
| 500 | 0.8% | 98.3% |

## Limits
- Seven large coins and one stop and target setting. With a target equal to the stop, about 24% of coin flippers are in profit after 20 trades; with three times the stop, about 39%.
- Without fees about half of the coin flippers are in profit after 20 trades. With 0.1% each way, about 17%.
- "Skill" here means only one thing: picking the better side 60% of the time.
- If a candle touches both the stop and the target, it counts as a stop.

```bash
node experiment.js
```
Data: Binance public market data (not redistributed here). Font: Archivo, SIL Open Font License. Educational content, not financial advice.
