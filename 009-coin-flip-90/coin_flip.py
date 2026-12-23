"""A coin flip decides buy or sell on EUR/USD. Take profit 10 pips, stop loss 110 pips. No indicator, no signal.
Real 1-minute candles 2016-2025 (HistData.com). One trade at a time; the next flip is on the next candle.
Spread: 1 pip. If one candle touches both levels, it counts as a loss. Prices are bid; buys pay the spread at entry, sells at exit.
"""
import json, sys, zipfile
from pathlib import Path
import numba as nb
import numpy as np
import pandas as pd

HERE = Path(__file__).parent
DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "data"
PIP, YEARS = 1e-4, range(2016, 2026)


def load(pair="EURUSD"):
    out = []
    for y in YEARS:
        z = zipfile.ZipFile(DATA / f"{pair}_M1_{y}.zip")
        name = [n for n in z.namelist() if n.lower().endswith(".csv")][0]
        out.append(pd.read_csv(z.open(name), sep=";", header=None, names=["t", "o", "h", "l", "c", "v"]))
    d = pd.concat(out)
    d["t"] = pd.to_datetime(d.t, format="%Y%m%d %H%M%S")
    return d.drop_duplicates("t").sort_values("t").reset_index(drop=True)


@nb.njit(cache=True)
def run(o, h, l, c, seed, tp, sl, spread):
    np.random.seed(seed)
    n = len(o); pnl = np.empty(200000); at = np.empty(200000, np.int64); side = np.empty(200000, np.int8); k = 0; i = 0
    while i < n - 1:
        up = np.random.random() < 0.5
        e = o[i] + spread if up else o[i]          # buy at ask, sell at bid
        r = np.nan; j = i
        while j < n:
            if up:
                if l[j] <= e - sl: r = min(o[j], e - sl) - e if j > i else -sl; break
                if h[j] >= e + tp: r = tp; break
            else:
                if h[j] + spread >= e + sl: r = e - max(o[j] + spread, e + sl) if j > i else -sl; break
                if l[j] + spread <= e - tp: r = tp; break
            j += 1
        if np.isnan(r): break                       # still open at the end of the data: not counted
        pnl[k] = r; at[k] = j; side[k] = 1 if up else -1; k += 1; i = j + 1
    return pnl[:k], at[:k], side[:k]


if __name__ == "__main__":
    d = load(); a = [d[x].values for x in "ohlc"]
    res = {"candles": len(d), "from": str(d.t.iloc[0]), "to": str(d.t.iloc[-1]), "runs": {}}
    for name, tp, sl, sp in [("tp10_sl110_spread1", 10, 110, 1), ("tp10_sl110_spread0", 10, 110, 0), ("tp10_sl10_spread1", 10, 10, 1), ("tp110_sl10_spread1", 110, 10, 1)]:
        W, T, P, G = [], [], [], []
        for s in range(1000):
            p, _, _ = run(*a, s, tp * PIP, sl * PIP, sp * PIP); p = p / PIP
            W.append((p > 0).mean() * 100); T.append(len(p)); P.append(p.sum())
            w = np.r_[False, p > 0, False]; z = np.flatnonzero(~w); G.append(int(np.diff(z).max() - 1))
        W, T, P, G = map(np.array, (W, T, P, G))
        res["runs"][name] = {"flippers": 1000, "win_rate_avg": round(W.mean(), 2), "win_rate_min": round(W.min(), 2), "win_rate_max": round(W.max(), 2), "trades_avg": round(T.mean(), 1), "pips_avg": round(P.mean(), 1), "pips_median": round(float(np.median(P)), 1), "pips_best": round(P.max(), 1), "pips_worst": round(P.min(), 1), "ended_in_profit": int((P > 0).sum()), "longest_win_streak_avg": round(G.mean(), 1), "longest_win_streak_max": int(G.max())}
    p, at, side = run(*a, 7, 10 * PIP, 110 * PIP, 1 * PIP); p = p / PIP
    res["one_flipper_seed7"] = {"trades": len(p), "wins": int((p > 0).sum()), "win_rate": round((p > 0).mean() * 100, 2), "pips": round(p.sum(), 1), "first_losses_at": [int(x) + 1 for x in np.flatnonzero(p < 0)[:8]]}
    (HERE / "results.json").write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))
