"""Fear & Greed Index from alternative.me's public API, Bitcoin's daily prices from Yahoo Finance."""
import urllib.request
from pathlib import Path
import yfinance as yf
D = Path(__file__).parent / "data"; D.mkdir(exist_ok=True)
(D / "fng.json").write_bytes(urllib.request.urlopen(urllib.request.Request("https://api.alternative.me/fng/?limit=0&format=json", headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read())
b = yf.download("BTC-USD", start="2017-01-01", end="2026-12-23", auto_adjust=False, progress=False); b.columns = b.columns.get_level_values(0); b[["Open", "Close"]].to_csv(D / "btc_d.csv")
