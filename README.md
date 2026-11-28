# Hype Forensics: Case Files

Code and data behind every case on the [Hype Forensics](https://www.youtube.com/@hypeforensics) YouTube channel.

We take a viral claim (an AI tool, a trading indicator, a "90% win rate" strategy), test it on real data and publish everything here so you can check our work. If you find a mistake, open an issue.

**No proof, no claim.**

## Cases

| # | Claim | Tested | Verdict | Folder |
|---|---|---|---|---|
| 001 | "BEST MACD Trading Strategy [86% Win Rate]" | 20 markets, 2010–2025, 697 trades: **45% win rate** | OVERHYPED | [`001-macd-86-percent`](001-macd-86-percent) |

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
