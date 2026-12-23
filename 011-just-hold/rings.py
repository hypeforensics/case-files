"""How long would you have been underwater? Every month is a ring; a ring is dark if that month's last close is below what you paid.
Purchases: the exact daily top before each big crash, and every single month-end (so the tops are not cherry-picked)."""
import json
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).parent; D = H / "data"
S = {k: pd.read_csv(D / f"{k}.csv", index_col=0, parse_dates=True)["close"] for k in ["sp500", "sp500_tr", "nasdaq", "nikkei", "btc"]}
def one(x, day):
    p = x.loc[day]; a = x.loc[day:].iloc[1:]; m = a.resample("ME").last().dropna(); below = a[a < p]; up = a[a >= p]
    return {"buy": str(day)[:10], "price": round(float(p), 2), "worst": round(float(a.min() / p - 1) * 100, 1), "first_back": str(up.index[0])[:10] if len(up) else None, "years_to_first_back": round((up.index[0] - pd.Timestamp(day)).days / 365.25, 1) if len(up) else None, "last_close_below": str(below.index[-1])[:10] if len(below) else None, "years_to_last_below": round((below.index[-1] - pd.Timestamp(day)).days / 365.25, 1) if len(below) else 0, "months": len(m), "dark_months": int((m < p).sum()), "now_x": round(float(x.iloc[-1] / p), 2)}
out = {"tops": {}, "all_months": {}}
for name, k, a, b in [("S&P 1929", "sp500", "1929-01", "1929-12"), ("S&P 2000", "sp500", "2000-01", "2000-12"), ("S&P 2000 with dividends", "sp500_tr", "2000-01", "2000-12"), ("S&P 2007", "sp500", "2007-01", "2007-12"), ("S&P 2007 with dividends", "sp500_tr", "2007-01", "2007-12"), ("S&P 2020", "sp500", "2020-01", "2020-02"), ("S&P 2022", "sp500", "2021-12", "2022-01"), ("Nasdaq 2000", "nasdaq", "2000-01", "2000-12"), ("Nikkei 1989", "nikkei", "1989-01", "1989-12"), ("Bitcoin 2017", "btc", "2017-01", "2017-12"), ("Bitcoin 2021", "btc", "2021-01", "2021-12"), ("Bitcoin 2025", "btc", "2025-01", "2025-12")]:
    out["tops"][name] = one(S[k], S[k].loc[a:b].idxmax()); print(name, out["tops"][name])
for k in S:
    x = S[k]; m = x.resample("ME").last().dropna(); m = m.iloc[:-1] if m.index[-1] > x.index[-1] else m; v = m.values; n = len(v); r = []
    for i in range(n - 1):
        f = v[i + 1:]; dn = np.flatnonzero(f < v[i]); up = np.flatnonzero(f >= v[i]); r.append((m.index[i], len(f), len(dn), (dn[-1] + 1) if len(dn) else 0, up[0] + 1 if len(up) else -1))
    q = pd.DataFrame(r, columns=["buy", "months", "dark", "last_dark", "first_back"]); o = q[q.months >= 120]
    ath = [i for i in range(n - 1) if v[i] >= v[: i + 1].max()]; z = q.iloc[ath]; z = z[z.months >= 120]
    d = lambda s: {"n": len(s), "never_dark_again_after_1m": round(float((s.last_dark == 0).mean() * 100), 1), "median_last_dark_months": float(s.last_dark.median()), "last_dark_over_1y": round(float((s.last_dark > 12).mean() * 100), 1), "over_5y": round(float((s.last_dark > 60).mean() * 100), 1), "over_10y": round(float((s.last_dark > 120).mean() * 100), 1), "max_last_dark_years": round(s.last_dark.max() / 12, 1), "max_buy": str(s.buy[s.last_dark.idxmax()])[:7], "median_dark_months": float(s.dark.median()), "share_dark_months": round(float((s.dark / s.months).mean() * 100), 1)}
    out["all_months"][k] = {"every_month": d(o), "record_high_months": d(z)}; print(k, json.dumps(out["all_months"][k]))
s = pd.read_csv(D / "shiller.csv", parse_dates=["Date"]); s["Dividend"] = s.Dividend.replace(0, np.nan).ffill(); print("temettu son", pd.read_csv(D / "shiller.csv").dropna(subset=["Dividend"]).Date.iloc[-1])
tr = np.r_[1, np.cumprod((s.SP500.values[1:] + s.Dividend.values[1:] / 12) / s.SP500.values[:-1])]; cpi = s["Consumer Price Index"].values
for nm, v in [("nominal_tr", tr), ("real_price", s.SP500.values / cpi), ("real_tr", tr / cpi)]:
    for y0, y1 in [("1929-01", "1929-12"), ("1968-01", "1973-12"), ("2000-01", "2000-12")]:
        w = s[(s.Date >= y0) & (s.Date <= y1 + "-31")].index; i = w[np.argmax(v[w])]; f = v[i + 1:]; dn = np.flatnonzero(f < v[i]); up = np.flatnonzero(f >= v[i]); out["tops"][f"{nm} {str(s.Date[i])[:7]}"] = {"last_below": str(s.Date[i + 1 + dn[-1]])[:7], "first_back": str(s.Date[i + 1 + up[0]])[:7], "worst": round((f.min() / v[i] - 1) * 100, 1)}; print(nm, str(s.Date[i])[:7], out["tops"][f"{nm} {str(s.Date[i])[:7]}"])
(H / "results.json").write_text(json.dumps(out, indent=1, default=str))
