# Case 014: copy last year's best trading bot

Up to 2,600 bots: 65 rule settings (moving-average cross, breakout, momentum, RSI), long only and long/short, on 20 markets. Every year from 2010 to 2024 the best one is copied for the following year.

| Year | Champion | That year | Next year | Next year's rank |
|---|---|---|---|---|
| 2010 | CLF, RSI 5 20/90, long/short | +96.3% | -12.5% | 1,534 of 2,080 |
| 2011 | TSLA, RSI 14 30/70, long/short | +133.8% | +55.2% | 30 of 2,210 |
| 2012 | CLF, RSI 14 30/50, long/short | +177.4% | -40.9% | 2,169 of 2,210 |
| 2013 | TSLA, MA 5/200, long only | +344.1% | +48.6% | 45 of 2,340 |
| 2014 | CLF, RSI 5 10/70, long/short | +244.2% | +116.5% | 10 of 2,340 |
| 2015 | CLF, RSI 14 20/50, long/short | +201.8% | -94.3% | 2,462 of 2,470 |
| 2016 | CLF, RSI 2 30/90, long only | +471.1% | +7.5% | 964 of 2,470 |
| 2017 | BTC-USD, MA 10/20, long only | +1397.3% | -45.8% | 2,368 of 2,470 |
| 2018 | ETH-USD, Breakout 20/5, long/short | +391.5% | +21.7% | 428 of 2,600 |
| 2019 | BTC-USD, MA 30/100, long/short | +229.8% | -5.0% | 1,730 of 2,600 |
| 2020 | TSLA, RSI 14 30/90, long/short | +2066.3% | +30.7% | 339 of 2,600 |
| 2021 | ETH-USD, Momentum 120, long/short | +551.4% | +23.2% | 304 of 2,600 |
| 2022 | ETH-USD, RSI 14 20/70, long/short | +479.9% | -51.5% | 2,506 of 2,600 |
| 2023 | NVDA, MA 20/150, long only | +239.0% | +171.2% | 5 of 2,600 |
| 2024 | NVDA, MA 10/100, long/short | +184.2% | -12.8% | 2,013 of 2,600 |

**$10,000, compounded over 15 years (2011 to 2025)**

| What you follow | Ends with |
|---|---|
| Last year's champion | $1,817 |
| ... without its worst year (2016) | $32,029 |
| ... without its best year (2024) | $670 |
| Best bot of the last three years (13 years only) | $3,615 |
| Top 10, equal split | $16,843 (ties: $10,200 to $50,300) |
| Top 100, equal split | $102,388 |
| All bots, equal split | $25,865 |
| S&P 500 (SPY, dividends included), held | $70,887 |

The champion was up in 8 of the 15 following years, and so was the top 100. No champion finished first again the year after.

## How fragile are these numbers?
| Bots trade at | Champion | Best of 3 years | Top 100 | Champion's years up |
|---|---|---|---|---|
| the same close that gives the signal (the code here) | $1,817 | $3,615 | $102,388 | 8 of 15 |
| the next open | $1,780 | $4,476 | $123,253 | 6 of 15 |
| the next close | $95 | $32,217 | $153,786 | 4 of 15 |

In all three, no champion finished first again and copying it lost most of the money. The rest moves a lot, so do not read the exact figures as precise. When bots tie for first, the first in the list is copied: 18 tied in 2013, which alone could put $1,817 anywhere from $867 to $1,893. Short positions are reset to 100% every day; a short left untouched through 2016 would have lost more than the whole stake.

## Limits
These are rule bots, not people. The 20 markets include some that are famous today because they did so well (Tesla, Nvidia, Bitcoin), which helps the top 100 most. Fees are 0.1% per side when a bot changes position; switching between bots, tax and the cost of borrowing shares are not included.

```bash
pip install -r requirements.txt
python download_data.py
python copy_champion.py
```
Data: Yahoo Finance (not redistributed here). Educational content, not financial advice.
