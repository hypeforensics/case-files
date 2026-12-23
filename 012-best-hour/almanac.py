"""The best hour of the week to hold Bitcoin: written down from the first years, checked on the years after.
One hour = buy at the hour's open, sell at its close. 168 hours in a week (UTC)."""
import json
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).parent; DAY = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
x = pd.read_csv(H / "data/btc_1h.csv", parse_dates=["t"]); x["r"] = (x.c / x.o - 1) * 100; x["k"] = x.t.dt.dayofweek * 24 + x.t.dt.hour; x["hr"] = x.t.dt.hour; x["dow"] = x.t.dt.dayofweek; x["y"] = x.t.dt.year
nm = lambda k: f"{DAY[k // 24]} {k % 24:02d}:00"
def split(a, b, c, key, n):
    p, q = x[(x.t >= a) & (x.t < b)], x[(x.t >= b) & (x.t < c)]; m1, m2 = p.groupby(key).r.mean(), q.groupby(key).r.mean(); w2 = (q.assign(w=q.r > 0).groupby(key).w.mean() * 100)
    rank2 = m2.rank(ascending=False); top = m1.sort_values(ascending=False).index[:10]; bot = m1.sort_values().index[:10]
    f = (lambda k: nm(int(k))) if n == 168 else (lambda k: f"{int(k):02d}:00") if n == 24 else (lambda k: DAY[int(k)])
    comp = lambda g, k, cost=0: round((np.prod(1 + g[g[key] == k].r / 100 - cost / 100) - 1) * 100, 1)
    return {"years": f"{a}..{b}..{c}", "corr_between_periods": round(float(m1.corr(m2)), 3), "rank_corr": round(float(m1.corr(m2, method="spearman")), 3), "avg_hour_pct": [round(p.r.mean(), 4), round(q.r.mean(), 4)],
            "best": [{"hour": f(k), "before_avg": round(m1[k], 3), "before_total": comp(p, k), "after_avg": round(m2[k], 3), "after_total": comp(q, k), "after_total_fee0.2": comp(q, k, .2), "after_rank": int(rank2[k]), "after_win": round(w2[k], 1), "n_after": int((q[key] == k).sum())} for k in top[:10 if n > 7 else 7]],
            "worst": [{"hour": f(k), "before_avg": round(m1[k], 3), "after_avg": round(m2[k], 3), "after_rank": int(rank2[k])} for k in bot[:10 if n > 7 else 7]],
            "top10_beating_average_after": int((m2[top] > q.r.mean()).sum()), "top10_positive_after": int((m2[top] > 0).sum()), "bottom10_below_average_after": int((m2[bot] < q.r.mean()).sum()), "new_best": f(m2.idxmax())}
E = str(x.t.iloc[-1] + pd.Timedelta(hours=1)); out = {"candles": len(x), "from": str(x.t.iloc[0]), "to": E, "buy_hold": {}}
for key, n in [("k", 168), ("hr", 24), ("dow", 7)]:
    for a, b, c in [("2018-01-01", "2022-01-01", "2026-01-01"), ("2018-01-01", "2022-01-01", E), ("2017-08-18", "2021-01-01", E)]:
        s = split(a, b, c, key, n); out[f"{n}_{a[:4]}_{b[:4]}_{c[:4]}{'' if c == '2026-01-01' else 'x'}"] = s
for n in ("168_2018_2022_2026", "24_2018_2022_2026", "7_2018_2022_2026"): print(n, json.dumps(out[n], indent=0)[:3800], "\n")
for a, b in [("2018", "2022"), ("2022", "2026")]: q = x[(x.t >= a) & (x.t < b)]; out["buy_hold"][a] = round((q.c.iloc[-1] / q.o.iloc[0] - 1) * 100, 1)
# every year writes its own almanac: where does its best hour finish next year?
Y = []
for y in range(2018, 2026):
    for key, n in [("k", 168), ("hr", 24), ("dow", 7)]:
        a, b = x[x.y == y].groupby(key).r.mean(), x[x.y == y + 1].groupby(key).r.mean(); k = a.idxmax(); Y.append((n, y, nm(k) if n == 168 else str(k), int(b.rank(ascending=False)[k]), round(b[k], 3), round(float(a.corr(b)), 3)))
out["yearly"] = Y; print(out["buy_hold"]); [print(v) for v in sorted(Y)]
# how strong would the best of 168 look if hours meant nothing? shuffle returns inside each week
g = np.random.default_rng(1); p = x[(x.t >= "2018") & (x.t < "2022")]; wk = ((p.t - pd.Timestamp("2018-01-01")).dt.days // 7).values; order = np.arange(len(p)); real = p.groupby("k").r.mean().max(); B = []; r = p.r.values; kk = p.k.values; cnt = np.bincount(kk, minlength=168)
for _ in range(2000): i = np.lexsort((g.random(len(p)), wk)); B.append((np.bincount(kk, r[i], 168) / cnt).max())
out["shuffle"] = {"real_best_avg": round(float(real), 4), "shuffled_best_median": round(float(np.median(B)), 4), "p95": round(float(np.percentile(B, 95)), 4), "share_shuffles_at_least_as_good": round(float((np.array(B) >= real).mean() * 100), 1)}; print(out["shuffle"])
(H / "results.json").write_text(json.dumps(out, indent=1, default=float))
