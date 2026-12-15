"""#006 kör paketleri: 24 tur. Her turda S&P 500'den rastgele 40 hisse, isimler gizli, tarih yok.

AI'ın görevi: 10.000 $ ile tam 5 hisse seç, eşit ağırlıkla bir ay tut.
Paket = karar günü itibarıyla bilinen bilgiler (geçmiş getiriler, volatilite, 200 günlük ortalamaya uzaklık, sektör)
+ piyasa özeti. Kimlikler her turda yeniden karıştırılır (turlar arası takip yok).
Cevap anahtarı (gerçek hisse, tarih, sonraki ay getirisi) ayrı klasörde: key/.
Veri: 002-ai-bots/data/stocks_close.pkl (bugünkü endeks üyeleri; hayatta kalma yanlılığı tüm yarışmacılar için aynı).
"""
import json, math, random
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).parent
SRC = HERE.parent / "002-ai-trading-bots"  # run download_data.py there first
OUT, KEY = HERE / "packets", HERE / "key"
OUT.mkdir(exist_ok=True); KEY.mkdir(exist_ok=True)  # key/ yarış sırasında silinir, değerlendirmede aynı tohumla yeniden üretilir

px = pd.read_pickle(SRC / "data" / "stocks_close.pkl")
uni = json.load(open(SRC / "universe.json"))
sector = {x["t"]: x["s"] for x in uni["sp500"]}
spy = px["SPY"]
rnd = random.Random(6006)

# karar günleri: her ayın son işlem günü; tur = 2016-01 .. 2025-11 arasından 24 rastgele ay (kronolojik sıralı)
month_ends = px.index.to_series().groupby(px.index.to_period("M")).max()
months = [m for m in month_ends.index if pd.Period("2016-01", "M") <= m <= pd.Period("2025-11", "M")]
rounds = sorted(rnd.sample(months, 24))


def pct(a, b):
    return round(100 * (a / b - 1), 1)


for r, m in enumerate(rounds, 1):
    d = month_ends[m]
    nxt = month_ends[m + 1]
    i = px.index.get_loc(d)
    hist = px.iloc[: i + 1]
    ok = [t for t in sector if t in px and hist[t].iloc[-260:].notna().all() and pd.notna(px.at[nxt, t])
          and hist[t].iloc[-1] >= 5]
    pick = rnd.sample(ok, 40)
    ids = [f"S{n:02d}" for n in rnd.sample(range(1, 100), 40)]
    rows, key = [], {}
    for sid, t in sorted(zip(ids, pick)):
        s = hist[t]
        c = s.iloc[-1]
        lr = np.log(s.iloc[-61:]).diff().dropna()
        rows.append({
            "id": sid, "sector": sector[t],
            "ret1m%": pct(c, s.iloc[-22]), "ret3m%": pct(c, s.iloc[-64]),
            "ret6m%": pct(c, s.iloc[-127]), "ret12m%": pct(c, s.iloc[-253]),
            "offHigh12m%": pct(c, s.iloc[-253:].max()),
            "vol60d%": round(float(lr.std() * math.sqrt(252) * 100)),
            "vs200dma%": pct(c, s.iloc[-200:].mean()),
        })
        key[sid] = {"ticker": t, "ret_next%": round(100 * (px.at[nxt, t] / c - 1), 3)}
    mkt = {"index_ret1m%": pct(spy.iloc[i], spy.iloc[i - 21]), "index_ret3m%": pct(spy.iloc[i], spy.iloc[i - 63]),
           "index_ret12m%": pct(spy.iloc[i], spy.iloc[i - 252]),
           "index_vs200dma%": pct(spy.iloc[i], spy.iloc[i - 199: i + 1].mean()),
           "index_vol60d%": round(float(np.log(spy.iloc[i - 60: i + 1]).diff().std() * math.sqrt(252) * 100))}
    name = f"round_{r:02d}"
    df = pd.DataFrame(rows)
    text = (f"ROUND {r} of 24. Date hidden. Stock names hidden (IDs are random and change every round).\n"
            f"Market index: {json.dumps(mkt)}\n\n" + df.to_csv(index=False))
    (OUT / f"{name}.txt").write_text(text, encoding="utf-8")
    (KEY / f"{name}.json").write_text(json.dumps({
        "round": r, "decision_date": str(d.date()), "exit_date": str(nxt.date()),
        "spy_next%": round(100 * (spy.at[nxt] / spy.iloc[i] - 1), 3), "stocks": key}, indent=1), encoding="utf-8")
    print(name, d.date(), "->", nxt.date())
