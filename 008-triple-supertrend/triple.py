"""Trade Pro's Triple Supertrend (video HpNZ2VpZzSE), rebuilt from its transcript, on 1-hour candles.
200 EMA filter; Stoch RSI (3,3,14,14) crosses back from below 20 / above 80; Supertrends (12,3) (11,2) (10,1).
Long: close above the EMA, at least 2 Supertrend lines below price. If only 1 line agrees at the cross, wait for the second while %K has not passed 50.
Stop: the second closest agreeing line. Target: 1.5 times the risk. One trade at a time.
Signal at the hourly close, entry at the next hour's open, stop and target checked on 1-minute candles (both touched in one minute = loss).
"""
import json, sys, zipfile
from pathlib import Path
import numba as nb
import numpy as np
import pandas as pd

HERE = Path(__file__).parent
#          pip, spread in pips
PAIRS = {"EURUSD": (1e-4, 1.0), "GBPUSD": (1e-4, 1.5), "AUDUSD": (1e-4, 1.2), "NZDUSD": (1e-4, 1.8), "USDCAD": (1e-4, 1.5), "USDCHF": (1e-4, 1.5),
         "USDJPY": (1e-2, 1.2), "EURJPY": (1e-2, 1.8), "GBPJPY": (1e-2, 2.5), "XAUUSD": (1e-1, 3.0)}


def m1(pair):
    out = []
    for f in sorted((HERE / "data").glob(f"{pair}_M1_*.zip")):
        z = zipfile.ZipFile(f); name = [n for n in z.namelist() if n.lower().endswith(".csv")][0]
        out.append(pd.read_csv(z.open(name), sep=";", header=None, names=["t", "o", "h", "l", "c", "v"]))
    d = pd.concat(out); d["t"] = pd.to_datetime(d.t, format="%Y%m%d %H%M%S")
    return d.drop_duplicates("t").sort_values("t").reset_index(drop=True)


def rma(x, n):
    return pd.Series(x).ewm(alpha=1 / n, adjust=False, min_periods=n).mean().values


@nb.njit
def st(h, l, c, atr, mult):
    n = len(c); line = np.full(n, np.nan); d = np.ones(n, np.int8); up = dn = np.nan
    for i in range(1, n):
        if np.isnan(atr[i]): continue
        m = (h[i] + l[i]) / 2; u, w = m - mult * atr[i], m + mult * atr[i]
        if not np.isnan(up):
            pu, pw = up, dn
            if c[i - 1] > pu: u = max(u, pu)
            if c[i - 1] < pw: w = min(w, pw)
            d[i] = 1 if d[i - 1] == -1 and c[i] > pw else -1 if d[i - 1] == 1 and c[i] < pu else d[i - 1]
        up, dn = u, w; line[i] = u if d[i] == 1 else w
    return line, d


def hourly(d):
    k = d.t.dt.floor("h"); g = d.groupby(k)
    x = pd.DataFrame({"o": g.o.first(), "h": g.h.max(), "l": g.l.min(), "c": g.c.last(), "first": g.apply(lambda q: q.index[0], include_groups=False)})
    return x


@nb.njit
def trades(c, ema, k, dd, lines, dirs, first, mo, mh, ml, sp, start):
    n = len(c); M = len(mo); out = []; busy = -1; wait = 0
    for i in range(start, n - 1):
        kp, dp = k[i - 1], dd[i - 1]
        up = kp <= dp and k[i] > dd[i] and min(kp, k[i]) < 20; dn = kp >= dp and k[i] < dd[i] and max(kp, k[i]) > 80
        if up: wait = 1
        elif dn: wait = -1
        if wait == 1 and k[i] > 50 and not up: wait = 0
        if wait == -1 and k[i] < 50 and not dn: wait = 0
        if wait == 0: continue
        s = wait
        if (c[i] - ema[i]) * s <= 0: continue
        ok = [lines[j, i] for j in range(3) if dirs[j, i] == s and (c[i] - lines[j, i]) * s > 0]
        if len(ok) < 2: continue
        wait = 0
        if first[i + 1] <= busy: continue
        ok.sort(); stop = ok[-2] if s == 1 else ok[1]
        a = first[i + 1]; e = mo[a] + sp if s == 1 else mo[a]; r = (e - stop) * s
        if r <= 0: continue
        tgt = e + 1.5 * r * s; j = a; res = np.nan
        while j < M:
            if s == 1:
                if ml[j] <= stop: res = (min(mo[j], stop) if j > a else stop) - e; break
                if mh[j] >= tgt: res = 1.5 * r; break
            else:
                if mh[j] + sp >= stop: res = e - (max(mo[j] + sp, stop) if j > a else stop); break
                if ml[j] + sp <= tgt: res = 1.5 * r; break
            j += 1
        if np.isnan(res): break
        busy = j; out.append((a, j, s, e, stop, tgt, res / r))
    return out


