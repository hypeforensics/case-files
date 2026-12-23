"""'Miss the 10 best days': what the claim says, and what stands next to those days."""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
D = Path(__file__).parent / "data"
def load(s): return pd.read_csv(D / f"{s}.csv", index_col=0, parse_dates=True)["close"].dropna()[:"2026-12-21"]
def study(s, n=10, start=None, show=False):
    c = load(s); c = c[start:] if start else c
    r = c.pct_change().dropna(); m = c.rolling(200).mean().shift(1).reindex(r.index); p = c.shift(1).reindex(r.index)
    b = r.nlargest(n).index; w = r.nsmallest(n).index; pos = pd.Series(range(len(r)), r.index); g = lambda x: 10000 * float((1 + x).prod())
    near = lambda A, B, k: sum(any(abs(pos[a] - pos[q]) <= k for q in B) for a in A)
    below = (p < m); inn = (~below) | m.isna(); rule = r.where(inn, 0); sw = int(inn.astype(int).diff().abs().sum()); rule_c = rule - 0.0005 * inn.astype(int).diff().abs().fillna(0)
    o = dict(m=s, a=str(r.index[0].date()), z=str(r.index[-1].date()), days=len(r), hold=g(r), miss_best=g(r.drop(b)), miss_worst=g(r.drop(w)), miss_both=g(r.drop(b.union(w))), near5=near(b, w, 5), near10=near(b, w, 10), best_below=int(below[b].sum()), worst_below=int(below[w].sum()), share_below=float(below[m.notna()].mean()), rule=g(rule), rule_cost=g(rule_c), switches=sw, rule_got_best=int(inn[b].sum()), rule_got_worst=int(inn[w].sum()), dd_hold=float((c / c.cummax() - 1).min()), dd_rule=float(((1 + rule_c).cumprod() / (1 + rule_c).cumprod().cummax() - 1).min()))
    if show:
        for t, L in (("BEST", b), ("WORST", w)): print(t, [(str(d.date()), round(r[d] * 100, 1), "below" if below[d] else "above", int(min(abs(pos[d] - pos[q]) for q in (w if t == "BEST" else b)))) for d in L])
    return o
if __name__ == "__main__":
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
    out = [study(s, show=s == "sp500_tr") for s in ("sp500_tr", "sp500", "nasdaq", "nikkei", "btc")]; print(pd.DataFrame(out).round(2).T.to_string())
    r = load("sp500_tr").pct_change().dropna().values; rng = np.random.default_rng(1); L = np.log1p(r); tot = L.sum(); k = np.array([tot - L[rng.choice(len(L), 10, replace=False)].sum() for _ in range(100000)]); e = 1e4 * np.exp(k); print("random 10 missed: median", round(np.median(e)), "5-95", np.percentile(e, [5, 95]).round(), "worst of 100k", round(e.min()))
    for n in (5, 10, 20, 30, 50): o = study("sp500_tr", n); print(n, {q: round(o[q]) for q in ("miss_best", "miss_worst", "miss_both", "near10", "best_below", "worst_below")})
    json.dump(out, open(Path(__file__).parent / "results.json", "w"), indent=1)
