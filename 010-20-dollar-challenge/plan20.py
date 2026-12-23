"""The "$20 to $52,400" plan: 30 levels, win = +30% of the account, loss = -23% (20 pips target, 15 pips stop).
1) Real EUR/USD 1-minute candles 2016-2025, coin-flip direction, 1 pip spread, random start minute, one million people.
2) The same plan with a fixed win rate, to see how good you have to be.
Bust = below $1. Ideal for the plan: no minimum lot size, no swaps, no slippage beyond gaps.
"""
import json, sys
from pathlib import Path
import numba as nb
import numpy as np
sys.path.insert(0, str(Path(__file__).parent.parent / "009-coin-flip-90"))
from coin_flip import load, PIP

START, GOAL, BUST, W, L = 20.0, 20 * 1.3 ** 30, 1.0, 1.30, 0.77


@nb.njit(cache=True)
def person(o, h, l, seed, tp, sl, sp):
    np.random.seed(seed); n = len(o)
    i = np.random.randint(0, n - 1); a = START; pk = a; tr = 0; wins = 0
    while a >= BUST and a < GOAL * 0.9999:
        up = np.random.random() < 0.5; e = o[i] + sp if up else o[i]; j = i; r = 0
        while r == 0:
            if up:
                if l[j] <= e - sl: r = -1
                elif h[j] >= e + tp: r = 1
            else:
                if h[j] + sp >= e + sl: r = -1
                elif l[j] + sp <= e - tp: r = 1
            j += 1
            if j >= n and r == 0: r = 9        # end of data: this trade is dropped, continue from the first candle
        i = j if j < n else 0
        if r == 9: continue
        tr += 1; wins += 1 if r == 1 else 0; a *= W if r == 1 else L; pk = max(pk, a)
    return a >= GOAL * 0.9999, tr, wins, pk


@nb.njit(cache=True)
def person_fixed(p, seed):
    np.random.seed(seed); a = START; pk = a; tr = 0
    while a >= BUST and a < GOAL * 0.9999:
        a *= W if np.random.random() < p else L; tr += 1; pk = max(pk, a)
    return a >= GOAL * 0.9999, tr, pk


@nb.njit(parallel=True, cache=True)
def real(o, h, l, people, seed, tp, sl, sp):
    res = np.zeros(people, np.int8); tr = np.zeros(people, np.int32); wins = np.zeros(people, np.int32); peak = np.zeros(people)
    for q in nb.prange(people):
        x = person(o, h, l, seed + q, tp, sl, sp); res[q] = x[0]; tr[q] = x[1]; wins[q] = x[2]; peak[q] = x[3]
    return res, tr, wins, peak


@nb.njit(parallel=True, cache=True)
def fixed(p, people, seed):
    res = np.zeros(people, np.int8); tr = np.zeros(people, np.int32); peak = np.zeros(people)
    for q in nb.prange(people):
        x = person_fixed(p, seed + q); res[q] = x[0]; tr[q] = x[1]; peak[q] = x[2]
    return res, tr, peak


def row(res, tr, peak):
    n = len(res); return {"people": n, "reached_goal": int(res.sum()), "one_in": round(n / res.sum(), 1) if res.sum() else None, "median_trades": int(np.median(tr)), "never_above_100": int((peak < 100).sum()), "above_1000": int((peak >= 1000).sum()), "median_peak": round(float(np.median(peak)), 2)}


if __name__ == "__main__":
    nb.set_num_threads(12)
    d = load(); a = [d[x].values for x in "ohl"]; N = 1_000_000
    out = {"goal": round(GOAL, 2), "plan_levels": [round(20 * 1.3 ** k, 2) for k in range(31)], "break_even_win_rate_pct": round(23 / 53 * 100, 2), "win_rate_for_median_growth_pct": round(float(-np.log(L) / (np.log(W) - np.log(L)) * 100), 2)}
    for k, sp in [("real_spread1", 1), ("real_spread0", 0)]:
        res, tr, w, pk = real(*a, N, 1, 20 * PIP, 15 * PIP, sp * PIP)
        out[k] = {**row(res, tr, pk), "win_rate_pct": round(w.sum() / tr.sum() * 100, 2)}
        ok = np.flatnonzero(res)
        if len(ok): out[k].update(winners_median_trades=int(np.median(tr[ok])), winners_win_rate_pct=round(w[ok].sum() / tr[ok].sum() * 100, 1))
    out["fixed"] = {}
    for p in (0.40, 0.43, 0.45, 0.50, 0.55, 0.60):
        out["fixed"][f"{p:.2f}"] = row(*fixed(p, N, 5))
    out["thirty_wins_in_a_row_one_in"] = {"coin_real": round((out["real_spread1"]["win_rate_pct"] / 100) ** -30), "60pct": round(0.6 ** -30)}
    # Roulette, single zero: $20 on one number twice (35:1), then even money (1:1)
    x1, x2 = 20 * 36, 20 * 36 * 36
    out["roulette"] = {"after_two_numbers": x2, "after_even_money": x2 * 2, "european_one_in": round(37 * 37 * 37 / 18, 1), "american_one_in": round(38 * 38 * 38 / 18, 1)}
    (Path(__file__).parent / "results.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
