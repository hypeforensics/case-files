# Case #003: "Buy at RSI 30, sell at 70"

**Claims:** the most taught RSI rule, and the viral "91% win rate" Triple RSI strategy.
**Our tests:** 20 markets, daily candles 2010 to November 2026, entries and exits at the next day's open, 0.2% cost per trade, no look-ahead. Plus companies that crashed (Citigroup, AIG), the Nasdaq 100 in 1999-2009, and stop losses from 5% to 30%.

| Claim | Verdict |
|---|---|
| Buy when RSI(14) closes below 30, sell when it closes above 70 | **OVERHYPED** |
| "91% win rate" Triple RSI on the S&P 500 since 1993 (Quantified Strategies, post on X with ~76K views) | **OVERHYPED** (the win rate is real; the returns are not) |

## Corrections to the video
The numbers in this folder are right; a few lines in the video said them less precisely:
- **0:08** The classic rule won 254 of 304 closed trades (83.6%). Ten of the 314 trades were still open at the end.
- **0:25** The $10,000-to-about-$300 example is a separate AIG stress test of the classic rule, not part of the 20-market test.
- **3:18** The rule beat 1,998 of 2,000 random runs on SPY, 1,995 on QQQ and all 2,000 on the DAX (not "every run" on all three).
- **4:49** Counting all trades at the end of the test, the win rate fell from 81.85% without a stop to 31.07% with the 5% stop.
- **6:16** We did not reproduce 91% exactly. The published rules gave 78%. Connors' version gave 89% at the close before costs, and 79% at the next open with costs.
- **Title** "It Still Lost" means it trailed buy and hold in 18 of 20 markets; it made money in 17 of 20.
- **7:19 English captions** said "175"; the narration says "84 and 91". Fixed.

## Claim 1: RSI 30/70 (`rsi_backtest.py`)
20 markets: SPY, QQQ, Apple, Microsoft, Amazon, Nvidia, Tesla, Google, Meta, JPMorgan, GLD, Bitcoin, Ethereum, EUR/USD, BIST 100, Turkish Airlines, Aselsan, Garanti BBVA, DAX, USO.

| | Result |
|---|---|
| Trades (closed) | 314 (304) |
| Win rate, closed trades | **84%** (254 of 304; 82% counting the 10 open trades at their end value) |
| Average win / average loss | +15.7% / **-16.8%** |
| Markets with a profit | 17 / 20 |
| Markets where the rule beat buy and hold | **2 / 20** (DAX, and oil where it lost less) |
| Markets where it beat the median of 2,000 random-entry runs | 13 / 20 (SPY 1,998, QQQ 1,995 and DAX all 2,000 of 2,000 runs) |
| Time in the market | about one third |
| $10,000 in SPY, 2010 | rule ≈ $36K, buy and hold ≈ $88K |
| Nvidia | rule +44%, buy and hold +49,389% |

Random entries use the same number of trades and the same holding times as the rule, on random days. On big stock indexes the rule really does beat chance; it still loses to owning the market, because it sells strong markets at 70 and waits months for the next dip.

**Survivors.** The 20 markets all survived and went up. Without a stop loss, the only exit is RSI 70:
- Citigroup: bought February 2007, sold August 2009, **-92%** in one trade
- AIG: bought October 2007, held 17 months, **-97%**
- Nasdaq 100, 1999-2009: rule -60%, buy and hold -17%

## Stop losses (`stop_test.py`)
Fixed stop below the entry price; a gap below the stop fills at that day's open.

| Stop | Trades | Win rate | Stops hit | Beat buy and hold | Citigroup worst trade | Citigroup total | AIG total |
|---|---|---|---|---|---|---|---|
| none | 314 | 82%* | 0 | 2 | -92% | -72% | -91% |
| 5% | 692 | 31% | 473 | 1 | -10% | -55% | -91% |
| 10% | 529 | 50% | 258 | 0 | -18% | +44% | -78% |
| 15% | 439 | 62% | 156 | 2 | -34% | +4% | -24% |
| 20% | 402 | 70% | 106 | 2 | -34% | -52% | +14% |
| 30% | 358 | 77% | 51 | 1 | -36% | -41% | +7% |

*including trades still open at the end; 84% on closed trades.
A tight stop removes the disaster and the win rate with it. No setting wins often, stays safe and beats holding.

## Claim 2: "91% win rate" Triple RSI (`triple_rsi.py`)
- **As written on the page** (SPY 1993-2026, at the close, no costs): 41 trades, 78%. It does not reproduce the claim.
- **Larry Connors' original rules** come close, but do not reproduce it exactly: 5-day RSI below 30, falling three days in a row, below 60 three days ago, close above the 200-day average; exit when the 5-day RSI rises above 50. At the close, no costs: **92 trades, 89% winners, +1.35% per trade** (claim: 91%, +1.4%). At the next day's open with no costs: 81.5%; with 0.2% cost: 79.4%.

| SPY since 1993 | Result |
|---|---|
| Next-day open + 0.2% cost (our standard) | **79%** winners |
| Trades per year | under 3 |
| Time in the market | 5% |
| $10,000 in 1993 | strategy ≈ $26K (2.9% a year), buy and hold ≈ $282K |
| Worst trade | -7.5% |
| 20 markets, 2010-2026 | 927 trades, 74% winners, one market above 90%, beat buy and hold in 2 (EUR/USD and oil, where holding lost money) |

A high win rate describes a strategy. It is not proof that it makes money.

## Files
| File | What it is |
|---|---|
| `download_data.py` | Downloads the data into `./data` (Yahoo Finance via yfinance): `daily.pkl` (20 markets) and `extra.pkl` (Citigroup, AIG, QQQ 1999-2009, SPY since 1993) |
| `rsi_backtest.py` | Claim 1 → `rsi_results.json`, `rsi_trades.csv` (every trade) |
| `stop_test.py` | Stop losses 5-30% → `stop_results.json` |
| `triple_rsi.py` | Claim 2 → `triple_results.json` |

## Run it
```bash
pip install -r requirements.txt
python download_data.py
python rsi_backtest.py
python stop_test.py
python triple_rsi.py
```
Run it on your own market: add a ticker to `ASSETS` in `download_data.py`.

## Limitations
- Prices are split- and dividend-adjusted (Yahoo Finance). Yahoo revises history occasionally, so results can move slightly.
- The 20 markets are today's well-known names, a survivor-biased sample. That flatters "buy the dip"; the Citigroup and AIG tests show the other side.
- Costs are a flat 0.2% per round trip. No taxes, no interest on cash.

*Educational content, not financial advice.*
