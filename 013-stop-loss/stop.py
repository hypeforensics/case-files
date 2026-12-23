"""The same trades with and without a stop loss. Buy at the open of every single trading day, sell at the close HOLD days later.
With a stop: out at the stop price if the day's low touches it, or at the open if the market opens below it. No signals, so no strategy is being judged.
Each market gets the same weight (its average is taken first)."""
import json, sys, warnings
warnings.simplefilter("ignore")
from pathlib import Path
import numpy as np, pandas as pd
OLD = "old" in sys.argv; H = Path(__file__).parent; F = sorted((H / ("data/old" if OLD else "data")).glob("*.csv")); out = {}
def sim(x, hold, stop):
    o, l, c = (x[k].values for k in ("open", "low", "close")); n = len(o) - hold; e = o[:n]; end = c[hold - 1: hold - 1 + n] / e - 1; r = end.copy(); hit = np.zeros(n, bool); day = np.full(n, -1)
    lv = e * (1 - stop)
    for d in range(hold):
        op, lo = o[d: d + n], l[d: d + n]; k = ~hit & (lo <= lv); px = np.where((op < lv) & (d > 0), op, lv); r[k] = px[k] / e[k] - 1; day[k] = d; hit |= k
    return end, r, hit, day
for hold in (21, 63, 126):
    for stop in (.02, .05, .08, .10, .15, .20):
        R = []
        for f in F:
            x = pd.read_csv(f, index_col=0); e, r, h, d = sim(x, hold, stop)
            R.append({"m": f.stem, "n": len(e), "hit": h.mean(), "stopped_would_recover_to_profit": (e[h] > 0).mean(), "stopped_would_be_better_than_stop": (e[h] > r[h]).mean(), "avg_no": e.mean(), "avg_stop": r.mean(), "win_no": (e > 0).mean(), "win_stop": (r > 0).mean(), "worst_no": e.min(), "worst_stop": r.min(), "p5_no": np.percentile(e, 5), "p5_stop": np.percentile(r, 5), "below_stop_level_at_end_no": (e < -stop).mean(), "gap_beyond": (r[h] < -stop - 1e-9).mean(), "saved_avg": (r[h] - e[h])[e[h] < r[h]].mean(), "cost_avg": (e[h] - r[h])[e[h] > r[h]].mean(), "first10": (d[h] < 10).mean()})
        q = pd.DataFrame(R).set_index("m"); a = (q.drop(columns="n").mean() * 100).round(2); a["markets_better_avg_with_stop"] = int((q.avg_stop > q.avg_no).sum()); a["worst_no_min"] = round(q.worst_no.min() * 100, 1); a["worst_stop_min"] = round(q.worst_stop.min() * 100, 1); a["trades"] = int(q.n.sum()); out[f"{hold}d_{int(stop*100)}"] = {"mean": a.to_dict(), "markets": (q * 1).round(4).to_dict("index")}
t = pd.DataFrame({k: v["mean"] for k, v in out.items()}).T
print(t[["hit", "stopped_would_recover_to_profit", "stopped_would_be_better_than_stop", "avg_no", "avg_stop", "win_no", "win_stop", "p5_no", "p5_stop", "worst_no_min", "worst_stop_min", "saved_avg", "cost_avg", "gap_beyond", "markets_better_avg_with_stop", "trades"]].to_string())
print(pd.DataFrame(out["63d_10"]["markets"]).T[["n", "hit", "stopped_would_be_better_than_stop", "avg_no", "avg_stop", "worst_no", "worst_stop"]].to_string())
(H / ("results_2000s.json" if OLD else "results.json")).write_text(json.dumps(out, indent=1, default=float))
