# Case #002: AI trading bots (Claude & ChatGPT)

**Claims:** four viral "AI trading bot" claims with over 1 million combined views.
**Our tests:** 7 years of Bitcoin 5-minute candles, 10 years of US stock data, about 640,000 simulated portfolios, and a 24-month blind test of Claude.

| Claim | Verdict |
|---|---|
| "+1,322% in 48 hours" (AI agent built on Claude, post on X) | **INSUFFICIENT EVIDENCE** |
| "I Tested Letting Claude Trade For A Month and Made $102k" (AI Pathways, 394K views) | **OVERHYPED** |
| "ChatGPT Trading Strategy 88% Win Rate" (Trading with DaviddTech, 557K views) | **OVERHYPED** |
| Copy-paste "AI arbitrage bots", "source code in the description" | **EMPTY PROMISE** |

## Corrections to the video
The numbers in this folder are right; these lines in the video were wrong or too strong:
- **0:22 "More than a million simulated portfolios"** is wrong: the tests used about **640,000** (10,000 for May 2026, 130 months × 3,000, and 24 × 10,000 in the blind test).
- **5:37–5:53 "Same strategy"** is too strong. The sanity check matched the version **without** the MACD filter (116 trades at 69% vs his 111 at 70%). With the filter, the version behind the 88% claim, our code made 81 trades on the same dates, against his 25. So the filtered setup may differ from his. The 6,056-trade result uses the filtered version as we read the rules.
- **2:40 "Plus 48%. Not 155."** +48% is our equal-weight Black-Scholes estimate. His +155% is his real account, with position sizes and option prices we can't see.
- **"1,500 US stocks"** are today's S&P 500/400/600 members; companies that died since are missing (survivorship bias).
- **0.15%** is per round trip (fee plus slippage), on the cheap side for retail.
- **"Seven years of Bitcoin data"**: January 2020 to October 2026, almost seven years.

## Claim 1: +1,322% in 48 hours
No account, no trade history, no strategy: just a post and a number. Nothing to test.

## Claim 2: Claude's $102k month (`claude_month_sim.py`, `blind_*.py`)
**May 2026 rebuild.** Claude suggested long-dated call options (LEAPs) on beaten-down companies plus a few small-cap shares: NBIS, NOW, NOK, HIMS as options, OSCR and MP as shares. Equal size (the video shows no position sizes).

| | Result |
|---|---|
| Claimed | +155% |
| Our rebuild (Black-Scholes estimates) | **+48%** |
| Median of 10,000 random portfolios, same job | -3% |
| Random portfolios Claude beat | **96%** |

That month, Claude picked well. But one month says little: the same random strategy, run in every month 2016-2026 (130 months), lost money in more than half of them, almost doubled in the best month and lost 68% in March 2020. Leverage makes every month louder.

**Blind test (24 months).** One separate Claude agent per month, same job as in the video (6 beaten-down stocks: 4 as LEAPs, 2 as shares), data only up to the first day of the month. Prompt: [`agent_prompt.md`](agent_prompt.md).
- 4 *live* months after the model's knowledge cutoff (July-October 2026), real tickers
- 20 *anonymised* months from 2016-2025: tickers replaced by IDs (`S041`), no dates, so memory can't help

| | Result |
|---|---|
| Months Claude beat the typical random portfolio | **12 / 24** |
| Average percentile vs 10,000 random portfolios | **49** (50 = random) |
| Crash months (2018-12, 2020-03, 2022-09) | fell less than random (90th-93rd percentile) |
| Strong rallies (2019-06, 2020-11, 2023-11) | lagged (9th-29th percentile) |
| July 2026 (all six picks chips / AI hardware) | Claude -39%, random median +20% |

A style, not an edge.

## Claim 3: ChatGPT's 88% win rate (`mrc_backtest.py`)
Mean Reversion Channel (SuperSmoother mean of hlc3, length 200, bands = mean ± π × mult × SuperSmoother(true range)) with a MACD filter, BTCUSDT 5-minute.
- **Long:** close was below the inner lower band and crosses back above it. **Exit:** close crosses above the mean.
- **Short:** mirror image from the upper band.
- **MACD filter (12/26/9):** longs only when MACD > signal, shorts only when MACD < signal.
- **Entry:** next candle's open (no look-ahead). **Cost:** 0.15% per trade (taker fee + slippage).

Sanity check on the original video's dates: our version 116 trades / 69% win rate, the video 111 trades / 70%.

Full test, 718,386 candles (Jan 2020 - Nov 2026, Binance public archive, cross-checked against a second source):

| | Before costs | With 0.15% per trade |
|---|---|---|
| Trades | 6,056 | 6,056 |
| Win rate | **72%** | **56%** |
| Average trade | +0.02% | -0.13% |
| Total | +185% | **-99.97%** |

With costs it lost money in every single year 2020-2026. Rolling 25-trade stretches reach 88% about 4% of the time: the title's 88% came from 25 trades. The average edge (0.02%) is more than 6× smaller than the cost (0.15%).

## Claim 4: copy-paste arbitrage bots
**We did not run this code, and neither should you.** Security researchers have documented this exact pattern: the video tells you to deploy a smart contract and fund it to "start the bot", while a hidden address in the code drains the funds. Sources: SentinelLabs, TRM Labs, and arXiv 2310.12306 ("Towards Understanding and Characterizing the Arbitrage Bot Scam in the Wild"). These videos are intentionally not linked.

**Never deploy or fund code from a YouTube description.**

## Files
| File | What it is |
|---|---|
| `download_data.py` | Downloads the data into `./data` (Binance archive + Yahoo Finance) |
| `mrc_backtest.py` | Claim 3 backtest → `mrc_results.json`, `mrc_trades.csv` |
| `claude_month_sim.py` | Claim 2: May 2026 rebuild and random baselines 2016-2026 → `claude_results.json` |
| `blind_packets.py` | Builds the 24 blind packets (`blind/`) and the answer key (`blind_key/`) |
| `blind_answers/` | Claude's picks, one file per month |
| `blind_eval.py` | Scores the picks against 10,000 random portfolios → `blind_results.json` |
| `universe.json` | S&P 500 / 400 / 600 members and sectors |

## Run it
```bash
pip install -r requirements.txt
python download_data.py
python mrc_backtest.py
python claude_month_sim.py
python blind_packets.py      # rebuilds the packets
python blind_eval.py         # scores blind_answers/ against blind_key/
```

## Limitations
- Option prices are Black-Scholes estimates from each stock's trailing 60-day volatility (r = 4%), not historical quotes.
- The stock universe is today's index members (survivorship bias: dead companies are missing, which flatters random picks and Claude alike).
- Yahoo Finance revises its history occasionally, so stock results can move slightly.

*Educational content, not financial advice.*
