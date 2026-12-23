"""EUR/USD only: before/after the video's publication date, and how much the result depends on how the rules are read."""
import json
import numpy as np, pandas as pd
import triple as T
PUB = "2021-04-17"
def win(f, a, b): return T.stat(f[(f.t_in >= a) & (f.t_in < b)])
out = {}
f, d = T.run("EURUSD"); g, _ = T.run("EURUSD", 0)
for nm, q in [("with_spread", f), ("no_spread", g)]:
    out[nm] = {"before_2010_to_video": win(q, "2010", PUB), "after_video": win(q, PUB, "2027"), "nine_months_before_video": win(q, "2020-07-17", PUB), "same_length_after": win(q, PUB, "2022-01-17")}
a = f[f.t_in >= PUB]; eq = 10000 * np.cumprod(1 + .01 * a.r.values); out["copier"] = {"start": 10000, "end": round(eq[-1], 2), "peak": round(eq.max(), 2), "low": round(eq.min(), 2), "low_date": str(a.t_out.iloc[int(eq.argmin())])[:10], "trades": len(a)}
nine = []                       # every 9-month window, starting on the 1st of each month
for s in pd.date_range("2010-03-01", "2025-04-01", freq="MS"):
    q = f[(f.t_in >= s) & (f.t_in < s + pd.DateOffset(months=9))]; nine.append((str(s)[:10], round((np.prod(1 + .01 * q.r.values) - 1) * 100, 2), len(q), round((q.r > 0).mean() * 100, 1)))
nine = pd.DataFrame(nine, columns=["from", "ret_pct", "n", "win"]).sort_values("ret_pct", ascending=False).reset_index(drop=True)
out["nine_month_windows"] = {"count": len(nine), "profitable": int((nine.ret_pct > 0).sum()), "top5": nine.head(5).values.tolist(), "rank_of_2020-07": int(nine.index[nine["from"] == "2020-07-01"][0]) + 1, "median_ret_pct": float(nine.ret_pct.median()), "win_56_or_more": int((nine.win >= 56).sum())}
json.dump(out, open("after.json", "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