def run(pair, spread=None):
    pip, sp = PAIRS[pair]; sp = (sp if spread is None else spread) * pip
    d = m1(pair); x = hourly(d); o, h, l, c = (x[q].values for q in "ohlc")
    ema = pd.Series(c).ewm(span=200, adjust=False).mean().values
    dl = np.diff(c, prepend=c[0]); rs = rma(np.maximum(dl, 0), 14) / rma(np.maximum(-dl, 0), 14); rsi = pd.Series(100 - 100 / (1 + rs))
    lo, hi = rsi.rolling(14).min(), rsi.rolling(14).max(); k = ((rsi - lo) / (hi - lo) * 100).rolling(3).mean(); dd = k.rolling(3).mean()
    tr = np.maximum(h - l, np.maximum(abs(h - np.r_[c[0], c[:-1]]), abs(l - np.r_[c[0], c[:-1]])))
    L, D = zip(*(st(h, l, c, rma(tr, n), float(m)) for n, m in [(12, 3), (11, 2), (10, 1)]))
    t = trades(c, ema, k.values, dd.values, np.array(L), np.array(D), x["first"].values.astype(np.int64), d.o.values, d.h.values, d.l.values, sp, 600)
    f = pd.DataFrame(t, columns=["a", "b", "side", "entry", "stop", "target", "r"]); f["t_in"] = d.t.values[f.a]; f["t_out"] = d.t.values[f.b]; f["pair"] = pair
    return f, d


def stat(f):
    r = f.r.values; eq = np.cumprod(1 + 0.01 * r)
    return {"trades": len(r), "win_rate": round((r > 0).mean() * 100, 1), "sum_r": round(r.sum(), 1), "ret_1pct_risk": round((eq[-1] - 1) * 100, 1), "max_dd": round(((eq / np.maximum.accumulate(np.r_[1, eq])[1:]) - 1).min() * 100, 1)}


if __name__ == "__main__":
    out, allt = {"pairs": {}}, []
    for p in PAIRS:
        if not list((HERE / "data").glob(f"{p}_M1_*.zip")): print("no data", p); continue
        f, d = run(p); g, _ = run(p, 0)
        out["pairs"][p] = {"from": str(d.t.iloc[0])[:10], "to": str(d.t.iloc[-1])[:10], "with_spread": stat(f), "no_spread": stat(g)}; allt.append(f)
        print(p, out["pairs"][p], flush=True)
        if p == "EURUSD":
            for nm, q in [("with_spread", f), ("no_spread", g)]:
                w = q[(q.t_in >= "2020-07-01") & (q.t_in < "2021-04-17")]; out[f"video_window_{nm}"] = stat(w)
                s = pd.Series(q.r.values).rolling(100).sum().dropna(); wr = pd.Series((q.r.values > 0) * 100.).rolling(100).mean().dropna()
                out[f"rolling100_{nm}"] = {"windows": len(s), "best_r": round(s.max(), 1), "worst_r": round(s.min(), 1), "median_r": round(s.median(), 1), "at_least_40r": int((s >= 40).sum()), "win_56_or_more": int((wr >= 56).sum()), "best_window_from": str(q.t_in.iloc[int(s.idxmax()) - 99])[:10], "best_window_to": str(q.t_in.iloc[int(s.idxmax())])[:10]}
                out[f"years_{nm}"] = {int(y): stat(v) for y, v in q.groupby(q.t_in.dt.year)}
    pd.concat(allt).to_csv(HERE / "trades.csv", index=False)
    (HERE / "results.json").write_text(json.dumps(out, indent=1)); print(json.dumps({k: v for k, v in out.items() if k != "pairs"}, indent=0))
