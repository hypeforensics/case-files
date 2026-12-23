"""Same worst moment, but the money goes in as equal monthly buys starting at the top (and keeps going). When was the whole pile back above what was put in?"""
import json
from pathlib import Path
import numpy as np, pandas as pd
from rings import S, H
out = {}
for name, k, day in [("S&P 1929", "sp500", "1929-09-16"), ("S&P 2000", "sp500", "2000-03-24"), ("Nasdaq 2000", "nasdaq", "2000-03-10"), ("Nikkei 1989", "nikkei", "1989-12-29"), ("Bitcoin 2017", "btc", "2017-12-16"), ("Bitcoin 2021", "btc", "2021-11-08"), ("Bitcoin 2025", "btc", "2025-10-06")]:
    x = S[k].loc[day:]; m = x.resample("ME").last().dropna()
    r = {}
    for lab, buys in [("keep buying every month", len(m)), ("spread over 12 months", 12), ("spread over 60 months", 60)]:
        pay = np.zeros(len(m)); pay[0:min(buys, len(m))] = 1; p = m.values.copy(); p0 = p.copy(); p0[0] = x.iloc[0]      # first buy is at the top itself
        val = np.cumsum(pay / p0) * p; put = np.cumsum(pay); g = val / put - 1; dn = np.flatnonzero(g[1:] < 0) + 1; up = [i for i in dn if False]
        k0 = 1 if m.index[0].month == pd.Timestamp(day).month and m.iloc[0] == x.iloc[0] else 0      # bought on the month's last day: the first ring is the next month
        first = next((i for i in range(1, len(g)) if g[i] >= 0 and (g[1:i] < 0).any()), None)
        r[lab] = {"months": len(g) - k0, "dark": int((g[k0:] < 0).sum()), "first_back_after_loss": None if first is None else str(m.index[first])[:7], "last_below": str(m.index[dn[-1]])[:7] if len(dn) else None, "worst": round(g.min() * 100, 1), "now": round(g[-1] * 100, 1)}
    out[name] = r; print(name); [print("   ", a, b) for a, b in r.items()]
(H / "spread.json").write_text(json.dumps(out, indent=1))
