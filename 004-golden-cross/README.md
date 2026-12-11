# Case #004: The 200-day rule and the golden cross

**Claims:** "Stay above the 200-day moving average, get out below it" (often credited to Paul Tudor Jones), its monthly cousin the 10-month rule ("$100 in 1900 → about $5 million, vs about $2 million buy and hold"), and the golden cross (buy when the 50-day average crosses above the 200-day, sell on the death cross).
**Our tests:** 20 markets, daily candles 2010 to November 2026, plus the S&P 500 (SPY) since November 1993 and the 1987 crash. Signal on the close, filled at the next day's open, 0.2% cost per round trip, long only, no leverage, no stop.

| Claim | Verdict |
|---|---|
| The 200-day rule protects you in crashes | **TRUE** (smaller worst fall in 19 of 20 markets) |
| It makes you more money than holding | **FALSE** (beat buy and hold in 2 of 20) |
| Overall | **HALF TRUE**: it is insurance, and insurance has a premium |

## Corrections to the video
The numbers in this folder are right; a few lines in the video were less precise:
- **2:16 Treasury bill interest** applies to the long S&P test from 1993 only. In the 20-market test, cash earns 0%.
- **"2010 to November 2026"**: younger assets start later (Bitcoin 2015, Ethereum 2018, Meta 2013, Tesla 2011).
- **5:54 "In 17 or 18 of the 20 markets, all three versions fell behind":** each version trailed buy and hold in 17 or 18 markets (200-day 18, golden cross 17, 10-month 17); all three together trailed in 16.
- **4:18 "+16%" and "+24%"** use signal-day closes. At the next day's open, where the rule trades, the sale was 11% off the low and the buy-back 28% higher.
- **"12 times in five months"** counts every switch (6 exits + 6 entries); **"108 times"** counts round trips.
- **"19 out of 20" smaller worst fall** is for the 200-day rule. The 10-month rule: 15 of 20; golden cross: 14 of 20. In some markets the difference is small (Tesla −74% → −71%).
- **Jones' words** on screen are paraphrased from his 2014 interview in Tony Robbins' book, not a verbatim quote.
- **0:11 "$100 into 5 million"** refers to the monthly (10-month) version from 1900.

## 20 markets, 2010 – Nov 2026 (cash earns 0%)
SPY, QQQ, Apple, Microsoft, Amazon, Nvidia, Tesla, Google, Meta, JPMorgan, GLD, Bitcoin, Ethereum, EUR/USD, BIST 100, Turkish Airlines, Aselsan, Garanti BBVA, DAX, USO.

| Rule | Beat buy and hold | Smaller worst fall | Trades |
|---|---|---|---|
| 200-day rule (daily) | 2 / 20 | **19 / 20** | 1,105 |
| 10-month rule (monthly) | 3 / 20 | 15 / 20 | 287 |
| Golden cross, SMA 50/200 | 3 / 20 | 14 / 20 | 200 |
| Golden cross, EMA 50/200 | 3 / 20 | 16 / 20 | 196 |

- The golden cross beat 2,000 random-entry runs (same holding lengths) in 12 of 20 markets: close to a coin flip.
- Worst falls, buy and hold → 200-day rule: Meta −77% → −46%, Bitcoin −83% → −70%, oil −95% → −80% (see `ma200_results.json` for every market).

## S&P 500 since Nov 1993, the fair version (`spy_since_1993.py`)
Cash earns the 13-week T-bill rate while out of the market.

| $10,000 in Nov 1993 | Nov 2026 | Worst fall |
|---|---|---|
| Buy and hold | **$284,117** | −55% |
| Golden cross | $231,595 | −34% |
| 10-month rule | $189,229 | −25% |
| 200-day rule | $125,082 | −25% |

- The 200-day rule went in and out **108 times** in 33 years.
- 1987: the S&P 500 closed below its 200-day average on **October 15**, two trading days before Black Monday (−20.47% on October 19). The death cross came on November 5.
- We did not test 1900 – 1993; the viral 10-month result uses monthly data back to 1900, and different decades give different results.

## Files
| File | What it does |
|---|---|
| `download_data.py` | Downloads the data from Yahoo Finance into `./data` (not included) |
| `gc_backtest.py` | Golden cross, SMA and EMA, 20 markets + random-entry benchmark → `gc_results.json` |
| `ma200_backtest.py` | 200-day and 10-month rules, 20 markets + SPY → `ma200_results.json` |
| `spy_since_1993.py` | SPY since 1993 with T-bill interest, and the 1987 check → `spy93_tbill_results.json` |

```
pip install -r requirements.txt
python download_data.py
python gc_backtest.py
python ma200_backtest.py
python spy_since_1993.py
```

Yahoo occasionally revises history, so numbers can move slightly between downloads.
Not investment advice. We test claims; we do not sell signals.
