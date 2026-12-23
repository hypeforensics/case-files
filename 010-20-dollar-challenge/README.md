# Case 010: "$20 to $52,400 in 30 trades"

Thirty floors. A win grows the account 30%, a loss takes 23%. We sent 10 million simulated traders who guess up or down on real EUR/USD prices (2016 to 2025, target 20 pips, stop 15 pips, 1 pip spread). Below $1 is out.

| 10 million people | |
|---|---|
| Reached the roof ($52,399.91) | 59 |
| Got past $1,000 | 21,934 |
| Never saw $100 | 94% |
| Never won a floor | 33.5% |
| Median number of trades | 50 |

**Next door, roulette (European wheel, single zero):** $20 on one number, again on one number, then on red pays $51,840 at odds of 1 in 2,814. That is about 3,550 of 10 million people, roughly 60 times more. Costs explain most of the gap, not all of it: without the spread, 182 of 1 million simulated traders reach the roof, about half of roulette's rate.

**If you really have an edge** (fixed win rate, 1 million people): 50% wins → 29.7% reach the roof, 55% → 91.1%.

## Run it
This case uses the loader from `../009-coin-flip-90`, so keep both folders side by side and download the data there first.
```bash
pip install -r requirements.txt
python plan20.py     # 1 million people, fixed win rates, roulette odds
python more.py       # 10 million people
python floors.py    # how many people reach each floor
```

## Limits
- These are simulated guesses, not the results of real people who tried the plan.
- Generous to the plan: no minimum trade size, no slippage. The roulette comparison ignores table limits and is not a suggestion to gamble.

Data: HistData.com (free, not redistributed here). Educational content, not financial advice.
