# Case #001: "BEST MACD Trading Strategy [86% Win Rate]"

**Claim:** a MACD + 200 EMA strategy with an 86% win rate, from a viral video with 4.6M+ views.
**What we found:** the 86% figure never appears inside the original video (only in its title), and no backtest is shown.
**Our test:** 20 markets, daily candles, 2010–2025 (later start for Bitcoin, Ethereum, Meta and Tesla), real costs, no hindsight.

## Verdict: OVERHYPED

| | Result |
|---|---|
| Trades | 697 |
| Win rate | **45%** (claimed: 86%) |
| Markets reaching 86% | 0 / 20 |
| Average result per trade | +0.08R (slightly positive, very small) |
| Markets where the strategy made money (1% risk per trade) | 12 / 20 |
| Markets where it beat buy & hold | 2 / 20 |
| Original video's stop (below the 200 EMA) | 569 trades, **47%** win rate |

The strategy is not useless: it has a small positive edge in some markets. But 86% does not show up in any of the 20 markets, and simply holding the asset beat it almost everywhere.

## Notes on the video
The numbers in this folder are right; a few lines in the video were less precise:
- **"15 years, 2010–2025"** applies to most markets. Bitcoin (2015), Ethereum (2018), Meta (2013) and Tesla (2011) have shorter histories.
- **Strategy vs buy and hold:** the strategy risks 1% of the account per trade and sits in cash most of the time, so its returns are not directly comparable to fully invested buy and hold.
- **"Made around 10% at best"** (5:08): the best was Apple at 13%.
- **0.3R target, 77%:** that version made 897 trades, not 697 (shorter trades free up more entries).
- **Break-even at 40%** is before costs; with the 0.2% cost it is slightly higher.
- A trade still open at the end of the data is not counted.

## Rules we tested
- **Long:** close above the 200 EMA, MACD line crosses above the signal line **below zero**
- **Short:** close below the 200 EMA, MACD line crosses below the signal line **above zero**
- **Stop:** lowest low of the last 10 candles (`backtest.py`) or just below the 200 EMA as in the original video (`backtest_original_stop.py`)
- **Target:** 1.5 × risk
- **Entry:** open of the next candle after the signal (no look-ahead)
- **Cost:** 0.2% round trip per trade
- Not tested: the video's "support/resistance" filter. Where a support level is drawn depends on the person, so it can't be coded objectively. Another public test of that filter reported no difference.

## Results by market

| Market | Trades | Win rate | Avg per trade | Strategy (1% risk/trade) | Buy & hold | Win rate, original stop |
|---|---|---|---|---|---|---|
| Nasdaq 100 (QQQ) | 28 | 75% | +0.83R | +26% | +1,292% | 72% |
| Apple | 29 | 59% | +0.43R | +13% | +2,842% | 64% |
| Meta | 21 | 57% | +0.40R | +9% | +2,298% | 58% |
| Amazon | 35 | 54% | +0.32R | +12% | +2,831% | 38% |
| S&P 500 (SPY) | 28 | 54% | +0.29R | +8% | +673% | 44% |
| Bitcoin | 30 | 53% | +0.31R | +9% | +33,834% | 54% |
| JPMorgan | 39 | 51% | +0.24R | +10% | +1,183% | 38% |
| Garanti BBVA | 43 | 51% | +0.25R | +11% | +2,307% | 58% |
| Microsoft | 35 | 46% | +0.11R | +4% | +2,461% | 42% |
| Google | 33 | 45% | +0.10R | +3% | +1,979% | 52% |
| Nvidia | 43 | 44% | +0.08R | +3% | +72,372% | 47% |
| Aselsan | 37 | 43% | +0.03R | +1% | +59,126% | 43% |
| Gold (GLD) | 47 | 40% | -0.08R | -4% | +207% | 35% |
| BIST 100 | 30 | 40% | -0.04R | -1% | +1,492% | 53% |
| Oil (USO) | 46 | 39% | -0.07R | -3% | -75% | 32% |
| EUR/USD | 39 | 38% | -0.23R | -9% | -15% | 54% |
| Turkish Airlines | 35 | 37% | -0.10R | -4% | +6,309% | 46% |
| Tesla | 32 | 34% | -0.16R | -5% | +27,242% | 39% |
| DAX | 38 | 29% | -0.34R | -12% | +281% | 44% |
| Ethereum | 29 | 28% | -0.33R | -9% | +476% | 22% |

## How to get any win rate you want
Win rate depends heavily on where you put the target. Same entries, different targets (all 20 markets):

| Target | Win rate | Avg per trade |
|---|---|---|
| 0.3R | 77% | -0.041R |
| 0.5R | 68% | -0.022R |
| 1.0R | 55% | +0.052R |
| 1.5R | 45% | +0.081R |
| 2.0R | 41% | +0.184R |
| 3.0R | 33% | +0.291R |

A tiny target pushes the win rate up while the average trade turns negative: you win more often and lose more money.
Picking a lucky period works too: in Nasdaq 100, 14 consecutive trades won 93%, while all 28 trades won 75%.

## Run it
```bash
pip install -r requirements.txt
python backtest.py                 # -> results.json
python backtest_original_stop.py   # -> results_original_stop.json
```
Data is downloaded from Yahoo Finance at run time (yfinance), so numbers can move slightly if Yahoo revises its history.

*Educational content, not financial advice.*
