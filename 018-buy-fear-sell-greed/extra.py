"""One-point changes, one-day delay, dollar-a-day and mirror numbers used in the film."""
import json, io, contextlib
import numpy as np, pandas as pd
with contextlib.redirect_stdout(io.StringIO()):
    from check import run, x, O, F
print("one point either way:", {(a, b): round(run(a, b, O)[0] * 10000) for a in (24, 25, 26) for b in (74, 75, 76)})
lab = run(26, 75, O)[0] * 10000; print("gauge's own label (25 counts):", round(lab), "20/80", round(run(20, 80, O)[0] * 10000))
N = np.r_[O[1:], O[-1]]; L = run(25, 75, N)[2]; print("one day later:", [round(L[i + 1][3] / L[i][3] - 1, 3) for i in range(1, len(L) - 1, 2)], round(run(25, 75, N)[0] * 10000))
P = O[-1]; m = F < 25; m[-1] = False; print("fear", round((P / O[m]).mean(), 2), "every", round((P / O).mean(), 2), "greed", round((P / O[F > 75]).mean(), 2))
q = pd.Series(O).pct_change(30); k = q.notna().values; print("down before fear", round((q[k & (F < 25)] < 0).mean() * 100, 1), "up before greed", round((q[k & (F > 75)] > 0).mean() * 100, 1))
r = pd.Series(O).shift(-30) / O - 1; y = x.index.year; b = np.isin(y, (2020, 2021)); print("after greed, 2020-21", round(r[b & (F > 75)].median() * 100, 1), "any", round(r[b].median() * 100, 1), "| outside", round(r[~b & (F > 75)].median() * 100, 1), "any", round(r[~b].median() * 100, 1))
