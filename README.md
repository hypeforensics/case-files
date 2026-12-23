# Hype Forensics: Case Files

Code and data behind every case on the [Hype Forensics](https://www.youtube.com/@hypeforensics) YouTube channel.

We take a viral claim (an AI tool, a trading indicator, a "90% win rate" strategy), test it on real data and publish everything here so you can check our work. If you find a mistake, open an issue.

**No proof, no claim.**

## Cases

| # | Claim | Tested | Verdict | Folder |
|---|---|---|---|---|
| 001 | "BEST MACD Trading Strategy [86% Win Rate]" | 20 markets, 2010–2025, 697 trades: **45% win rate** | OVERHYPED | [`001-macd-86-percent`](001-macd-86-percent) |
| 002 | Viral AI trading bots: Claude's "$102K month", ChatGPT's "88% win rate", copy-paste arbitrage bots | 24-month blind Claude test; 6,056 BTC trades on 718,386 candles: **-99.97% after costs** | INSUFFICIENT EVIDENCE · OVERHYPED · OVERHYPED · EMPTY PROMISE | [`002-ai-trading-bots`](002-ai-trading-bots) |
| 003 | "Buy at RSI 30, sell at 70" and the "91% win rate" Triple RSI | 20 markets, 2010–2026, 314 trades: **84% win rate, beat buy and hold in 2 of 20** | OVERHYPED · OVERHYPED | [`003-rsi-30-70`](003-rsi-30-70) |
| 004 | Paul Tudor Jones' 200-day rule, the golden cross and the "$100 → $5 million" 10-month rule | 20 markets, 2010–2026, plus the S&P 500 since 1993: **beat buy and hold in 2 of 20, smaller worst fall in 19 of 20** | HALF TRUE | [`004-golden-cross`](004-golden-cross) |
| 005 | YouTube's 10 most viral trading strategies (~14M views combined) | Same 20 markets and rules for all ten, 2011–2026: **beat buy and hold in 20 of 200 tests** | OVERHYPED | [`005-viral-strategies`](005-viral-strategies) |
| 006 | "Free AI picks stocks and makes money" | 6 free AI models, 24 blind months (2016–2025), 3 runs each, vs a monkey and the S&P 500: **all 6 made money, 0 of 6 beat the S&P 500** | OVERHYPED | [`006-ai-blind-test`](006-ai-blind-test) |
| 007 | How to backtest any strategy with free AI (example: Supertrend on Bitcoin) | Same prompt to 3 free AIs, scripts run unedited: **+542%, +542%, +395%**; then 5 checks and 20 markets, 2018–2025: **beat buy and hold in 5 of 20, smaller worst fall in 19 of 20** | IT WORKS, BUT NOT HOW YOU THINK | [`007-how-to-backtest`](007-how-to-backtest) |

### More cases
The results and limits are in each folder's README.

- **008** What Happened After This "Highest Profit" Strategy Went Viral: [`008-triple-supertrend`](008-triple-supertrend)
- **009** This 91% Win Rate Strategy Is Literally a Coin Flip: [`009-coin-flip-90`](009-coin-flip-90)
- **010** $20 to $52,400 in 30 Trades? I Sent In 10 Million People: [`010-20-dollar-challenge`](010-20-dollar-challenge)
- **011** "Just Hold," They Said. For 34 Years?: [`011-just-hold`](011-just-hold)
- **012** Bitcoin's 2nd Best Hour of the Week Became the 2nd Worst: [`012-best-hour`](012-best-hour)
- **013** 78,000 Trades With a Stop Loss. Read the Side Effects.: [`013-stop-loss`](013-stop-loss)
- **014** 15 Years of Copying the Winner. $1,817 Left of $10,000: [`014-copy-the-champion`](014-copy-the-champion)
- **015** The Golden Ratio vs 71 Boring Numbers. Blind Test.: [`015-fibonacci`](015-fibonacci)
- **016** Waiting for a 20% Dip? One Wait Ended at 5x the Price.: [`016-waiting-for-the-dip`](016-waiting-for-the-dip)
- **017** 84% of Correct Bitcoin Calls Were Liquidated at 100x: [`017-right-but-liquidated`](017-right-but-liquidated)
- **018** Bitcoin 4x'd. The "Buy Fear, Sell Greed" Rule Lost Money.: [`018-buy-fear-sell-greed`](018-buy-fear-sell-greed)
- **019** "Don't Miss the 10 Best Days." What About the 10 Worst?: [`019-miss-the-ten-best-days`](019-miss-the-ten-best-days)
- **020** One Shift Made $254,000. The Other Made $1,500.: [`020-day-shift-night-shift`](020-day-shift-night-shift)
- **021** I Built a Free Time Machine for Traders: [`021-time-machine`](021-time-machine)

## How we test
- **Real costs:** commission and slippage are included in every trade.
- **No hindsight:** entries happen on the candle after the signal, never on the signal candle's close.
- **Many markets, not one:** a single chart can be lucky; we test across stocks, indices, crypto, commodities and FX.
- **Faithful rules:** we follow the original claim's rules. When they are ambiguous, we test more than one reading and show both.

## Run it yourself
Each case folder has its own `README.md` and `requirements.txt`:
```bash
cd 001-macd-86-percent
pip install -r requirements.txt
python backtest.py
```

## Disclaimer
Educational content, not financial advice. Past performance does not predict future results. Data comes from free public sources (Yahoo Finance) and may contain errors.

Hype Forensics is independent and not affiliated with any company or creator whose claims we test.
