# Case 020: day shift, night shift

SPY, 1 February 1993 to 22 December 2026, 8,532 trading days. Day = open to close. Night = previous close to open, with dividends (a share goes ex-dividend at the open).

| $10,000 | Ends at |
|---|---|
| Night only | $263,955 |
| Day only | $11,515 |
| Held all the time | $303,937 |
| Night only, without dividends | $144,032 |

Night had the better year in 24 of 34 calendar years. The day account's low was $4,057 in March 2009. Deepest falls: night 33%, day 69%, holding 55%.

**Fees.** Night only means 17,064 trades. At 0.01% per trade it ends at $47,934, at 0.02% at $8,702. Break-even is close to 0.019%.

**The opening price.** The test sells at the opening price in the data. If you get 0.01% less every morning, night ends at $112,453 and day at $27,028. At 0.02% less, day wins: $63,447 against $47,904.

| Other funds, no fees | Night | Day | Held |
|---|---|---|---|
| QQQ (from 1999) | $365,757 | $4,264 | $155,962 |
| IWM (from 2000) | $288,972 | $2,839 | $82,034 |
| GLD (from 2004) | $85,490 | $8,689 | $74,286 |
| DIA (from 1998) | $81,042 | $14,201 | $115,087 |
| EFA (from 2001) | $12,411 | $36,760 | $45,623 |
| TLT (from 2002) | $11,214 | $20,362 | $22,835 |

## Limits
- We can't show that anyone could trade at the opening prices in this data.
- From 2010 the gap is smaller: night 4.3 times, day 2.0 times, holding 8.8 times.
- Starting in 1997, 1998 or 1999, night only beat holding SPY, before fees.
- No taxes. The test doesn't explain why the night did better.

```bash
pip install -r requirements.txt
python download_data.py
python night.py
python check.py
```
Data: Yahoo Finance (not redistributed here). Educational content, not financial advice.
