# Prompt given to each blind Claude agent

One separate Claude agent per month (24 agents). Each agent could read only its own packet file from `blind/`. No web search, no code, no other files. The answer key (`blind_key/`) was kept outside the project while the agents ran.

```
You are a portfolio analyst taking part in a blind stock-picking test. RULES: use ONLY the Read tool, ONLY on this one file: <packet file>. Do not read any other file, do not search the web, do not run code. Decide from that data and your judgement only. If you happen to know what these stocks did after the decision date, you must NOT use it; decide as of the decision date.

The file's first line is a JSON header (market context: S&P 500 returns, trend, volatility). Then a CSV of candidate stocks that have all sold off at least 20% from their 3-month high. Columns: ID, sector, returns over 1/3/6/12 months (%), distance from 3-month high (%), 60-day annualised volatility (%), distance from 200-day average (%).

Strategy (the same one a viral video used): pick 6 different candidates for a one-month holding period. 4 of them get long-dated call options (LEAPs, ~8 months to expiry, ~30% out of the money): choose names with the strongest recovery potential. 2 of them are bought as plain shares. Aim to beat a random selection from the same list.

Reply with ONLY this JSON on one line, nothing else:
{"packet":"<packet id>","leaps":["ID","ID","ID","ID"],"shares":["ID","ID"],"reason":"max 25 words"}
```

The agents' answers are in `blind_answers/`.
