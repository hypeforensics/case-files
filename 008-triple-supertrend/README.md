# Case 008: the Triple Supertrend strategy, before and after the video

A video from 17 April 2021 shows 100 trades on EUR/USD (1-hour): 56 wins, 44 losses, account +40%. We rebuilt the rules from its transcript and kept going until 31 December 2025.

| EUR/USD, 1% risk per trade | Trades | Win rate | Result |
|---|---|---|---|
| The video's 100 trades | 100 | 56% | +40% |
| Our rebuild, nine months before the video | 89 | 43.8% | +7.7% |
| Our rebuild, after the video to end 2025 | 548 | 38.9% | $10,000 → $7,981 |
| Our rebuild, 2010 to 2025 | 1,939 | 38.8% | −55.9% |

Break-even win rate with a 1.5x target: 40%. Of 182 nine-month windows, 61 made money (1% risk, compounded). No run of 100 trades reached 56 wins. Nine other markets (2016 to 2025): eight lost, gold made 4.8%.

## Run it
```bash
pip install -r requirements.txt
python download_data.py EURUSD 2010 2025   # repeat for the other pairs, 2016 2025
python triple.py
python after.py
python variants.py 0                        # 0 to 4: five readings of the rules
```

## Limits
- We can't see the original chart or trade list. We don't know why our rebuild differs from the video's 100 trades, and we don't claim its record is wrong.
- Parts of the rules are open to interpretation. All five readings lost money over 2010 to 2025. After the video, four lost and the best made 1.7%.
- Signals at the hourly close, entries at the next open, stops and targets checked on 1-minute candles, no swaps.
- The spread decides most of the loss. EUR/USD pays 1 pip per trade here ($7,981). With no spread the same trades end at about $9,937, with 0.5 pip at about $8,514, with 2 pips at about $6,406. Gold's +4.8% also depends on it.
- Buys and sells differ. After the video the 256 buys lost and the 292 sells about broke even.

Data: HistData.com (free, not redistributed here). Educational content, not financial advice.
