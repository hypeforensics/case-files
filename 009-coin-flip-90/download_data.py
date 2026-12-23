"""1-minute FX candles from HistData.com (free, ASCII M1, EST without DST). python download_data.py PAIR FROM TO
Output: data/*.zip
"""
import re, sys, time, urllib.parse, urllib.request
from pathlib import Path

PAIR = sys.argv[1] if len(sys.argv) > 1 else "EURUSD"
OUT = Path(__file__).parent / "data"
OUT.mkdir(exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0"}
BASE = "https://www.histdata.com"


def get(year, month=None):
    name = f"{year}{month:02d}" if month else f"{year}"
    dst = OUT / f"{PAIR}_M1_{name}.zip"
    if dst.exists() and dst.stat().st_size > 10000:
        return
    page = f"{BASE}/download-free-forex-historical-data/?/ascii/1-minute-bar-quotes/{PAIR.lower()}/{year}" + (f"/{month}" if month else "")
    html = urllib.request.urlopen(urllib.request.Request(page, headers=UA), timeout=60).read().decode("utf-8", "ignore")
    tk = re.search(r'name="tk" id="tk" value="([0-9a-f]+)"', html).group(1)
    form = {"tk": tk, "date": str(year), "datemonth": name, "platform": "ASCII", "timeframe": "M1", "fxpair": PAIR}
    req = urllib.request.Request(f"{BASE}/get.php", data=urllib.parse.urlencode(form).encode(),
                                 headers={**UA, "Referer": page})
    data = urllib.request.urlopen(req, timeout=120).read()
    if data[:2] != b"PK":
        sys.exit(f"{name}: no zip received ({len(data)} bytes)")
    dst.write_bytes(data)
    print(name, len(data) // 1024, "KB", flush=True)
    time.sleep(2)


for y in range(int(sys.argv[2]), int(sys.argv[3]) + 1):
    get(y)
