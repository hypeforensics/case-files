import json
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).parent
f = pd.DataFrame(json.load(open(H / "data/fng.json"))["data"]); f["d"] = pd.to_datetime(f.timestamp.astype(int), unit="s"); f = f.set_index("d").value.astype(int).sort_index()
b = pd.read_csv(H / "data/btc_d.csv", index_col=0, parse_dates=True); x = b.join(f.rename("f"), how="left"); x = x[f.index[0]:]; x.f = x.f.ffill(); print("start", x.index[0], x.Open.iloc[0], x.Close.iloc[0], "end", x.index[-1], x.Close.iloc[-1])
def run(lo, hi, px, fee=.001, start=0, first=None, rev=False):
    """px: price at which each day's reading is traded; between trades follow px."""
    p = px[start:]; v = x.f.values[start:start + len(p)]; pos = first if first is not None else 0; eq = 1.; n = 0; log = []
    for i in range(len(v)):
        if i: eq *= p[i] / p[i - 1] if pos else 1
        w = 1 if v[i] < lo else 0 if v[i] > hi else pos
        if rev and (v[i] < lo or v[i] > hi): w = 1 - w
        if w != pos: eq *= 1 - fee; n += 1; pos = w; log.append((str(x.index[start + i])[:10], "buy" if w else "sell", int(v[i]), round(p[i]), round(eq * 10000)))
    return eq, n, log
O, C = x.Open.values, x.Close.values
for nm, p in (("open of the same day", O), ("close", C)):
    print(nm, "hold", round(p[-1] / p[0], 2)); print({(lo, hi): round(run(lo, hi, p)[0], 2) for lo, hi in ((25, 75), (20, 80), (15, 85), (30, 70), (25, 60), (25, 80), (20, 75), (10, 90))}, "rev25/75", round(run(25, 75, p, rev=True)[0], 2))
    G = [(lo, hi, run(lo, hi, p)[0]) for lo in range(10, 46) for hi in range(55, 96)]; g = np.array([q[2] for q in G]); print("grid", len(g), "beat hold", (g > p[-1] / p[0]).mean().round(3), "lost money", (g < 1).mean().round(3), "best", max(G, key=lambda q: q[2]))
    print("start invested:", round(run(25, 75, p, first=1)[0], 2))
for q in run(25, 75, O)[2]: print(q)
# never sell: same 1 dollar per day, only on extreme fear days / every day / only extreme greed days
P = C[-1]; F = x.f.values
for nm, m in (("ext fear", F < 25), ("every", F > -1), ("greed", F > 75), ("not fear", F >= 25)): print(nm, m.sum(), "avg multiple", round((P / C[m]).mean(), 2), "median", round(np.median(P / C[m]), 2))
m = F < 25; ep = np.flatnonzero(m & ~np.r_[False, m[:-1]]); print("fear runs", len(ep)); g = F > 75; print("greed runs", (g & ~np.r_[False, g[:-1]]).sum())
# how the index follows price
r30 = pd.Series(C).pct_change(30); print("fear days: last 30d", round(r30[m].median() * 100, 1), "greed", round(r30[g].median() * 100, 1), "share of fear days with price down over last 30d", round((r30[m] < 0).mean() * 100), "greed up", round((r30[g] > 0).mean() * 100))
# starts: every month
R = []
for s in range(0, len(x) - 730, 30):
    a = run(25, 75, O, start=s)[0]; R.append((str(x.index[s])[:10], a, O[-1] / O[s]))
R = pd.DataFrame(R, columns=["s", "rule", "hold"]); print("starts", len(R), "rule beats hold", (R.rule > R.hold).sum(), "rule lost", (R.rule < 1).sum(), "hold lost", (R.hold < 1).sum()); print(R[R.rule > R.hold].to_string())
# year by year
y = x.index.year
for q in range(2018, 2027):
    i = np.flatnonzero(y == q); print(q, "rule", round(run(25, 75, O[: i[-1] + 1])[0] / max(1e-9, run(25, 75, O[: i[0] + 1])[0]) - 1, 2), "hold", round(O[i[-1]] / O[i[0]] - 1, 2))
rng = np.random.default_rng(1); T = [run(25, 75, O)[0]]  # same switching pattern at random dates: circular shift of the index
S = []
fv = x.f.values.copy()
for k in rng.integers(60, len(fv) - 60, 1000): x.f = np.roll(fv, k); S.append(run(25, 75, O)[0])
x.f = fv; S = np.array(S); print("shifted index: median", np.median(S).round(2), "share worse than real", (S < T[0]).mean().round(3))

print("tail", x.tail(3).to_string())
# only one half of the quote: buy fear and never sell / sell greed and buy back 30, 90 days later
i0 = int(np.flatnonzero(F < 25)[0]); print("buy first fear, never sell", round(O[-1] / O[i0], 2))
for d in (0, 7, 30, 90, 365): 
    r = (pd.Series(O).shift(-d) / O - 1) if d else None
    if d: print(d, "after greed", round(r[g].mean() * 100, 1), round(r[g].median() * 100, 1), "after fear", round(r[m].mean() * 100, 1), round(r[m].median() * 100, 1), "any", round(r.mean() * 100, 1), round(r.median() * 100, 1))
L = run(25, 75, O)[2]; print("buy back prices vs sale:", [(L[i][0], L[i][3], L[i + 1][0], L[i + 1][3], round(L[i + 1][3] / L[i][3] - 1, 2)) for i in range(1, len(L) - 1, 2)])
eq, k = [], 0
print("in market share", round(np.mean([1 for _ in [0]]), 2)); json.dump({"log": L}, open(H / "log.json", "w"))
mid = [(lo, hi, round(run(lo, hi, O)[0], 2)) for lo, hi in ((25, 75), (20, 80))]; print(mid)
for fee in (0, .001, .002): print("fee", fee, round(run(25, 75, O, fee)[0], 3))
for s0 in ("2019-01-01", "2020-01-01", "2021-01-01", "2022-01-01", "2023-01-01", "2024-01-01"): i = x.index.get_loc(pd.Timestamp(s0)); print(s0, round(run(25, 75, O, start=i)[0], 2), "hold", round(O[-1] / O[i], 2))
