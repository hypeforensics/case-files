"""How much does the answer depend on the assumptions? One-week holds, buyers (and sellers) whose direction was right."""
import io, json, urllib.request, zipfile
import numpy as np, pandas as pd
from lev import *
W = 10080; n = len(o); v = n - W; e = c[np.arange(v) + W - 1]; R = {}
def share(q, s, m=slice(None)):
    w = ((e - o[:v]) * s > 0)[m]; g = ((q[:v] >= 0) & (q[:v] < W))[m]; return round((g & w).sum() / w.sum() * 100, 1)
D = {L: (dead(o, l, 1 / L - MM, 1), dead(o, h, 1 / L - MM, -1)) for L in LEV}; yr = pd.to_datetime(t[:v], unit="ms").year.values
R["base"] = {L: [share(D[L][0], 1), share(D[L][1], -1)] for L in LEV}
R["no_maintenance_margin"] = {L: share(dead(o, l, 1 / L, 1), 1) for L in LEV}
R["mm_0.5"] = {L: share(dead(o, l, 1 / L - .005, 1), 1) for L in (10, 20, 50, 100)}
R["by_year_long_100_50_20_10"] = {int(y): [share(D[L][0], 1, yr == y) for L in (100, 50, 20, 10)] for y in range(2020, 2027)}
R["close_only_100"] = share(dead(o, c, .006, 1), 1)            # the level must hold on the minute's close
R["daily_starts_100"] = share(D[100][0], 1, slice(0, None, 1440)); R["both_sides"] = {}
for L in LEV:
    a, b = 0, 0
    for q, s in ((D[L][0], 1), (D[L][1], -1)): w = (e - o[:v]) * s > 0; g = (q[:v] >= 0) & (q[:v] < W); a += (g & w).sum(); b += w.sum()
    R["both_sides"][L] = [round(a / b * 100, 1), int(a), int(b)]
up = e / o[:v] - 1; w = up > 0; R["right_long"] = {"n": int(w.sum()), "median_gain_pct": round(np.median(up[w]) * 100, 2)}
R["right_up_5pct_or_more"] = {L: share(D[L][0], 1, up >= .05) for L in LEV} | {"n": int((up >= .05).sum())}
q = D[100][0][:v]; g = (q >= 0) & (q < W) & w; R["right_dead_100_time"] = {"median_min": float(np.median(q[g])), "first_hour": round((q[g] < 60).mean() * 100, 1), "first_day": round((q[g] < 1440).mean() * 100, 1)}
A = q < 0; R["all_long_100_minutes"] = {"quartiles": [float(x) for x in np.percentile(np.where(D[100][0] < 0, 1e12, D[100][0]), [10, 25, 50, 75])]}
R["median_life_min"] = {L: float(np.median(np.where(D[L][0] < 0, 1e12, D[L][0]))) for L in LEV}
# average payoff on the stake for one-week holds, no fees: liquidated = -100%
R["avg_payoff_pct_of_stake"] = {}
for L in LEV:
    for k, (q, s) in {"long": (D[L][0], 1), "short": (D[L][1], -1)}.items():
        g = (q[:v] >= 0) & (q[:v] < W); R["avg_payoff_pct_of_stake"][f"{L}_{k}"] = [round(np.where(g, -100, s * up * L * 100).mean(), 1), round(np.mean(np.where(g, -100, s * up * L * 100) > 0) * 100, 1)]
# mark price instead of last price, six months
M = []
for m in ("2021-05", "2022-06", "2023-10", "2024-08", "2025-04", "2026-02"):
    for kind in ("markPriceKlines", "klines"):
        b = urllib.request.urlopen(f"https://data.binance.vision/data/futures/um/monthly/{kind}/BTCUSDT/1m/BTCUSDT-1m-{m}.zip", timeout=60).read(); zf = zipfile.ZipFile(io.BytesIO(b)); x = pd.read_csv(zf.open(zf.namelist()[0]), header=None, usecols=range(5), low_memory=False); x = x[pd.to_numeric(x[0], errors="coerce").notna()].astype(float).values
        if kind[0] == "m": mk = x
        else: la = x
    _, i1, i2 = np.intersect1d(mk[:, 0], la[:, 0], return_indices=True); mk, la = mk[i1], la[i2]; k = len(la); u = k - W; ww = la[W - 1: W - 1 + u, 4] > la[:u, 1]; r = [m]
    for lo in (la[:k, 3], mk[:k, 3]): qq = dead(la[:k, 1].copy(), lo.copy(), .006, 1)[:u]; r.append(round(((qq >= 0) & (qq < W) & ww).sum() / ww.sum() * 100, 1))
    r.append(k); M.append(r)
R["last_vs_mark_100x"] = M; Path("check.json").write_text(json.dumps(R, indent=1)); print(json.dumps(R))
