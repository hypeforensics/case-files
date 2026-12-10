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
