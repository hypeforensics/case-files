"""Right about the direction, liquidated anyway? BTCUSDT perpetual, 1-minute candles.
A buyer and a seller open a position at the open of EVERY minute, isolated margin, no added margin, no fees, no funding.
Liquidation: price moves 1/leverage minus the maintenance margin (0.4%, Binance's lowest BTC tier) against the entry. Last-trade highs and lows are used."""
import json
from pathlib import Path
import numba as nb, numpy as np
H = Path(__file__).parent; MM = .004
z = np.load(H / "data/btc_1m.npz"); t, o, h, l, c = (z[k] for k in "tohlc")
LEV = [2, 3, 5, 10, 20, 50, 100, 125]; HOR = {"1h": 60, "1d": 1440, "1w": 10080, "30d": 43200}

@nb.njit
def dead(o, x, d, side):
    """minutes until the level is touched, for every start: next index with x beyond o[i]*(1-side*d). Monotonic stack + binary search from the right."""
    n = len(o); out = np.full(n, -1, np.int64); st = np.empty(n, np.int64); m = 0
    for i in range(n - 1, -1, -1):
        while m and (x[st[m - 1]] - x[i]) * side >= 0: m -= 1
        st[m] = i; m += 1
        lv = o[i] * (1 - side * d); a, b = 0, m - 1; r = -1     # st[0..m-1]: indexes falling, x moves away from the level towards the top
        while a <= b:
            k = (a + b) // 2
            if (lv - x[st[k]]) * side >= 0: r = k; a = k + 1
            else: b = k - 1
        if r >= 0: out[i] = st[r] - i
    return out

def main():
    n = len(o); gap = np.diff(t) // 60000; out = {"minutes": n, "from": str(np.datetime64(int(t[0]), "ms")), "to": str(np.datetime64(int(t[-1]), "ms")), "gaps": int((gap > 1).sum()), "lev": {}}
    for L in LEV:
        d = 1 / L - MM; row = {"distance_pct": round(d * 100, 2)}
        for nm, x, s in (("long", l, 1), ("short", h, -1)):
            q = dead(o, x, d, s); r = {"never": int((q < 0).sum()), "median_min": float(np.median(np.where(q < 0, 1e12, q)))}
            for k, m in HOR.items():
                v = n - m; e = c[np.arange(v) + m - 1]; w = (e > o[:v]) if s == 1 else (e < o[:v]); g = (q[:v] >= 0) & (q[:v] < m)
                r[k] = {"liquidated": round(g.mean() * 100, 2), "right": round(w.mean() * 100, 2), "right_but_liquidated": round((g & w).sum() / w.sum() * 100, 2), "n": v, "right_n": int(w.sum()), "right_dead_n": int((g & w).sum())}
            row[nm] = r
        out["lev"][L] = row; print(L, json.dumps(row), flush=True)
    (H / "results.json").write_text(json.dumps(out, indent=1))
if __name__ == "__main__":
    # brute-force check of the search on random starts
    rng = np.random.default_rng(1); q = dead(o, l, .016, 1); u = dead(o, h, .016, -1)
    for i in rng.integers(0, len(o), 300):
        a = np.flatnonzero(l[i:] <= o[i] * .984); b = np.flatnonzero(h[i:] >= o[i] * 1.016); assert q[i] == (a[0] if len(a) else -1) and u[i] == (b[0] if len(b) else -1)
    print("check ok"); main()
