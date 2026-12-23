"""Numbers for the film: buyers and sellers together, plus 100 real crossings whose outcomes match the shares (84 / 61 / 19 / 3 / 0)."""
import json
import numpy as np, pandas as pd
from lev import *
W = 10080; n = len(o); v = n - W; e = c[np.arange(v) + W - 1]; up = e / o[:v] - 1; yr = pd.to_datetime(t[:v], unit="ms").year.values
Q = {L: [dead(o, l, 1 / L - MM, 1)[:v], dead(o, h, 1 / L - MM, -1)[:v]] for L in (2, 10, 20, 50, 100)}
right = np.concatenate([up > 0, up < 0]); q = {L: np.concatenate(Q[L]) for L in Q}; mv = np.concatenate([up, -up]); Y = np.concatenate([yr, yr]); out = {"right": int(right.sum()), "all": 2 * v, "ties": int((up == 0).sum())}
g = {L: (q[L] >= 0) & (q[L] < W) for L in Q}; d = q[100][right & g[100]]
out["dead"] = {L: [int((g[L] & right).sum()), round((g[L] & right).sum() / right.sum() * 100, 1)] for L in Q}
out["dead100_of_right_by"] = {k: round((d < m).sum() / right.sum() * 100, 1) for k, m in (("1h", 60), ("4h", 240), ("1d", 1440), ("2d", 2880), ("4d", 5760))}; out["dead100_median_min"] = float(np.median(d))
b = right & (mv >= .05); out["right_by_5"] = {"n": int(b.sum()), "dead100": round((b & g[100]).sum() / b.sum() * 100, 1)}
out["by_year"] = {int(y): round((right & g[100] & (Y == y)).sum() / (right & (Y == y)).sum() * 100, 1) for y in range(2020, 2027)}
a = np.concatenate([dead(o, l, .006, 1), dead(o, h, .006, -1)]); a = np.where(a < 0, 10**12, a); out["everyone_100"] = {"median_min": float(np.median(a)), "within_1h": round((a < 60).mean() * 100, 1), "within_1w_right_or_wrong": round(g[100].mean() * 100, 1)}
band = [("10", g[10], 3), ("20", g[20] & ~g[10], 16), ("50", g[50] & ~g[20], 42), ("100", g[100] & ~g[50], 23), ("ok", ~g[100], 16)]; pool = [np.flatnonzero(right & m) for _, m, _ in band]
for seed in range(100000):                    # first draw that also matches the 1-hour and 1-day shares
    rng = np.random.default_rng(seed); pick = [rng.choice(p, k, replace=False) for p, (_, _, k) in zip(pool, band)]; dd = np.concatenate([q[100][x] for x in pick[:4]])
    if (dd < 60).sum() == 19 and (dd < 1440).sum() == 71: break
out["seed"] = seed; S = []
for (nm, m, k), P in zip(band, pick):
    for i in P:
        j, s = int(i % v), 1 if i < v else -1; p = [round(float((c[min(j + z * 120, j + W) - 1] if z else o[j]) / o[j] - 1) * 100 * s, 2) for z in range(85)]
        S.append({"b": nm, "s": s, "at": str(np.datetime64(int(t[j]), "ms"))[:16], "p": p, "d": {L: (int(q[L][i]) if g[L][i] else -1) for L in (100, 50, 20, 10)}})
rng.shuffle(S); out["sample_check"] = {L: sum(x["d"][L] >= 0 for x in S) for L in (100, 50, 20, 10)}; (H / "film.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out))
