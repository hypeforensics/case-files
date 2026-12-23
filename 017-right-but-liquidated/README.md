# Case 017: right about Bitcoin, liquidated anyway

At the open of every minute from January 2020 to the end of November 2026, one simulated trader goes long BTCUSDT futures and one goes short. Each wants to hold for seven days. We keep only the trades whose direction was right after seven days (3,627,294) and ask how many were liquidated on the way.

| Leverage | Price move that liquidates | Right, but liquidated |
|---|---|---|
| 2x | 49.6% | 0 trades |
| 10x | 9.6% | 2.7% |
| 20x | 4.6% | 19.2% |
| 50x | 1.6% | 61.4% |
| **100x** | **0.6%** | **84.4%** |

At 100x: 19.4% are gone after one hour, 71.0% after one day. When Bitcoin moved at least 5% in the right direction, 76.6% were still liquidated. By year: 80.2% (2026, to November) to 91.0% (2021). Counting right and wrong trades together, 20.8% are gone in the first hour.

The single trade in the film: long at $11,365.86 on 15 October 2020, 04:17 UTC. +12.4% after a week, deepest dip 1.68%. 100x was liquidated after 309 minutes, 50x after 1,448 minutes, 20x survived.

## How fragile is it?
| 100x, buyers only (base 83.9%) | Right, but liquidated |
|---|---|
| No maintenance margin (limit at 1.0%) | 74.3% |
| Maintenance margin 0.5% | 86.6% |
| Only minute closes count, not lows | 81.0% |
| One start per day instead of per minute | 84.6% |

Exchanges liquidate on the mark price. In six sampled months it lowered the result by 0.6 to 3.3 points for buyers.

## Limits
- Simulated trades on real prices. Starts overlap: the data holds about 360 separate weeks, not 3.6 million independent cases.
- Isolated margin, no margin added, 0.4% maintenance margin. Fees and funding are not counted.
- "Right" means the price after seven days was on the correct side of the entry, by any amount.
- Few 100x trades are meant to last a week; the first-hour number is there for that reason.

```bash
pip install -r requirements.txt
python download_data.py     # Binance public archive, about 50 MB packed
python lev.py
python check.py
python film_data.py         # the 100 example trades
```
Educational content, not financial advice.
