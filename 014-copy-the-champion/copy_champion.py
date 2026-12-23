"""Every bot is one simple rule with one setting on one market. Rank them all by a year's return, copy the winner, look at the next year.
Rules (decided at the close, held the next day): moving-average cross, breakout, momentum, RSI dip buying; each as long-only and long/short. 0.1% fee per change of position, per side."""
import json, itertools
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).parent; FEE = .001; Y = range(2010, 2026); cols, rows = [], []
def rsi(c, n):
    d = c.diff(); u = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean(); v = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean(); return 100 - 100 / (1 + u / v)
def signals(x):
    c, h, l = x.close, x.high, x.low
    for a, b in itertools.product((5, 10, 20, 30, 50), (20, 50, 100, 150, 200)):
        if a < b: s = np.sign(c.rolling(a).mean() - c.rolling(b).mean()); yield f"MA {a}/{b}", s
    for n in (10, 20, 55, 100):
        for m in (5, 10, 20):
            if m < n + 1: s = pd.Series(np.where(c > h.rolling(n).max().shift(), 1, np.where(c < l.rolling(m).min().shift(), -1, np.nan)), x.index).ffill(); yield f"Breakout {n}/{m}", s
    for n in (5, 10, 20, 60, 120, 200): yield f"Momentum {n}", np.sign(c / c.shift(n) - 1)
    for n in (2, 5, 14):
        r = rsi(c, n)
        for lo in (10, 20, 30):
            for hi in (50, 70, 90): yield f"RSI {n} {lo}/{hi}", pd.Series(np.where(r < lo, 1, np.where(r > hi, -1, np.nan)), x.index).ffill()
for f in sorted((H / "data").glob("*.csv")):
    x = pd.read_csv(f, index_col=0, parse_dates=True); ret = x.close.pct_change().fillna(0); yr = x.index.year
    for name, s in signals(x):
        for side in ("long only", "long/short"):
            p = (s.clip(lower=0) if side == "long only" else s).fillna(0).shift().fillna(0); g = (1 + p * ret) * (1 - FEE * p.diff().abs().fillna(0)); a = {}
            for y in Y:
                k = yr == y
                if k.sum() > 200: a[y] = g[k].prod() - 1
            cols.append((f.stem, name, side)); rows.append(a)
T = pd.DataFrame(rows, index=pd.MultiIndex.from_tuples(cols))[list(Y)]; print("bots", len(T)); out = {"bots": len(T), "years": []}
bank = mid = 1.
for y in list(Y)[:-1]:
    q = T[[y, y + 1]].dropna(); a, b = q[y], q[y + 1]; w = a.idxmax(); rk = int((b > b[w]).sum()) + 1; pct = 100 * (rk - 1) / (len(q) - 1); bank *= 1 + b[w]; mid *= 1 + b.median(); top = a.nlargest(10).index
    out["years"].append({"year": y, "n": len(q), "who": ", ".join(w), "won": round(a[w] * 100, 1), "next": round(b[w] * 100, 1), "rank": rk, "pct": round(pct, 1), "median_next": round(b.median() * 100, 1), "top10_next_median": round(b[top].median() * 100, 1), "top10_beat_median": int((b[top] > b.median()).sum())})
d = pd.DataFrame(out["years"]); print(d.to_string()); print("copy bank", bank, "median", mid, "avg of all", np.prod([1 + T[y + 1].mean() for y in list(Y)[:-1]]))
# each market's own champion
R = []
for m, g in T.groupby(level=0):
    for y in list(Y)[:-1]:
        q = g[[y, y + 1]].dropna()
        if len(q): w = q[y].idxmax(); R.append((m, y, 100 * ((q[y + 1] > q[y + 1][w]).sum()) / (len(q) - 1), q[y][w], q[y + 1][w], q[y + 1].median()))
r = pd.DataFrame(R, columns=["m", "y", "pct", "won", "next", "med"]); print("within market: n", len(r), "median percentile", r.pct.median(), "beat the middle bot", (r.next > r.med).mean(), "lost", (r.next < 0).mean(), "mean won", r.won.mean(), "mean next", r.next.mean(), "mean middle bot", r.med.mean())
out["within_market"] = {"n": len(r), "median_pct": float(r.pct.median()), "above_middle": float((r.next > r.med).mean()), "lost": float((r.next < 0).mean()), "won_mean": float(r.won.mean()), "next_mean": float(r.next.mean()), "middle_mean": float(r.med.mean())}
(H / "results.json").write_text(json.dumps(out, indent=1))
# how much one year matters, top 10 and top 100, three-year champion
S = {}; ys = list(Y)[:-1]; nx = np.array([T[y + 1][T[[y, y + 1]].dropna()[y].idxmax()] for y in ys]); S["copy_1"] = float(np.prod(1 + nx)); S["without_worst_year"] = float(np.prod(1 + np.delete(nx, nx.argmin()))); S["without_best_year"] = float(np.prod(1 + np.delete(nx, nx.argmax())))
for k in (10, 100):
    S[f"copy_top{k}"] = float(np.prod([1 + T[[y, y + 1]].dropna().nlargest(k, y)[y + 1].mean() for y in ys])); S[f"top{k}_years_up"] = int(sum(T[[y, y + 1]].dropna().nlargest(k, y)[y + 1].mean() > 0 for y in ys))
S["average_bot"] = float(np.prod([1 + T[y + 1].mean() for y in ys])); S["middle_bot"] = float(np.prod([1 + T[y + 1].median() for y in ys]))
z, zr = [], []
for y in list(Y)[2:-1]:
    q = T[[y - 2, y - 1, y, y + 1]].dropna(); w = (1 + q[[y - 2, y - 1, y]]).prod(axis=1).idxmax(); zr.append(q[y + 1][w]); z.append((y, ", ".join(w), round(q[y + 1][w] * 100, 1), int((q[y + 1] > q[y + 1][w]).sum()) + 1, len(q)))
S["three_year_champion"] = float(np.prod([1 + v for v in zr])); S["three_year_list"] = z
sp = pd.read_csv(H / "data" / "SPY.csv", index_col=0, parse_dates=True).close; S["spy_hold"] = float(sp["2025"].iloc[-1] / sp["2010"].iloc[-1])
S["worst_drop_rank"] = [v["rank"] for v in out["years"]]; out["summary"] = S; print(json.dumps({k: v for k, v in S.items() if k != "three_year_list"})); (H / "results.json").write_text(json.dumps(out, indent=1))
