# Case #007: how to backtest any strategy with free AI

**Method:** turn the strategy into rules, give one prompt to a free AI, run the script it writes, then ask five follow-up questions.
**Example:** Supertrend (ATR 10, multiplier 3) on Bitcoin, daily candles, 2018 to 2025, long only, $10,000.

## Same prompt, three free AIs, scripts run unedited

| | Total return | Trades | Final balance | Fills at |
|---|---|---|---|---|
| Gemini | +541.92% | 41 | $64,192.18 | next open |
| GLM 5.3 Flash | +541.92% | 41 | $64,192.18 | next open |
| DeepSeek | +395.32% | 42 | $49,532.06 | same close |

GLM's site ran its own first draft, got 0 trades, and fixed the bug before answering. `ai_answers/glm.py` is the script it delivered.

## The five checks
1. **What did it assume?** DeepSeek's line 56 starts the trend as red on day one, with no warm-up. That adds one trade (5 to 11 January 2018, -23.09%). Change that line from -1 to 1 and it returns +543.99% with 41 trades.
2. **Did it trade on the signal candle?** DeepSeek buys at the signal candle's close. The other two wait for the next open. Difference here: about 2 points.
3. **Did it charge fees?** None of the three did. +541.92% becomes +491.36% at 0.1% per side and +422.81% at 0.25%.
4. **Did it beat doing nothing?** Buy and hold: +540.75% (first close to last close). With a 0.1% fee per side: +539.47%, against +491.36% for the strategy.
5. **Is it luck on one market?** 20 markets, realistic costs: 16 made money, 5 beat buy-and-hold, 19 had a smaller maximum drawdown.

Year by year, data to 30 December 2025:

| Year (0.1% fee) | Supertrend | Buy and hold |
|---|---|---|
| 2018 | -28.4% | -72.6% |
| 2019 | +103.2% | +92.2% |
| 2020 | +262.1% | +303.2% |
| 2021 | +16.4% | +59.7% |
| 2022 | -35.5% | -64.3% |
| 2023 | +63.0% | +155.4% |
| 2024 | +32.3% | +121.0% |
| 2025 | -30.6% | -5.5% |

| Market | Supertrend | Buy and hold | Max drawdown | Hold max drawdown |
|---|---|---|---|---|
| Bitcoin | +491.4% | +547.7% | -46.6% | -81.5% |
| Ethereum | +2,869.7% | +284.0% | -52.8% | -94.0% |
| S&P 500 | +71.0% | +189.1% | -15.9% | -33.7% |
| Nasdaq 100 | +123.6% | +311.0% | -20.2% | -35.1% |
| Russell 2000 | -2.8% | +78.1% | -36.5% | -41.1% |
| Gold | +67.4% | +218.7% | -19.7% | -22.0% |
| Silver | +193.5% | +325.6% | -33.3% | -39.3% |
| US 20y bonds | -4.7% | -13.1% | -29.9% | -48.4% |
| Apple | +339.8% | +575.2% | -22.6% | -38.5% |
| Microsoft | +130.0% | +515.3% | -26.5% | -37.1% |
| Nvidia | +1,223.0% | +3,612.9% | -35.8% | -66.3% |
| Tesla | +897.0% | +2,021.4% | -46.7% | -73.6% |
| Amazon | +83.3% | +291.0% | -53.4% | -56.1% |
| Meta | +361.0% | +268.3% | -45.1% | -76.7% |
| EUR/USD | -1.3% | -2.0% | -18.4% | -23.3% |
| GBP/USD | -0.1% | -0.0% | -15.4% | -25.2% |
| USD/JPY | +20.6% | +38.3% | -15.7% | -14.8% |
| Crude oil | +135.0% | -4.1% | -47.7% | -86.9% |
| DAX | +21.2% | +89.5% | -27.8% | -38.8% |
| Nikkei 225 | +51.5% | +112.8% | -20.5% | -31.8% |

## Files
- `prompt.md`: the exact prompt. `follow_ups.md`: the five follow-ups.
- `ai_answers/`: the three scripts, exactly as the AIs wrote them (December 2026).
- `engine.py`, `checks.py`, `markets.py`: my own code for the checks. `results.json`, `markets_results.json`: the outputs.

## Run it
```
pip install -r requirements.txt
python download_data.py
python checks.py
python markets.py
```

## Limitations
- One answer per AI. Ask again and you can get a different script.
- One strategy, one setting, one period. The 20 markets are well-known names that exist today (survivorship bias).
- Buy-and-hold in `markets.py` runs from the second day's open to 30 December 2025, so Bitcoin shows a slightly different number there.
- If yfinance says "possibly delisted; no price data found", it is usually a connection problem. Run it again.
- A backtest, not financial advice.
