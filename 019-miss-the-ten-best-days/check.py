"""Fragility checks and the numbers used in the film."""
import json, math
from pathlib import Path
import numpy as np, pandas as pd
from best import load
c = load("sp500_tr"); r = c.pct_change().dropna(); g = lambda x: 10000 * float((1 + x).prod()); H = g(r)
def rule(c, n=200, cost=0.0005, cash=0.0, late=1, a=None):
    m = c.rolling(n).mean(); q = (c > m).shift(late).reindex(c.index); q[m.shift(late).isna()] = True; x = c.pct_change(); q = q.astype(bool); y = x.where(q, (1 + cash) ** (1 / 252) - 1) - cost * q.astype(int).diff().abs().fillna(0); y = y.dropna(); q = q.reindex(y.index)
    if a: y = y[a:]; q = q[a:]
    return y, q
y, q = rule(c); b, w = r.nlargest(10), r.nsmallest(10); e = (1 + y).cumprod(); h = (1 + r).cumprod()
print("hold", round(H), "rule", round(g(y)), "switch", int(q.astype(int).diff().abs().sum()), "out share", round(1 - q.mean(), 3), "missed best", int((~q[b.index]).sum()), "missed worst", int((~q[w.index]).sum()), "dd hold", round((h / h.cummax() - 1).min(), 3), "dd rule", round((e / e.cummax() - 1).min(), 3))
for n in (100, 150, 200, 250, 300): z, k = rule(c, n); print(" avg", n, round(g(z)), "missed best/worst", int((~k[b.index]).sum()), int((~k[w.index]).sum()))
for cash in (0.02, 0.03, 0.05): print(" cash", cash, round(g(rule(c, cash=cash)[0])))
print(" one day later", round(g(rule(c, late=2)[0])))
print(" starts, rule/hold:", {a: round(float(g(rule(c, a=str(a))[0]) / g(r[str(a):])), 2) for a in range(1988, 2024, 3)})
print("best", [(str(d.date()), round(v * 100, 1)) for d, v in b.sort_index().items()]); print("worst", [(str(d.date()), round(v * 100, 1)) for d, v in w.sort_index().items()])
s = r["2020-03-09":"2020-03-24"]; print("March 2020", [(str(d.date()), round(v * 100, 1)) for d, v in s.items()], "12-16 Mar", round(g(r["2020-03-12":"2020-03-16"])))
print("missing fraction", 10 / len(r), "median day bp", round(r.median() * 1e4, 1), "log10 C", round(math.lgamma(len(r) + 1) / math.log(10) - math.lgamma(11) / math.log(10) - math.lgamma(len(r) - 9) / math.log(10), 1))
rng = np.random.default_rng(1); L = np.log1p(r.values); k = np.array([L[rng.choice(len(L), 10, replace=False)].sum() for _ in range(100000)]); print("random ten: median cost %", round((1 - np.exp(-np.median(k))) * 100, 2), "share ended lower", round((k > 0).mean(), 3))
dd = c / c.cummax() - 1; print("distance from high on the eve of best days", [(str(d.date()), round(float(dd.shift(1)[d]) * 100)) for d in b.sort_index().index])
for a in ("1996-01-01", "2003-01-01", "2006-01-01"): x = r[a:]; print(a, "hold", round(g(x)), "miss best", round(g(x.drop(x.nlargest(10).index))), "miss worst", round(g(x.drop(x.nsmallest(10).index))), "both", round(g(x.drop(x.nlargest(10).index.union(x.nsmallest(10).index)))))
for s in ("nasdaq", "nikkei", "btc", "sp500"): cc = load(s); z, k = rule(cc); print(s, "rule/hold", round(g(z) / g(cc.pct_change().dropna()), 2))
W = c.resample("W-FRI").last(); f = lambda v: [round(float(t), 4) for t in v]
json.dump(dict(d=[str(i.date()) for i in W.index], c=f(W / c.iloc[0] * 1e4), days=f(r["2020-02-20":"2020-04-08"].values), dayd=[str(i.date()) for i in r["2020-02-20":"2020-04-08"].index], best=[[str(d.date()), round(float(v) * 100, 1)] for d, v in b.sort_index().items()], worst=[[str(d.date()), round(float(v) * 100, 1)] for d, v in w.sort_index().items()], r=[round(float(v) * 100, 2) for v in r.values], rd0=str(r.index[0].date())), open("film.json", "w"))
dod = [d for d in w.index if not q[d]]; two = r.drop(b.index).drop(dod); print("only those", 10 + len(dod), "days missed:", round(g(two)), "| all other days out cost factor", round(g(y) / g(two), 2), "exits", int((q.astype(int).diff() == -1).sum()), "worst days sat through", [str(d.date()) for d in w.index if q[d]])
out = r[~q]; print("days out", len(out), "median spell", float((~q).groupby((q != q.shift()).cumsum()).sum().loc[lambda v: v > 0].median()), "no cost", round(g(rule(c, cost=0)[0])), "avg abs move out/in", round(out.abs().mean() * 100, 2), round(r[q].abs().mean() * 100, 2))
cc = c.reindex(q.index); ch = q.astype(int).diff(); ex = [d for d in q.index[ch == -1]]; en = [d for d in q.index[ch == 1]]; pc = c.shift(1); k = [(pc[a], pc[next(z for z in en if z > a)]) for a in ex if any(z > a for z in en)]; k = np.array(k); print("re-entry higher than exit:", int((k[:, 1] > k[:, 0]).sum()), "of", len(k), "median move", round((np.median(k[:, 1] / k[:, 0]) - 1) * 100, 2))
