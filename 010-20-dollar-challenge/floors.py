"""How many of the ten million people ever reached each floor (same seeds as more.py). Also one sample path for the video."""
import json, numpy as np, numba as nb
from plan20 import *
nb.set_num_threads(12); d = load(); a = [d[x].values for x in "ohl"]; N = 10_000_000
res, tr, w, pk = real(*a, N, 50_000_000, 20 * PIP, 15 * PIP, PIP)
fl = [int((pk >= 20 * 1.3 ** k * 0.9999).sum()) for k in range(31)]
json.dump({"floors": fl, "goal": int(res.sum()), "levels": [round(20 * 1.3 ** k, 2) for k in range(31)], "trades_pct": {str(q): int(np.percentile(tr, q)) for q in (25, 50, 75, 90)}}, open("floors.json", "w")); print(fl)
