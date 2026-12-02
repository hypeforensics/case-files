"""Case #002, test B: "I let Claude trade for a month and made $102k" (+155% in May 2026).

Question: was it skill, or leverage plus a strong month?

1. Approximate the video's portfolio in May 2026: long-dated call options (LEAPs, Jan 2027 expiry) on
   NOK ($20 strike), NOW ($120 strike), HIMS and NBIS (assumed ~30% out of the money), plus shares of OSCR and MP.
   Equal weight (the video does not give position sizes).
2. Random baseline: every month 2016-2026, pick 6 random S&P 1500 stocks that had "sold off"
   (>= 20% below their 3-month high, price >= $5), same structure: 4 LEAPs (30% OTM, ~8.5 months) + 2 share positions.
   10,000 random portfolios per month.

Option prices are NOT historical quotes (those are not free). They are Black-Scholes estimates using each stock's
trailing 60-day realised volatility, r = 4%. This is an approximation and is stated as such.
Universe = current index members (survivorship bias: dead companies are missing, which makes random picks look better).
"""
import json, math
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).parent
R = 0.04
rng = np.random.default_rng(7)


def ncdf(x):
    return 0.5 * (1 + np.vectorize(math.erf)(x / math.sqrt(2)))


def bs_call(S, K, T, sig):
    S, K, T, sig = map(np.asarray, (S, K, T, sig))
    T = np.maximum(T, 1e-6)
    d1 = (np.log(S / K) + (R + sig ** 2 / 2) * T) / (sig * np.sqrt(T))
    d2 = d1 - sig * np.sqrt(T)
    return S * ncdf(d1) - K * np.exp(-R * T) * ncdf(d2)


px = pd.read_pickle(HERE / "data" / "stocks_close.pkl").dropna(axis=1, how="all")
rets = np.log(px).diff()
vol = (rets.rolling(60).std() * math.sqrt(252)).clip(lower=0.2)
hi63 = px.rolling(63).max()
uni = json.load(open(HERE / "universe.json"))
members = sorted({x["t"] for k in uni for x in uni[k]} & set(px.columns))


def month_bounds(year, month):
    m = px.loc[f"{year}-{month:02d}"]
    return m.index[0], m.index[-1]


def leap_return(S0, S1, K, T0, sig):
    c0 = bs_call(S0, K, T0, sig)
    c1 = bs_call(S1, K, T0 - 1 / 12, sig)
    return c1 / c0 - 1


# --- 1. the video's portfolio, approximated ---
a, b = month_bounds(2026, 5)
T0 = (pd.Timestamp("2027-01-15", tz=None) - a.tz_localize(None) if a.tzinfo else pd.Timestamp("2027-01-15") - a).days / 365
claude = {}
for t, K in [("NOK", 20.0), ("NOW", 120.0), ("HIMS", None), ("NBIS", None)]:
    S0, S1, s = px.at[a, t], px.at[b, t], vol.at[a, t]
    K = K or S0 * 1.30
    claude[t] = {"type": "LEAP", "strike": round(K, 2), "S0": S0, "S1": S1, "vol": round(float(s), 2),
                 "return": float(leap_return(S0, S1, K, T0, s))}
for t in ["OSCR", "MP"]:
    claude[t] = {"type": "shares", "S0": px.at[a, t], "S1": px.at[b, t], "return": float(px.at[b, t] / px.at[a, t] - 1)}
claude_port = float(np.mean([v["return"] for v in claude.values()]))
claude_leaps_only = float(np.mean([v["return"] for v in claude.values() if v["type"] == "LEAP"]))
print(f"May 2026 window {a.date()} -> {b.date()}, LEAP time to expiry {T0:.2f} y")
for t, v in claude.items():
    print(f"  {t:5s} {v['type']:6s} {v['S0']:8.2f} -> {v['S1']:8.2f}  return {v['return']*100:+7.1f}%")
print(f"  equal-weight estimate: {claude_port*100:+.0f}%  (LEAPs only: {claude_leaps_only*100:+.0f}%)  | video claims +155%")


# --- 2. random baseline ---
def simulate(year, month, n=10000, T=0.71, otm=1.30):
    a, b = month_bounds(year, month)
    elig = [t for t in members if pd.notna(px.at[a, t]) and pd.notna(px.at[b, t]) and px.at[a, t] >= 5
            and pd.notna(hi63.at[a, t]) and px.at[a, t] <= 0.8 * hi63.at[a, t] and pd.notna(vol.at[a, t])]
    if len(elig) < 12:
        return None
    S0 = px.loc[a, elig].values; S1 = px.loc[b, elig].values; sg = vol.loc[a, elig].values
    leap = leap_return(S0, S1, S0 * otm, T, sg)
    share = S1 / S0 - 1
    picks = np.array([rng.choice(len(elig), 6, replace=False) for _ in range(n)])
    port = (leap[picks[:, :4]].sum(1) + share[picks[:, 4:]].sum(1)) / 6
    return {"eligible": len(elig), "median": float(np.median(port)), "p90": float(np.percentile(port, 90)),
            "p10": float(np.percentile(port, 10)), "share155": float((port >= 1.55).mean()),
            "shareLoss50": float((port <= -0.5).mean()), "mean": float(port.mean()), "_port": port}


may = simulate(2026, 5)
print(f"\nRandom 'sold-off' portfolios, May 2026 ({may['eligible']} eligible stocks): median {may['median']*100:+.0f}%, "
      f"top 10% {may['p90']*100:+.0f}%, bottom 10% {may['p10']*100:+.0f}%, >= +155%: {may['share155']*100:.1f}%")
claude_pct = float((may["_port"] < claude_port).mean())
print(f"  our estimate of the video's portfolio beats {claude_pct*100:.0f}% of random portfolios")

rows = []
for y in range(2016, 2027):
    for m in range(1, 13):
        if (y, m) > (2026, 10):
            break
        s = simulate(y, m, n=3000)
        if s:
            rows.append({"month": f"{y}-{m:02d}", **{k: v for k, v in s.items() if k != "_port"}})
allm = pd.DataFrame(rows)
print(f"\nAll months 2016-2026 ({len(allm)}): median of monthly medians {allm['median'].median()*100:+.0f}%")
print(f"  months where the MEDIAN random portfolio lost money: {(allm['median'] < 0).mean()*100:.0f}%")
print(f"  months where the median random portfolio lost >= 50%: {(allm['median'] <= -0.5).mean()*100:.0f}%")
print("  best months:", ", ".join(f"{r.month} {r['median']*100:+.0f}%" for _, r in allm.nlargest(5, "median").iterrows()))
print("  worst months:", ", ".join(f"{r.month} {r['median']*100:+.0f}%" for _, r in allm.nsmallest(5, "median").iterrows()))
print(f"  May 2026 rank among {len(allm)} months: {int((allm['median'] > may['median']).sum()) + 1}")
spy = px["SPY"]
out = {"claude": claude, "claudePortfolio": claude_port, "claudeLeapsOnly": claude_leaps_only,
       "may2026": {k: v for k, v in may.items() if k != "_port"}, "claudeBeatsRandomShare": claude_pct,
       "months": rows}
(HERE / "claude_results.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
