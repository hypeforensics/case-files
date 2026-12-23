# Case 018: buy fear, sell greed

The Crypto Fear & Greed Index (alternative.me, daily since 1 February 2018) runs from 0 to 100. The rule: below 25, put everything in Bitcoin; above 75, sell everything; in between, do nothing. Trades happen at the 00:00 UTC open of the reading's day, 0.1% fee per trade. End: the open of 22 December 2026.

| $10,000 on 1 February 2018 | Ends at |
|---|---|
| Bitcoin, just held | $43,900 |
| **Below 25 buy, above 75 sell** | **$7,500** |
| Marks moved by one point | $5,762 to $10,215 |
| Index's own label (25 counts as extreme fear) | $6,449 |
| 20 / 80 | $19,913 |
| Same rule, one day later | $6,863 |

Of 1,476 pairs of marks (10 to 45, 55 to 95), 29 beat holding. About half lost money.

**Eight exits.** Sold at $11,017 on 28 July 2020; the next extreme fear came on 16 May 2021 at $46,717. Four of the eight buybacks were cheaper than the sale (by 1%, 3%, 15% and 18%), four dearer. One day later, only two are cheaper.

**What the index follows.** On extreme-greed days Bitcoin was already up over the past 30 days 98% of the time; on extreme-fear days already down 86% of the time.

**Never selling.** One dollar on every extreme-fear day became $3.31 on average, one dollar on every day $2.71.

## Limits
- The result depends on the start. Of 84 starts (every 30 days, at least two years long), the rule beat holding in 20, all starting between February 2021 and November 2024. One day later: 10 of 84.
- Buying extreme fear did not beat buying every day for money put in from 2023 on.
- The 282 extreme-greed days form about a dozen separate episodes. After them the typical next month was +19.2% in 2020-21 and -2.8% in the other years.
- One coin, one index, no tax. We can't check whether past index values were ever revised.

```bash
pip install -r requirements.txt
python download_data.py
python check.py
python extra.py
```
Educational content, not financial advice.
