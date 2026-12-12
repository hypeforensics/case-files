"""Case #005 - YouTube's 10 most viral trading strategies, on the same 20 markets.

Shared rules (identical for every strategy):
  - Daily candles from ./data/daily.pkl (Yahoo Finance, 2010 - 2026-11-30; run download_data.py first)
  - Long only. No leverage, the whole account in every trade.
  - Signals form on the candle's CLOSE and fill at the NEXT day's OPEN (no look-ahead).
  - Stops / targets intraday: if the price touches the level, fill at the level; if the open gaps past it, fill at the open.
    Stop and target on the same day: pessimistic, the stop.
  - Cost: 0.2% per round trip. Cash earns 0%.
  - Warm-up: no trades in the first 260 candles (so the 200-period averages settle);
    buy and hold starts on the same day (open of candle 260).
  - Where the video gives no exit rule, the exit we chose is marked "ours".

Output: results10.json, trades10.csv
"""
import json, pickle
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).parent
DATA = HERE / "data" / "daily.pkl"
COST = 0.002
WARM = 260


# ---------- indicators ----------
def ema(s, n): return s.ewm(span=n, adjust=False).mean()
def sma(s, n): return s.rolling(n).mean()

def rsi(c, n):
    d = c.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn)

def atr(df, n):
    h, l, c = df.High, df.Low, df.Close
    tr = pd.concat([h - l, (h - c.shift()).abs(), (l - c.shift()).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / n, adjust=False).mean()  # TradingView ta.atr (RMA)

def supertrend_up(df, n, mult):
    """True = uptrend (green). TradingView ta.supertrend logic, on closes."""
    a = atr(df, n).values
    hl2 = ((df.High + df.Low) / 2).values
    c = df.Close.values
    N = len(df)
    up, dn = hl2 - mult * a, hl2 + mult * a
    fu, fd = up.copy(), dn.copy()
    trend = np.ones(N, dtype=bool)
    for i in range(1, N):
        fu[i] = max(up[i], fu[i - 1]) if c[i - 1] > fu[i - 1] else up[i]
        fd[i] = min(dn[i], fd[i - 1]) if c[i - 1] < fd[i - 1] else dn[i]
        if trend[i - 1] and c[i] < fu[i]: trend[i] = False
        elif not trend[i - 1] and c[i] > fd[i]: trend[i] = True
        else: trend[i] = trend[i - 1]
    return trend

def stoch(df, k=14, sk=3, sd=3):
    ll, hh = df.Low.rolling(k).min(), df.High.rolling(k).max()
    raw = 100 * (df.Close - ll) / (hh - ll)
    K = raw.rolling(sk).mean()
    return K, K.rolling(sd).mean()

def cci(df, n):
    tp = (df.High + df.Low + df.Close) / 3
    m = tp.rolling(n).mean()
    md = tp.rolling(n).apply(lambda x: np.abs(x - x.mean()).mean(), raw=True)
    return (tp - m) / (0.015 * md)

def heikin(df):
    hc = (df.Open + df.High + df.Low + df.Close) / 4
    ho = np.empty(len(df)); ho[0] = (df.Open.iloc[0] + df.Close.iloc[0]) / 2
    hcv = hc.values
    for i in range(1, len(df)): ho[i] = (ho[i - 1] + hcv[i - 1]) / 2
    ho = pd.Series(ho, df.index)
    hh = pd.concat([df.High, ho, hc], axis=1).max(axis=1)
    hl = pd.concat([df.Low, ho, hc], axis=1).min(axis=1)
    return ho, hh, hl, hc

def recent(b, n):
    """True on any of the last n candles (today included)."""
    return b.astype(float).rolling(n, min_periods=1).max().astype(bool)

def xup(a, b): return (a > b) & (a.shift() <= b.shift())


# ---------- strategies: each returns its signal + exit definition ----------
# returned dict: entry (bool), stop (price series or None), rr (target in R), exit (bool, on the close),
#                  maxhold (candles), tgt_level (dynamic target level), exit_src ("video" / "ours")

def s1_macd(df):
    c = df.Close; m = ema(c, 12) - ema(c, 26); s = ema(m, 9)
    e = xup(m, s) & (m < 0) & (s < 0) & (c > ema(c, 200))
    return dict(entry=e, stop=df.Low.rolling(10).min(), rr=1.5, exit_src="video")

def s2_bb_rsi(df):
    c = df.Close; mid = sma(c, 30); lo = mid - 2 * c.rolling(30).std(ddof=0)
    e = (c < lo) & (rsi(c, 13) < 25)
    return dict(entry=e, exit=c >= mid, exit_src="ours")

def s3_rayner(df):
    c = df.Close; r = rsi(c, 10)
    e = (c > sma(c, 200)) & (r < 30)
    return dict(entry=e, exit=r > 40, maxhold=10, exit_src="video")

def s4_bb_reentry(df):
    c = df.Close; mid = sma(c, 20); lo = mid - 2 * c.rolling(20).std(ddof=0)
    below = c < lo
    e = (~below) & below.shift(fill_value=False)
    # stop: the lowest low of the outside-the-band spell (first close outside -> signal)
    lowv, bv = df.Low.values, below.values
    st = np.full(len(df), np.nan)
    for i in np.where(e.values)[0]:
        j = i - 1
        while j > 0 and bv[j - 1]: j -= 1
        st[i] = lowv[j:i + 1].min()
    return dict(entry=e, stop=pd.Series(st, df.index), tgt_level=ema(c, 9), exit_src="video")

def s5_cci(df):
    c = df.Close; e10, e30 = ema(c, 10), ema(c, 30); k = cci(df, 7)
    touch = recent(df.Low <= e10, 5)
    e = (e10 > e30) & touch & xup(k, pd.Series(-100.0, df.index))
    return dict(entry=e, stop=df.Low.rolling(10).min(), exit=e10 < e30, exit_src="ours")

def s6_heikin(df):
    ho, hh, hl, hc = heikin(df)
    K, D = stoch(df)
    body = (hc - ho).abs(); rng_ = (hh - hl).replace(0, np.nan)
    doji = (body / rng_ < 0.25) & (hh > pd.concat([ho, hc], axis=1).max(axis=1)) & (hl < pd.concat([ho, hc], axis=1).min(axis=1))
    strong = (hc > ho) & (hl >= ho - 1e-12) & (body / rng_ >= 0.5)  # green, no lower wick, big body
    e = strong & strong.shift(fill_value=False) & recent(doji.shift(2, fill_value=False), 3) & recent(K < 20, 10)
    # stop: the doji's low within the last 5 candles -> in practice the low of the last 5 candles
    return dict(entry=e, stop=df.Low.rolling(5).min(), exit=hc < ho, exit_src="ours")

def s7_combo(df):
    c = df.Close; K, D = stoch(df); m = ema(c, 12) - ema(c, 26); s = ema(m, 9)
    os_ = (K < 20) & (D < 20)
    # oversold within the last 10 candles, and %K has not reached 80 since
    idx = np.arange(len(df))
    last_os = pd.Series(np.where(os_.values, idx, np.nan), df.index).ffill()
    last_ob = pd.Series(np.where(((K > 80) | (D > 80)).values, idx, np.nan), df.index).ffill().fillna(-1)
    ok = (pd.Series(idx, df.index) - last_os <= 10) & (last_ob < last_os)
    e = ok & (rsi(c, 14) > 50) & xup(m, s)
    return dict(entry=e, stop=df.Low.rolling(10).min(), rr=1.5, exit_src="video")

def s8_dema_st(df):
    c = df.Close; e1 = ema(c, 200); dema = 2 * e1 - ema(e1, 200)
    up = pd.Series(supertrend_up(df, 12, 3), df.index)
    e = (c > dema) & up & ~up.shift(fill_value=True)
    return dict(entry=e, exit=~up, exit_src="video")

def s9_ichimoku(df):
    h, l, c = df.High, df.Low, df.Close
    ten = (h.rolling(9).max() + l.rolling(9).min()) / 2
    kij = (h.rolling(26).max() + l.rolling(26).min()) / 2
    sa = (ten + kij) / 2
    sb = (h.rolling(52).max() + l.rolling(52).min()) / 2
    D_ = 25  # TradingView: displacement 26 = plotted 25 candles ahead
    cloud_top_now = pd.concat([sa.shift(D_), sb.shift(D_)], axis=1).max(axis=1)   # cloud plotted at today
    cloud_top_lag = cloud_top_now.shift(D_)                                         # cloud 26 candles ago
    cond = (c > cloud_top_now) & (ten > kij) & (sa > sb) & (c > cloud_top_lag)      # chikou = today's close, 26 candles back
    e = cond & ~cond.shift(fill_value=False)
    return dict(entry=e, stop=kij, rr=2.0, exit_src="video")

def s10_donchian(df):
    c = df.Close; up = df.High.rolling(20).max(); lo = df.Low.rolling(20).min()
    e = (c > sma(c, 200)) & (up > up.shift()) & recent(lo < lo.shift(), 10)
    return dict(entry=e, stop=lo, rr=1.5, exit_src="video")


STRATS = [
    ("s1", "MACD + 200 EMA", "TradingLab", "86% win rate", 4674659, s1_macd),
    ("s2", "Bollinger + RSI", "TradingLab", "actually works", 1886309, s2_bb_rsi),
    ("s3", "RSI(10) pullback", "Rayner Teo", "88.89% win rate", 1801731, s3_rayner),
    ("s4", "Bollinger re-entry", "Trade Pro", "$1,000 to $50,000", 1315059, s4_bb_reentry),
    ("s5", "CCI + EMA 10/30", "Trader DNA", "better than RSI", 1076441, s5_cci),
    ("s6", "Heikin Ashi + Stochastic", "TradingLab", "simple & effective", 1029063, s6_heikin),
    ("s7", "Stochastic + RSI + MACD", "Data Trader", "proven 100x", 821172, s7_combo),
    ("s8", "DEMA 200 + Supertrend", "TradingLab", "130% in 2 months", 626976, s8_dema_st),
    ("s9", "Ichimoku cloud", "Trade Pro", "crazy results", 354014, s9_ichimoku),
    ("s10", "Donchian + 200 SMA", "Trading Rush", "best trend following ever", 347468, s10_donchian),
]


# ---------- simulation ----------
def simulate(df, spec):
    o, h, l, c = (df[k].values for k in ("Open", "High", "Low", "Close"))
    n = len(df); dates = df.index
    ent = spec["entry"].fillna(False).values
    stop = spec.get("stop"); stop = stop.values if stop is not None else None
    rr = spec.get("rr"); ex = spec.get("exit"); ex = ex.fillna(False).values if ex is not None else None
    mh = spec.get("maxhold"); tl = spec.get("tgt_level"); tl = tl.values if tl is not None else None
    trades, eq_daily = [], np.ones(n)
    eq, i = 1.0, WARM
    eq_daily[:WARM + 1] = 1.0
    last = WARM
    while i < n - 1:
        if not ent[i]:
            i += 1; continue
        ei = i + 1; entry = o[ei]
        sp = stop[i] if stop is not None else None
        if sp is not None and (not np.isfinite(sp) or sp >= entry):
            i += 1; continue  # open already below the stop: no trade
        tg = entry + rr * (entry - sp) if rr else None
        xi, px, why = None, None, None
        j = ei
        while j < n:
            if sp is not None:
                if j > ei and o[j] <= sp: xi, px, why = j, o[j], "stop"; break
                if l[j] <= sp: xi, px, why = j, sp, "stop"; break
            if tg is not None:
                if j > ei and o[j] >= tg: xi, px, why = j, o[j], "target"; break
                if h[j] >= tg: xi, px, why = j, tg, "target"; break
            if tl is not None and np.isfinite(tl[j - 1]):
                lv = tl[j - 1]  # previous candle's EMA9: a known level (entry day included)
                if j > ei and o[j] >= lv: xi, px, why = j, o[j], "target"; break
                if h[j] >= lv: xi, px, why = j, lv, "target"; break
            if j == n - 1: xi, px, why = j, c[j], "open"; break
            if (ex is not None and ex[j]) or (mh and j - ei + 1 >= mh):
                xi, px, why = j + 1, o[j + 1], "signal"; break
            j += 1
        # daily equity (exit day at the exit price)
        for k in range(last + 1, ei): eq_daily[k] = eq
        for k in range(ei, xi): eq_daily[k] = eq * c[k] / entry
        ret = px / entry - 1 - COST
        eq *= 1 + ret
        eq_daily[xi] = eq; last = xi
        trades.append(dict(entry_d=str(dates[ei].date()), exit_d=str(dates[xi].date()), entry=float(entry),
                           exit=float(px), ret=float(ret), why=why, bars=int(xi - ei)))
        i = xi if why != "open" else n
    for k in range(last + 1, n): eq_daily[k] = eq
    return trades, eq_daily


def mdd(curve):
    peak = np.maximum.accumulate(curve)
    return float((curve / peak - 1).min())


def main():
    data = pickle.load(open(DATA, "rb"))
    out = {"rules": {"fill": "next open", "cost": COST, "side": "long only", "cash": 0.0, "warmup_bars": WARM,
                     "sizing": "100% of equity per trade", "source": "Yahoo Finance daily"},
           "strategies": []}
    rows = []
    for sid, name, ch, claim, views, fn in STRATS:
        per = []
        for tk, v in data.items():
            df = v["df"]
            spec = fn(df)
            tr, eqd = simulate(df, spec)
            bh_curve = df.Close.values[WARM:] / df.Open.values[WARM]
            closed = [t for t in tr if t["why"] != "open"]
            wins = sum(t["ret"] > 0 for t in closed)
            sr = float(eqd[-1] - 1); bh = float(bh_curve[-1] - 1)
            tim = sum(t["bars"] for t in tr) / (len(df) - WARM)
            per.append(dict(ticker=tk, name=v["name"], start=str(df.index[WARM].date()), trades=len(tr),
                            closed=len(closed), wins=wins, winRate=(wins / len(closed)) if closed else None,
                            strategy=sr, buyHold=bh, beat=sr > bh, positive=sr > 0,
                            maxDD=mdd(eqd[WARM:]), bhMaxDD=mdd(bh_curve), timeInMarket=tim))
            for t in tr: rows.append(dict(strategy=sid, ticker=tk, **t))
        tot_closed = sum(p["closed"] for p in per); tot_wins = sum(p["wins"] for p in per)
        out["strategies"].append(dict(
            id=sid, name=name, channel=ch, claim=claim, views=views, exitSource=fn(data["SPY"]["df"])["exit_src"],
            markets=per,
            summary=dict(beat=sum(p["beat"] for p in per), positive=sum(p["positive"] for p in per),
                         trades=sum(p["trades"] for p in per), closed=tot_closed, wins=tot_wins,
                         winRate=tot_wins / tot_closed if tot_closed else None,
                         medianStrategy=float(np.median([p["strategy"] for p in per])),
                         medianBuyHold=float(np.median([p["buyHold"] for p in per])),
                         medianMaxDD=float(np.median([p["maxDD"] for p in per])),
                         medianBhMaxDD=float(np.median([p["bhMaxDD"] for p in per])),
                         medianTimeInMarket=float(np.median([p["timeInMarket"] for p in per])))))
    json.dump(out, open(HERE / "results10.json", "w"), indent=1)
    pd.DataFrame(rows).to_csv(HERE / "trades10.csv", index=False)
    print(f"{'id':4} {'strategy':26} {'beat':>4} {'pos':>4} {'trades':>6} {'win%':>6} {'medStrat':>9} {'medBH':>8} {'medDD':>7} {'inMkt':>6}")
    for s in out["strategies"]:
        m = s["summary"]
        wr = f"{m['winRate']*100:5.1f}" if m["winRate"] is not None else "  -  "
        print(f"{s['id']:4} {s['name']:26} {m['beat']:>4} {m['positive']:>4} {m['trades']:>6} {wr:>6} {m['medianStrategy']*100:8.0f}% {m['medianBuyHold']*100:7.0f}% {m['medianMaxDD']*100:6.0f}% {m['medianTimeInMarket']*100:5.0f}%")


if __name__ == "__main__":
    main()
