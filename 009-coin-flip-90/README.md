# Case 009: a 91% win rate from a coin flip

Heads, buy. Tails, sell. Take profit 10 pips, stop loss 110 pips. 1,000 simulated traders on every 1-minute EUR/USD candle from 2016 to 2025, 1 pip spread.

| Target / stop (pips) | Win rate, average | Traders in profit |
|---|---|---|
| 10 / 110 | 90.97% | 9 of 1,000 |
| 10 / 10 | 44.89% | see `results.json` |
| 110 / 10 | 7.34% | see `results.json` |

With 10 / 110, each trader took about 5,800 trades. The lowest win rate was 89.95%, the highest 91.96%. The average result was −5,100.7 pips. Longest winning streak: 70 on average, 132 at most.

## Run it
```bash
pip install -r requirements.txt
python download_data.py EURUSD 2016 2025
python coin_flip.py
```

## Limits
- One pair and one fixed spread. If one candle touches both levels, it counts as a loss.
- The run without spread is in `results.json` too, but it is sensitive to noise in the 1-minute data, so we draw no conclusion from it.

Data: HistData.com (free, not redistributed here). Educational content, not financial advice.
