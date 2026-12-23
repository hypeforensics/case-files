# Case 011: "Just hold." For how long?

One ring = one month after the purchase. Dark = the month's last close is below the purchase price.

| Bought at the close on | Months so far | Dark | First close back at the price |
|---|---|---|---|
| Bitcoin, 6 Oct 2025 | 15 | 15 | not yet (22 Dec 2026) |
| Bitcoin, 16 Dec 2017 | 109 | 38 | 30 Nov 2020 |
| Nasdaq Composite, 10 Mar 2000 | 322 | 192 | 23 Apr 2015 |
| S&P 500, 16 Sep 1929 | 1,168 | 301 | 22 Sep 1954 |
| Nikkei 225, 29 Dec 1989 | 444 | 418 | 22 Feb 2024 |

**Not cherry-picked:** the S&P 500 bought at every month end from December 1927 to November 2016 (1,068 purchases). Median time to the last dark month: 24 months. 19.9% still had a dark month after year ten. Counting every ring up to today, 4.8% are dark.

**Buying the same amount every month from the same day:** Nikkei 246 dark months, Nasdaq 55. Here dark means the pile is worth less than everything paid in. It is new money every month, not one sum split up; `spread.py` also has 12- and 60-month versions.

## Limits
Prices only: no dividends, no inflation, local currency. Dividends shorten most waits (S&P 1929: about 15 years on Shiller's monthly averages), inflation lengthens them.

```bash
pip install -r requirements.txt
python download_data.py
python rings.py
python spread.py
```
Data: Yahoo Finance, Robert Shiller via datahub (not redistributed here). Educational content, not financial advice.
