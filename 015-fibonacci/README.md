# Case 015: the golden ratio against 71 whole numbers

A swing is a confirmed low (price closes 3 x ATR above it) and the highest price since. As price falls back, every whole percent from 20% to 90% of the swing, plus 61.8%, gets one test per swing high: does price move 10% of the swing back up before it moves the same distance further down? Falling swings are tested upside down. 20 markets, daily, to the end of 2025.

| Level | Bounced first |
|---|---|
| 43% | 41.0% |
| 52% | 41.5% |
| 57% | 40.7% |
| **61.8%** (2,505 tests) | **39.0%** |
| 66% | 38.7% |
| Neighbours, 55 to 68% | 39.7% |
| All 71 whole percents | 38.4% to 42.0% |
| 61.8% on shuffled markets (200 runs) | 38.9% |

A day that touches both sides counts as no bounce, which is why everything sits below 50%.

**The full trade** (buy at 61.8%, stop at the old low, target at the old high) needs 38.2% wins. Buying rises won 43.4% (1,102 trades), but the same buy won 45.9% on shuffled markets, so the edge looks like rising markets, not the level. Selling falls won 32.2% (1,388 trades).

## Limits
- The rank of 61.8% (68th of 72) is noise: gaps this small move with every detail of the rule. In nine versions it ranked between 28th and 70th. Hourly Bitcoin: 49th.
- Real markets bounce a little more often than shuffled ones at most levels, so do not read the 61.8% comparison as "price has no memory at all".
- Hand-drawn swings and Fibonacci combined with other signals were not tested. No fees.

```bash
pip install -r requirements.txt
python download_data.py          # daily data; check.py also wants btc_1h.csv (hourly BTCUSDT: t,o,h,l,c) next to it
python fib.py
python check.py
```
Data: Yahoo Finance and Binance, not redistributed here. Educational content, not financial advice.
