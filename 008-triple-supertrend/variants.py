"""Other readings of the same rules on EUR/USD. Source of triple.py is patched in memory."""
import re, sys, json
from pathlib import Path
src = Path("triple.py").read_text(encoding="utf-8")
V = {"base": [], "K crosses the 20/80 line itself": [("up = kp <= dp and k[i] > dd[i] and min(kp, k[i]) < 20; dn = kp >= dp and k[i] < dd[i] and max(kp, k[i]) > 80", "up = kp < 20 and k[i] >= 20; dn = kp > 80 and k[i] <= 80")],
     "no delayed entry": [("if len(ok) < 2: continue\n", "if len(ok) < 2:\n            wait = 0; continue\n")],
     "signals during an open trade may enter later": [("        wait = 0\n        if first[i + 1] <= busy: continue\n", "        if first[i + 1] <= busy: continue\n        wait = 0\n")],
     "both K values below 20": [("min(kp, k[i]) < 20", "max(kp, k[i]) < 20"), ("max(kp, k[i]) > 80", "min(kp, k[i]) > 80")]}
name = list(V)[int(sys.argv[1])]; s = src
for a, b in V[name]:
    assert s.count(a) == 1, a; s = s.replace(a, b)
ns = {"__name__": "v", "__file__": str(Path("triple.py").resolve())}; exec(compile(s, "v", "exec"), ns)
f, _ = ns["run"]("EURUSD"); w = lambda a, b: ns["stat"](f[(f.t_in >= a) & (f.t_in < b)])
r = __import__("pandas").Series(f.r.values).rolling(100).sum()
print(json.dumps({name: {"all": w("2010", "2027"), "video_window": w("2020-07-17", "2021-04-17"), "after": w("2021-04-17", "2027"), "best100_r": round(r.max(), 1)}}, default=float))
