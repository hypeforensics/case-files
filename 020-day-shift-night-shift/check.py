"""Fragility checks and the numbers used in the film."""
import json
from pathlib import Path
import numpy as np, pandas as pd
from night import load, g, D
S = load("SPY"); raw = pd.read_csv(D / "SPY.csv", index_col=0, parse_dates=True)
pn = raw.open / raw.close.shift(1) - 1; pd_ = raw.close / raw.open - 1
print("price only: hold", round(g(raw.close.pct_change().dropna())), "night", round(g(pn.dropna())), "day", round(g(pd_[pn.notna()])))
L = np.log1p(S); print("share of growth: night", round(L.night.sum() / L.tot.sum(), 3), "day", round(L.day.sum() / L.tot.sum(), 3), "days", len(S))
for s in ("SPY", "QQQ", "IWM", "DIA", "GLD"):
    x = load(s)["2010":]; print(s, "2010+: hold", round(g(x.tot)), "night", round(g(x.night)), "day", round(g(x.day)), "| night 1bp", round(g(x.night - 2e-4)), "2bp", round(g(x.night - 4e-4)))
print("SPY by start: night/day end", {a: (round(g(S.night[str(a):])), round(g(S.day[str(a):])), round(g(S.tot[str(a):]))) for a in range(1993, 2025, 3)})
print("without 10 best nights", round(g(S.night.drop(S.night.nlargest(10).index))), "without 10 worst days(day shift)", round(g(S.day.drop(S.day.nsmallest(10).index))), "without 10 best/worst both nights", round(g(S.night.drop(S.night.nlargest(10).index.union(S.night.nsmallest(10).index)))))
c = lambda r: (1 + r).cumprod(); dd = lambda r: float((c(r) / c(r).cummax() - 1).min()); print("worst fall night", round(dd(S.night), 3), "day", round(dd(S.day), 3), "hold", round(dd(S.tot), 3), "worst single night", round(S.night.min() * 100, 1), S.night.idxmin().date(), "worst day", round(S.day.min() * 100, 1), S.day.idxmin().date())
print("day shift peak", round(1e4 * c(S.day).max()), c(S.day).idxmax().date(), "low", round(1e4 * c(S.day).min()), c(S.day).idxmin().date(), "median abs night/day %", round(S.night.abs().median() * 100, 2), round(S.day.abs().median() * 100, 2), "share up", round((S.night > 0).mean(), 3), round((S.day > 0).mean(), 3))
for k in (0.5, 1, 1.5, 1.92, 2, 3): print("cost bp/side", k, round(g(S.night - 2 * k / 1e4)))
# opening print noise: how much if the night exit is a little worse than the first print
print("last SPY close", raw.close.iloc[-1], "2bp of it in cents", round(raw.close.iloc[-1] * 0.02, 1))
yr = {int(y): [round(g(v.night) / 1e4 - 1, 4), round(g(v.day) / 1e4 - 1, 4)] for y, v in S.groupby(S.index.year)}; print("night beat day", sum(a > b for a, b in yr.values()), len(yr), {k: v for k, v in yr.items() if v[1] > v[0]})
W = pd.DataFrame(dict(night=1e4 * c(S.night), day=1e4 * c(S.day), h=1e4 * c(S.tot), n1=1e4 * c(S.night - 2e-4), n2=1e4 * c(S.night - 4e-4))).resample("W-FRI").last().dropna()
json.dump(dict(d=[str(i.date()) for i in W.index], **{k: [round(float(v)) for v in W[k]] for k in W}, yr=yr), open("film.json", "w"))
for k in (1, 2): o = raw.open * (1 - k / 1e4); dday = raw.close / o - 1; nn = (1 + S.tot) / (1 + dday.reindex(S.index)) - 1; print("open worse by bp", k, "night", round(g(nn)), "day", round(g(dday.reindex(S.index))))
