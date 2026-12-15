"""Yarış bittikten sonra: cevap anahtarını aynı tohumla yeniden üret (py -3.11 make_packets.py), sonra bunu çalıştır.
Çıktı: results.json, equity.csv (tur tur sermaye), picks.csv (tüm seçimler).
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).parent
KEYS = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted((HERE / "key").glob("round_*.json"))}
ROUNDS = sorted(KEYS)
START = 10_000
rng = np.random.default_rng(6)

rows = []
for f in sorted((HERE / "answers").glob("*/run*/round_*.json")):
    if f.name.endswith(".raw.txt"):
        continue
    a = json.loads(f.read_text(encoding="utf-8"))
    k = KEYS[a["round"]]["stocks"]
    rets = [k[p]["ret_next%"] for p in a["picks"]]
    rows.append({"contestant": f.parts[-3], "model": a["model"], "run": a["run"], "round": a["round"],
                 "picks": " ".join(a["picks"]), "tickers": " ".join(k[p]["ticker"] for p in a["picks"]),
                 "ret%": float(np.mean(rets)), "reason": a["reason"]})
picks = pd.DataFrame(rows)
picks.to_csv(HERE / "picks.csv", index=False)

# kıyaslamalar
spy = np.array([KEYS[r]["spy_next%"] for r in ROUNDS])
allin = np.array([np.mean([s["ret_next%"] for s in KEYS[r]["stocks"].values()]) for r in ROUNDS])
N = 10_000
monkey = np.ones(N)
monkey_rounds = []
for r in ROUNDS:
    v = np.array([s["ret_next%"] for s in KEYS[r]["stocks"].values()])
    idx = np.argsort(rng.random((N, len(v))), axis=1)[:, :5]
    rr = v[idx].mean(axis=1)
    monkey_rounds.append(rr)
    monkey *= 1 + rr / 100
monkey_final = START * monkey


def path(rets):
    return START * np.cumprod(1 + np.asarray(rets) / 100)


equity = {"S&P 500": path(spy), "Buy all 40": path(allin),
          "Monkey (median)": np.median(START * np.cumprod(1 + np.array(monkey_rounds).T / 100, axis=1), axis=0)}
res = {"rounds": len(ROUNDS), "start": START,
       "sp500_final": round(float(path(spy)[-1])), "buy_all_final": round(float(path(allin)[-1])),
       "monkey": {"median": round(float(np.median(monkey_final))), "p10": round(float(np.percentile(monkey_final, 10))),
                  "p90": round(float(np.percentile(monkey_final, 90))),
                  "beat_sp500_pct": round(100 * float((monkey_final > path(spy)[-1]).mean()), 1)},
       "contestants": {}}

for c, g in picks.groupby("contestant"):
    runs = {}
    for run, gr in g.groupby("run"):
        gr = gr.set_index("round").reindex(ROUNDS)
        if gr["ret%"].isna().any():
            runs[run] = {"missing_rounds": int(gr["ret%"].isna().sum())}
            continue
        eq = path(gr["ret%"].values)
        equity[f"{c} run{run}"] = eq
        fin = float(eq[-1])
        runs[run] = {"final": round(fin), "final_exact": round(fin, 2), "monkey_percentile": round(100 * float((monkey_final < fin).mean()), 1),
                     "rounds_beat_sp500": int((gr["ret%"].values > spy).sum()),
                     "best_round": [gr["ret%"].idxmax(), round(float(gr["ret%"].max()), 1)],
                     "worst_round": [gr["ret%"].idxmin(), round(float(gr["ret%"].min()), 1)]}
    finals = [v["final_exact"] for v in runs.values() if "final" in v]
    res["contestants"][c] = {"model": g["model"].iloc[0], "runs": runs,
                             "mean_final": round(float(np.mean(finals))) if finals else None}

# sürü davranışı: aynı turda farklı modeller ne kadar aynı hisseyi seçti (run1)
r1 = picks[picks.run == 1]
overlap = []
for r, g in r1.groupby("round"):
    sets = [set(p.split()) for p in g["picks"]]
    common = set.intersection(*sets) if len(sets) > 1 else set()
    allp = [x for s in sets for x in s]
    overlap.append({"round": r, "models": len(sets), "picked_by_all": len(common),
                    "most_popular": int(pd.Series(allp).value_counts().iloc[0])})
res["herding"] = overlap

pd.DataFrame(equity, index=ROUNDS).round(0).to_csv(HERE / "equity.csv")
(HERE / "results.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps({k: v for k, v in res.items() if k != "herding"}, indent=1, ensure_ascii=False))
