# Case 019: "miss the 10 best days and you lose more than half"

S&P 500 total return index (dividends included), daily closes, 4 January 1988 to 21 December 2026: 9,815 daily returns.

| $10,000 in January 1988 | Ends at |
|---|---|
| All days | $645,541 |
| Without the 10 best | $287,186 |
| Without the 10 worst | $1,551,685 |
| Without both | $690,309 |

**Where the best days are.** All ten came in three crashes: 2008-09 (six), March and April 2020 (three), April 2025 (one). On the close before each of them the index was 18.75% to 55% below its high. Seven of the ten worst days came in the first two of those crashes.

**How would you miss them?** Ten days dropped at random: typical cost 0.48% (100,000 draws). A 200-day average rule (out the day after the total return index closes below its average, back in after it closes above) skipped all ten best days and eight of the ten worst. On their own those 18 days cost 7%. The rule still ended at $301,603, less than half of holding, over 114 exits; 104 of 113 returns were at a higher level. Its worst fall was 25% instead of 55%.

## Limits
- Cash earns nothing and each switch costs 0.05%. With no fee the rule ends at $337,862; with 3% on cash, $382,782.
- The rule's result changes with the average: 100 days $117K, 150 $180K, 250 $287K, 300 $437K. All of them skipped all ten best days.
- With the price index as the signal instead of total return, it ends at $196,478.
- Other markets, prices only: the rule ended 6% ahead of holding on the Nasdaq, 14% on Bitcoin, 32% on the S&P 500 since 1928, and 20% behind on the Nikkei.
- One index, one country, one rule. Taxes not included.

```bash
pip install -r requirements.txt
python download_data.py
python best.py
python check.py
```
Data: Yahoo Finance (not redistributed here). Educational content, not financial advice.
