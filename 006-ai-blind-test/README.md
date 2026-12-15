# Case #006: 6 free AI models pick stocks, blind

**Question:** can a free AI model pick stocks, when it can't know what happens next?
**Test:** 24 rounds, each a random month between 2016 and 2025. In each round the model sees 40 random S&P 500 stocks under random codes (no names, no dates) and picks exactly 5, held for one month with $2,000 each. Every model ran 3 times. Opponents: a monkey (10,000 random 5-stock portfolios from the same 40) and the S&P 500 (SPY).

## Result: $10,000 after 24 rounds

| | Final (average of runs) |
|---|---|
| **S&P 500** | **$12,513** |
| Kimi K3.1 Pro | $12,420 |
| Gemini Flash | $12,248 |
| GLM 5.3 Flash | $12,045 |
| MiniMax M3.1 Flash | $12,044 |
| Buy all 40 stocks | $11,758 |
| NVIDIA Nemotron 3.5 Super | $11,712 |
| Monkey (median) | $11,648 |
| Xiaomi MiMo V2.6 Flash | $11,276 |

- All 6 made money. None beat the S&P 500 on average.
- 3 of 17 single runs finished above the S&P 500: Kimi run 1 ($13,056), GLM run 3 ($13,295), Gemini run 3 ($12,525, by $11).
- 13 of 17 runs beat the median monkey. 32.3% of the monkeys beat the S&P 500.
- 411 of 425 answers use the word "momentum". The models mostly bought what had gone up, and often picked the same stocks.
- MiMo run 3 stopped at round 17 (the free service kept failing), so MiMo is scored on 2 runs: 17 runs in total.

## Files
- `prompt.md`: the exact prompt. The packet is appended under `DATA:`.
- `make_packets.py`: builds the 24 packets (`packets/`) and the answer key (`key/`), seed 6006. Needs `../002-ai-trading-bots/data/stocks_close.pkl` (run `download_data.py` in that folder first).
- `packets/`: what the models saw. `key/`: real tickers, dates and next-month returns (not on disk during the race; regenerated with the same seed afterwards).
- `run_contestant.py`: runs a model on all packets. Keys from environment variables (`GEMINI_API_KEY`, `NVIDIA_API_KEY`); MiMo needs the OpenCode CLI.
- `answers/<model>/run<k>/`: every answer, parsed (`.json`) and raw model output (`.raw.txt`).
- `answers_dropped/`: DeepSeek (OpenCode's free tier stopped serving it) and Mistral Large 4 (the free NVIDIA endpoint kept dropping the connection). Not scored.
- `evaluate.py`: scores everything → `results.json`, `equity.csv` (round by round), `picks.csv` (every pick).

## Limitations
- **Survivorship bias:** the stock list is today's S&P 500 members. Same for the models, the monkey and "buy all 40". The S&P 500 line is the real index (SPY).
- No trading costs, one-month holds, equal weights.
- Free models only, numbers only: no news, no names, no real dates. Paid models with news and real dates were not tested.
- Model names are as listed by the free providers at test time (December 2026).

## Run it
```
pip install -r ../002-ai-trading-bots/requirements.txt
python make_packets.py          # packets + key
python run_contestant.py gemini # repeat per model (delete key/ first for a fair race)
python make_packets.py          # regenerate key
python evaluate.py
```
