"""Does price bounce at 61.8% more often than at any other level?
A swing = a confirmed low, then the running high after it (or the mirror image). As price falls back, every whole-percent level from 20% to 90% of the swing
is an order: the first touch counts once per swing high. Bounce = price moves BAND x swing size back up before it moves the same distance further down.
Nothing from the future is used: the low is confirmed by a K x ATR rise, the high is the highest price so far."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from numba import njit
H = Path(__file__).parent; LV = np.r_[np.arange(20, 91) / 100., [.236, .382, .5, .618, .786]]
@njit(cache=True)
def run(o, h, l, c, atr, K, band, LV):
    n = len(c); m = len(LV); W = np.zeros(m); N = np.zeros(m); G = np.zeros(m)
    lo = l[0]; hi = h[0]; up = 0; pl = 1e18; hs = -1e18; hp = -1e18   # hs / hp: highest price since the low being watched
    # up=1: low confirmed, hi = highest so far
    done = np.zeros(m, np.bool_)
    for i in range(1, n):
        a = atr[i - 1]
        if not a > 0: continue
        if up == 0:
            if l[i] < lo: lo = l[i]; hs = -1e18
            else: hs = max(hs, h[i])
            if c[i] - lo >= K * a: up = 1; hi = max(h[i], hs); pl = 1e18; done[:] = False
            continue
        if h[i] > hi:
            hi = h[i]; pl = 1e18; done[:] = False; continue           # same bar: order of high and touch unknown, skip
        if pl < 1e17 and hi - pl >= K * a and c[i] - pl >= K * a:   # a new low is confirmed: the next swing starts there
            lo = pl; hi = max(h[i], hp); pl = 1e18; done[:] = False; continue
        if l[i] < pl: pl = l[i]; hp = -1e18
        else: hp = max(hp, h[i])
        R = hi - lo; broken = l[i] <= lo   # broken = the swing ends today; orders filled on the way down still count
        for q in range(m):
            if done[q]: continue
            p = hi - LV[q] * R
            if l[i] <= p:
                done[q] = True; e = p
                if o[i] < p: G[q] += 1; continue            # opened past the level: no fill there
                t = e + band * R; s = e - band * R; res = -1
                if l[i] <= s: res = 0                        # same bar: count as a loss
                else:
                    for j in range(i + 1, n):
                        if l[j] <= s: res = 0; break
                        if h[j] >= t: res = 1; break
                if res >= 0: N[q] += 1; W[q] += res
        if broken: up = 0; lo = l[i]; hs = -1e18
    return W, N, G
def atr(x, k=14): t = np.maximum(x.high, x.close.shift()) - np.minimum(x.low, x.close.shift()); return t.rolling(k).mean().bfill().values
def both(x, K, band):
    a = atr(x); v = [x[k].values.astype(float) for k in ("open", "high", "low", "close")]; w1, n1, g1 = run(*v, a, K, band, LV)
    M = x.close.max() * 2; y = [M - v[0], M - v[2], M - v[1], M - v[3]]; w2, n2, g2 = run(*y, a, K, band, LV); return w1 + w2, n1 + n2, g1 + g2
if __name__ == "__main__":
    D = {f.stem: pd.read_csv(f, index_col=0) for f in sorted((H / "data").glob("*.csv"))}; S = {}
    for K in (3, 5, 8):
        for band in (.05, .1, .2):
            W = N = 0
            for x in D.values(): w, n, g = both(x, K, band); W = W + w; N = N + n
            r = 100 * W / N; g = r[:71]; f = dict(zip(("23.6", "38.2", "50", "61.8", "78.6"), r[71:].round(1))); near = r[[i for i in range(71) if 55 <= i + 20 <= 68 and i + 20 not in (61, 62)]].mean()
            S[f"{K}_{band}"] = {"curve": g.round(2).tolist(), "n": N[:71].astype(int).tolist(), "fib": {k: float(v) for k, v in f.items()}, "n618": int(N[74]), "near": round(float(near), 2), "rank618": int((g > r[74]).sum()) + 1}
            print(K, band, "n618", int(N[74]), "fib", f, "55-68 neighbours", round(near, 1), "rank", S[f"{K}_{band}"]["rank618"], "/72 best level", int(g.argmax()) + 20, round(g.max(), 1), "lowest", round(g.min(), 1))
    (H / "results.json").write_text(json.dumps(S, indent=1))
