# Case 013: the same trades with and without a stop loss

Buy at the open of every trading day, hold 63 trading days, sell at the close. Then repeat with a 10% stop. 20 markets, 2010 to 2025, 77,899 trades (some markets start later). Every percentage below is worked out per market, then averaged, so each market gets the same weight.

| | No stop | 10% stop |
|---|---|---|
| Average trade | +5.44% | +4.01% |
| Winning trades | 61.8% | 53.4% |
| Worst single trade | −69.6% (ETH) | −28.5% (META) |
| 5th percentile, average of markets | −18.0% | −10.1% |

- The stop went off in 30.1% of trades. In 64.0% of those, holding to the end would have finished better; 22.8% would have ended in profit.
- In 19.5% of stopped trades the market opened below the stop, so the exit was worse than 10%.
- Counting all stopped trades in one pool instead: holding better in 59.3%, ended in profit 27.7%, gapped past the stop 17.4%.
- The average fell in 20 of 20 markets.
- The 5th percentile improved on average, but got worse in 6 of 20 markets: EURUSD, GBPUSD, GLD, QQQ, SPY, USDJPY.

| Stop | Goes off | Average trade |
|---|---|---|
| 2% | 76.1% | +1.64% |
| 10% | 30.1% | +4.01% |
| 20% | 12.9% | +4.79% |
| none | never | +5.44% |

**Another period:** 2000 to 2009, nine markets: goes off in 43.6% of trades, holding better in 52.6% of those, average +2.99% → +2.38%, better with the stop in 3 of 9 markets.

## Limits
Buying only, no signals, overlapping trades, no fees or slippage. The stop fills exactly at its level unless the market opens below it. The markets are ones that are well known today, which favors holding. After a stop, the money waits in cash.

```bash
pip install -r requirements.txt
python download_data.py
python stop.py
python download_data.py old
python stop.py old
```
Data: Yahoo Finance (not redistributed here). Educational content, not financial advice.
