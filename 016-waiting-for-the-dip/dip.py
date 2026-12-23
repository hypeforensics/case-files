"""You have the money today and wait for a dip: the first close D% below the highest close since you started waiting.
Every trading day is a starting day. What do you pay compared with buying at the first day's close?"""
import json
from pathlib import Path
import numpy as np, pandas as pd
from numba import njit
H = Path(__file__).parent
@njit(cache=True)
def wait(c, d):
    n = len(c); day = np.full(n, -1); 
    for i in range(n - 1):
        hi = c[i]
        for j in range(i + 1, n):
            if c[j] > hi: hi = c[j]
            elif c[j] <= hi * (1 - d): day[i] = j; break
    return day
@njit(cache=True)
def wait_abs(c, d):                      # the other reading: D% below the price of the day you started
    n = len(c); day = np.full(n, -1)
    for i in range(n - 1):
        for j in range(i + 1, n):
            if c[j] <= c[i] * (1 - d): day[i] = j; break
    return day
def load(k, a=None, b=None): s = pd.read_csv(H / "data" / f"{k}.csv", index_col=0, parse_dates=True).iloc[:, 0]; return s[a:b]
def row(s, d, cash=None):
    c = s.values; w = wait(c, d); n = len(c) - 1; ok = w[:n] >= 0; i = np.flatnonzero(ok); r = c[w[i]] / c[i]
    if cash is not None: r = r / (cash[w[i]] / cash[i])
    y = (s.index.values[w[i]] - s.index.values[i]) / np.timedelta64(1, "D") / 365.25
    return {"starts": int(n), "never": round(100 * (1 - len(i) / n), 1), "dearer": round(100 * (r > 1).sum() / n, 1), "cheaper": round(100 * (r < 1).sum() / n, 1), "dearer_of_filled": round(100 * (r > 1).mean(), 1), "median_paid": round(float(np.median(r)), 3), "mean_paid": round(float(r.mean()), 3), "worst_paid": round(float(r.max()), 2), "worst_start": str(s.index[i[r.argmax()]].date()), "worst_buy": str(s.index[w[i[r.argmax()]]].date()), "median_wait_y": round(float(np.median(y)), 2), "max_wait_y": round(float(y.max()), 1), "best_paid": round(float(r.min()), 2)}
if __name__ == "__main__":
    O = {}; sh = pd.read_csv(H / "data/shiller.csv", index_col=0, parse_dates=True); rate = sh["Long Interest Rate"] / 100
    for nm, s in {"sp500_1950": load("sp500", "1950"), "sp500_1928": load("sp500"), "sp500_1950_1987": load("sp500", "1950", "1987"), "sp500_1988": load("sp500", "1988"), "sp500_2010": load("sp500", "2010"), "nasdaq": load("nasdaq"), "nikkei_1965": load("nikkei"), "nikkei_1990": load("nikkei", "1990"), "btc": load("btc")}.items():
        for d in (.05, .1, .2, .3): O[f"{nm}_{int(d*100)}"] = v = row(s, d); print(nm, int(d * 100), {k: float(v[k]) for k in ("starts", "never", "dearer", "cheaper", "median_paid", "mean_paid", "worst_paid", "median_wait_y", "max_wait_y")})
    tr = load("sp500_tr"); day = pd.Series(tr.index[1:] - tr.index[:-1]).dt.days.values; rt = rate.reindex(tr.index, method="ffill").ffill().values; cash = np.r_[1, np.cumprod(1 + rt[:-1] * day / 365)]
    for d in (.05, .1, .2, .3): O[f"tr_cash_{int(d*100)}"] = v = row(tr, d, cash); print("dividends and interest on the waiting cash, since 1988", int(d * 100), v["never"], v["dearer"], v["cheaper"], v["median_paid"], v["mean_paid"])
    s = load("sp500", "1950"); c = s.values
    for d in (.1, .2): w = wait_abs(c, d); print("%d%% below the arrival price" % (d * 100), "never came", round(100 * (w[:-1] < 0).mean(), 1))
    # started exactly at a dip-free high vs already in a drawdown
    hi = np.maximum.accumulate(c); w = wait(c, .2); at = np.flatnonzero((c[:-1] == hi[:-1]) & (w[:-1] >= 0)); print("started on a record day", len(at), "paid more", round(100 * (c[w[at]] > c[at]).mean(), 1), "median", round(np.median(c[w[at]] / c[at]), 3))
    eps = sorted(set(w[w >= 0])); print("boarding days", [(str(s.index[e].date()), int((w == e).sum())) for e in eps if (w == e).sum() > 5])
    (H / "results.json").write_text(json.dumps(O, indent=1))
