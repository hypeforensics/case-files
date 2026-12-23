# Case 012: the best hour of the week to hold Bitcoin

Ranked on 2018 to 2021, checked on 2022 to 2025. One hour = buy at its open, sell at its close. BTC/USDT, Binance, UTC.

| Hour | Rank before | Total before | Rank after | Total after | After, with 0.2% round-trip fee |
|---|---|---|---|---|---|
| Sat 00:00 | 1 | +51.5% | 17 of 168 | +11.7% | −26.5% |
| Mon 00:00 | 2 | +46.8% | 167 of 168 | −20.7% | −47.9% |
| Sun 21:00 | 3 | +43.4% | 158 of 168 | −12.3% | −42.3% |

- Correlation between the two periods' hourly averages: −0.03.
- Shuffling the hours inside each week 2,000 times: the best meaningless hour typically shows +0.17% per week (real: +0.20%); 13.9% of shuffles did at least as well.
- **What held up better:** hour of the day alone. 21:00 and 22:00 UTC stayed in the top third in all three splits, but the average is small (21:00: 0.01% a day in 2022 to 2025, 0.03% in the best split; 22:00: 0.045% in 2022 to 2025), and a 0.2% round-trip fee is several times larger.

## Limits
One coin, one exchange, one-hour holds. 2026 data ends on 22 December.

```bash
pip install -r requirements.txt
python download_data.py
python almanac.py
```
Data: Binance public market data (not redistributed here). Educational content, not financial advice.
