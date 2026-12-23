"""1) The same test on shuffled markets (the days of each market in random order: same moves, no memory). 2) Hourly Bitcoin.
3) The textbook trade: buy the level, stop at the swing low, target at the old high."""
from fib import *
rng = np.random.default_rng(15); D = {f.stem: pd.read_csv(f, index_col=0) for f in sorted((H / "data").glob("*.csv"))}; K, B = 3, .1; out = {}
def shuffled(x):
    pc = x.close.shift().values[1:]; q = np.log(x[["open", "high", "low", "close"]].values[1:] / pc[:, None])[rng.permutation(len(x) - 1)]; e = np.exp(np.r_[0, np.cumsum(q[:, 3])[:-1]]) * 100
    return pd.DataFrame(np.exp(q) * e[:, None], columns=["open", "high", "low", "close"])
def pool(M, K=K, B=B):
    W = N = 0
    for x in M: w, n, g = both(x, K, B); W = W + w; N = N + n
    return W, N
w, n = pool(D.values()); real = 100 * w / n; F = []
for r in range(200): a, b = pool([shuffled(x) for x in D.values()]); F.append(100 * a / b)
F = np.array(F); f = F.mean(0); nb = [i for i in range(71) if 55 <= i + 20 <= 68 and i + 20 not in (61, 62)]
bump = lambda c: c[..., 74] - c[..., nb].mean(-1)
out["real"] = real.round(2).tolist(); out["shuffled_mean"] = f.round(2).tolist(); out["shuffled_618_lo_hi"] = np.percentile(F[:, 74], [5, 95]).round(1).tolist(); out["n618"] = int(n[74]); out["touches_all"] = int(n[:71].sum())
out["bump_real"] = round(float(bump(real)), 2); out["bump_shuffled_5_95"] = np.percentile(bump(F), [5, 95]).round(2).tolist(); out["rank618"] = int((real[:71] > real[74]).sum()) + 1; out["pocket_62_65"] = round(float(real[[42, 43, 44, 45]].mean()), 1)
out["rank_each_fib"] = {k: int((real[:71] > real[71 + i]).sum()) + 1 for i, k in enumerate(("23.6", "38.2", "50", "61.8", "78.6"))}
per = []
for m, x in D.items(): a, b, g = both(x, K, B); per.append((m, int(b[74]), round(100 * a[74] / b[74], 1), round(100 * a[nb].sum() / b[nb].sum(), 1)))
out["markets"] = per; out["markets_618_better"] = sum(p[2] > p[3] for p in per)
b1 = pd.read_csv(H / "btc_1h.csv"); b1.columns = ["t", "open", "high", "low", "close"]; a, b, g = both(b1, K, B); c = 100 * a / b
out["btc_1h"] = {"n618": int(b[74]), "618": round(c[74], 1), "neighbours": round(c[nb].mean(), 1), "rank": int((c[:71] > c[74]).sum()) + 1, "curve": c[:71].round(2).tolist()}
@njit(cache=True)
def text(o, h, l, c, atr, K, LV):
    n = len(c); m = len(LV); W = np.zeros(m); N = np.zeros(m); lo = l[0]; hi = h[0]; up = 0; pl = 1e18; hs = -1e18; hp = -1e18; done = np.zeros(m, np.bool_)
    for i in range(1, n):
        a = atr[i - 1]
        if not a > 0: continue
        if up == 0:
            if l[i] < lo: lo = l[i]; hs = -1e18
            else: hs = max(hs, h[i])
            if c[i] - lo >= K * a: up = 1; hi = max(h[i], hs); pl = 1e18; done[:] = False
            continue
        if h[i] > hi: hi = h[i]; pl = 1e18; done[:] = False; continue
        if pl < 1e17 and hi - pl >= K * a and c[i] - pl >= K * a: lo = pl; hi = max(h[i], hp); pl = 1e18; done[:] = False; continue
        if l[i] < pl: pl = l[i]; hp = -1e18
        else: hp = max(hp, h[i])
        broken = l[i] <= lo
        for q in range(m):
            if done[q] or l[i] > hi - LV[q] * (hi - lo): continue
            done[q] = True
            if o[i] < hi - LV[q] * (hi - lo): continue
            if broken: N[q] += 1; continue
            for j in range(i + 1, n):
                if l[j] <= lo: N[q] += 1; break
                if h[j] >= hi: N[q] += 1; W[q] += 1; break
        if broken: up = 0; lo = l[i]; hs = -1e18
    return W, N
def trades(M):                                           # returns wins, trades for buying rises (0) and selling falls (1)
    Q = np.zeros((2, 2, len(LV)))
    for x in M:
        a = atr(x); v = [x[k].values.astype(float) for k in ("open", "high", "low", "close")]; t = x.close.max() * 2
        for s, y in enumerate((v, [t - v[0], t - v[2], t - v[1], t - v[3]])): p, q = text(*y, a, K, LV); Q[s, 0] += p; Q[s, 1] += q
    return Q
Q = trades(D.values()); Z = [trades([shuffled(x) for x in D.values()]) for _ in range(200)]; pct = lambda q: round(100 * q[0][74] / q[1][74], 1)
out["textbook"] = {"breakeven618": 38.2, "buy": pct(Q[0]), "buy_n": int(Q[0, 1, 74]), "sell": pct(Q[1]), "sell_n": int(Q[1, 1, 74]), "both": pct(Q.sum(0)), "shuffled_buy": round(float(np.mean([pct(z[0]) for z in Z])), 1), "shuffled_buy_5_95": np.percentile([pct(z[0]) for z in Z], [5, 95]).round(1).tolist(), "shuffled_sell": round(float(np.mean([pct(z[1]) for z in Z])), 1), "shuffled_both": round(float(np.mean([pct(z.sum(0)) for z in Z])), 1)}
(H / "check.json").write_text(json.dumps(out, indent=1, default=float))
for k, v in out.items(): print(k, v if len(str(v)) < 500 else str(v)[:300])
