"""Same test, ten million people, to pin down the rare winners. Also the exact answer for a fixed win rate."""
import json, numpy as np, numba as nb
from plan20 import *
nb.set_num_threads(12); d = load(); a = [d[x].values for x in "ohl"]; N = 10_000_000
res, tr, w, pk = real(*a, N, 50_000_000, 20 * PIP, 15 * PIP, PIP); ok = np.flatnonzero(res)
o = {"people": N, "reached_goal": int(res.sum()), "per_million": res.sum() / N * 1e6, "one_in": round(N / res.sum()), "win_rate_pct": round(w.sum() / tr.sum() * 100, 2), "winners_win_rate_pct": round(w[ok].sum() / tr[ok].sum() * 100, 1), "winners_median_trades": int(np.median(tr[ok])), "median_trades": int(np.median(tr)), "never_above_100_pct": round((pk < 100).mean() * 100, 2), "above_1000_per_million": round((pk >= 1000).mean() * 1e6), "median_peak": round(float(np.median(pk)), 2), "never_won_a_floor_pct": round((pk < 26).mean() * 100, 1)}
json.dump(o, open("results_10m.json", "w"), indent=1); print(json.dumps(o))
