"""Close to open (night) against open to close (day). Dividends belong to the night: they go ex at the open."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
D = Path(__file__).parent / "data"
def load(s):
    x = pd.read_csv(D / f"{s}.csv", index_col=0, parse_dates=True); tot = x.adj.pct_change(); day = x.close / x.open - 1; night = (1 + tot) / (1 + day) - 1
    return pd.DataFrame(dict(tot=tot, day=day, night=night, same=(x.open - x.close.shift(1)).abs() < 1e-9)).dropna()
g = lambda r: 10000 * float((1 + r).prod())
if __name__ == "__main__":
    for s in ("SPY", "QQQ", "IWM", "DIA", "EFA", "GLD", "TLT", "AAPL", "MSFT", "NVDA", "TSLA", "GME"):
        if not (D / f"{s}.csv").exists(): continue
        x = load(s); print(s, x.index[0].date(), "hold", round(g(x.tot)), "night", round(g(x.night)), "day", round(g(x.day)), "| night after 1bp/side", round(g(x.night - 0.0002)), "2bp/side", round(g(x.night - 0.0004)), "| vol", round(x.night.std() * 100, 2), round(x.day.std() * 100, 2), "open==prev close", round(x.same.mean(), 3))
    x = load("SPY"); y = x.index.year
    print({a: (round(g(x.night[a:b])), round(g(x.day[a:b]))) for a, b in (("1993", "1999"), ("2000", "2009"), ("2010", "2019"), ("2020", "2026"))})
    print("years night beat day", int(sum(g(x.night[y == k]) > g(x.day[y == k]) for k in set(y))), "of", len(set(y))); be = (g(x.night) / g(x.tot)) ** (1 / len(x)) - 1; print("night/hold per day bp", round(be * 1e4, 2), "breakeven to zero per round trip bp", round(((g(x.night) / 1e4) ** (1 / len(x)) - 1) * 1e4, 2))
