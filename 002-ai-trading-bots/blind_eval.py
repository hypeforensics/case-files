"""Scores the blind Claude picks against 10,000 random portfolios from the SAME candidate list, each month.
Answer key is kept outside the project while agents run; pass its folder as argv[1]."""
import json, math, sys
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).parent
KEY = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "blind_key"
R = 0.04; T = 0.71; OTM = 1.30
rng = np.random.default_rng(11)
px = pd.read_pickle(HERE / "data" / "stocks_close.pkl")
vol = (np.log(px).diff().rolling(60).std() * math.sqrt(252))


def ncdf(x):
    return 0.5 * (1 + np.vectorize(math.erf)(np.asarray(x) / math.sqrt(2)))


def bs(S, K, T, s):
    d1 = (np.log(S / K) + (R + s * s / 2) * T) / (s * np.sqrt(T)); d2 = d1 - s * np.sqrt(T)
    return S * ncdf(d1) - K * np.exp(-R * T) * ncdf(d2)


rows = []
for af in sorted((HERE / "blind_answers").glob("*.json")):
    ans = json.loads(af.read_text(encoding="utf-8"))
    key = json.loads((KEY / f"{ans['packet']}.json").read_text(encoding="utf-8"))
    ym = key["month"]; prev = pd.Timestamp(key["prev"])
    m = px.loc[ym]; end = m.index[-1]
    tick = list(key["map"].values()); ids = list(key["map"].keys())
    S0 = px.loc[prev, tick].values.astype(float); S1 = px.loc[end, tick].values.astype(float)
    sg = np.clip(vol.loc[prev, tick].values.astype(float), 0.2, None)
    ok = np.isfinite(S0) & np.isfinite(S1) & np.isfinite(sg)
    leap = np.where(ok, bs(S1, S0 * OTM, T - 1 / 12, sg) / bs(S0, S0 * OTM, T, sg) - 1, np.nan)
    share = np.where(ok, S1 / S0 - 1, np.nan)
    pos = {k: i for i, k in enumerate(ids)}
    li = [pos[x] for x in ans["leaps"] if x in pos]; si = [pos[x] for x in ans["shares"] if x in pos]
    claude = float(np.nansum(leap[li]) + np.nansum(share[si])) / 6
    good = np.where(ok)[0]
    picks = np.array([rng.choice(good, 6, replace=False) for _ in range(10000)])
    rand = (np.nansum(leap[picks[:, :4]], 1) + np.nansum(share[picks[:, 4:]], 1)) / 6
    pct = float((rand < claude).mean())
    rows.append({"packet": ans["packet"], "month": ym, "kind": "live" if ans["packet"].startswith("live") else "anon",
                 "claude": claude, "randomMedian": float(np.median(rand)), "percentile": pct,
                 "picks": [key["map"][x] for x in ans["leaps"] + ans["shares"] if x in key["map"]]})
df = pd.DataFrame(rows).sort_values("month")
pd.set_option("display.width", 200)
print(df[["packet", "month", "claude", "randomMedian", "percentile"]].to_string(index=False, float_format=lambda x: f"{x:+.3f}"))
for kind in ("live", "anon", None):
    d = df if kind is None else df[df.kind == kind]
    if len(d) == 0:
        continue
    beat = (d.percentile > 0.5).mean()
    print(f"\n{kind or 'ALL'}: months={len(d)} | Claude beat the random median in {int((d.percentile > 0.5).sum())}/{len(d)} months ({beat*100:.0f}%) "
          f"| avg percentile {d.percentile.mean()*100:.0f} | avg month Claude {d.claude.mean()*100:+.1f}% vs random median {d.randomMedian.mean()*100:+.1f}% "
          f"| Claude worst {d.claude.min()*100:+.0f}% best {d.claude.max()*100:+.0f}%")
# binomial check: chance of beating the median this often by luck
from math import comb
n = len(df); k = int((df.percentile > 0.5).sum())
p = sum(comb(n, i) for i in range(k, n + 1)) / 2 ** n
print(f"\nprobability of beating the median in >= {k}/{n} months by pure chance: {p*100:.1f}%")
(HERE / "blind_results.json").write_text(df.to_json(orient="records", indent=1), encoding="utf-8")
