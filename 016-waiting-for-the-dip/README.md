# Case 016: waiting for the dip

You have the money today and wait for the first close D% below the highest close since you started waiting. Every trading day from 1950 to December 2026 is one starting day (19,365). What do you pay, compared with buying at the first day's close?

| S&P 500 since 1950 | Paid less | Paid more | Still waiting | Median price paid | Median wait |
|---|---|---|---|---|---|
| 5% dip | 54.9% | 45.0% | 0.0% | 0.99x | 11 weeks |
| 10% dip | 45.3% | 54.5% | 0.2% | 1.02x | 10 months |
| 20% dip | 35.7% | 58.2% | 6.1% | 1.11x | 3.3 years |
| 30% dip | 30.7% | 60.5% | 8.9% | 1.33x | 6.1 years |

Medians cover the buyers who got their dip. Unluckiest start for the 20% dip: December 4, 1987, bought on March 12, 2001 at 5.27x. The fall of October 1990 stopped at 19.92%; a 19.9% trigger would have paid 1.32x.

Other series, 20% dip: Nasdaq since 1971, 58.2% paid more. S&P 500 since 1928, 54.2%. Nikkei since 1990, 61.1% paid **less**. Bitcoin since 2014, 55.3% paid less. With dividends in the index and interest on the waiting cash (long bond yield, 1988 on), 54.8% paid more.

## Limits
- Overlapping starts share the same crashes: only eleven separate falls of 20% from a record since 1950. This is history, not odds.
- Buying at the next close or using only month-end prices gives 61% and 63%. The share moves between 50% and 63% with the start year.
- "Dip" means below the highest close since you started. If you mean 20% below the price on your first day, everyone who buys pays less by definition, but about two thirds never get to buy.
- No tax, no fees.

```bash
pip install -r requirements.txt
python download_data.py
python dip.py
```
Data: Yahoo Finance and Robert Shiller's series (datahub mirror), not redistributed here. Educational content, not financial advice.
