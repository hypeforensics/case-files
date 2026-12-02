"""Case #002, test A: the "ChatGPT Trading Strategy 88% Win Rate" (Mean Reversion Channel, BTC 5-minute).

Rules (as built in the original video):
- Indicator: Mean Reversion Channel (fareid's MRI variant): SuperSmoother mean of hlc3 (length 200),
  bands = mean +/- pi * mult * SuperSmoother(true range). Inner mult 1.0, outer 2.415.
- Long:  close was below the inner lower band and crosses back above it. Exit when close crosses above the mean.
- Short: close was above the inner upper band and crosses back below it. Exit when close crosses below the mean.
- Optional MACD confluence (12/26/9): longs only when MACD > signal, shorts only when MACD < signal.
- No stop loss, no take profit (the video leaves them off).
- Execution: signal on a candle's close, fill at the NEXT candle's open (no look-ahead).
- Cost: 0.15% round trip (exchange taker fee ~0.055% per side + slippage) unless stated.

Data: Binance public archive, BTCUSDT spot 5-minute candles (data.binance.vision), downloaded by download_btc.py.
"""
import glob, io, json, math, zipfile
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).parent
PI = 3.1416  # the original script hard-codes this approximation


def load_btc5m():
    frames = []
    for f in sorted(glob.glob(str(HERE / "data" / "btc5m" / "BTCUSDT-5m-*.zip"))):
        with zipfile.ZipFile(f) as z:
            raw = z.read(z.namelist()[0])
        df = pd.read_csv(io.BytesIO(raw), header=None, usecols=[0, 1, 2, 3, 4])
        if not str(df.iloc[0, 0]).isdigit():  # some files have a header row
            df = df.iloc[1:].astype(float)
        frames.append(df)
    d = pd.concat(frames, ignore_index=True)
    d.columns = ["t", "o", "h", "l", "c"]
    t = d["t"].astype("int64")
    t = np.where(t > 10**14, t // 1000, t)  # Binance switched to microseconds in 2025
    d.index = pd.to_datetime(t, unit="ms", utc=True)
    d = d[~d.index.duplicated()].sort_index()
    return d[["o", "h", "l", "c"]].astype(float)


def supersmoother(x, length):
    a1 = math.exp(-math.sqrt(2) * PI / length)
    b1 = 2 * a1 * math.cos(math.sqrt(2) * math.pi / length)
    c3 = -a1 * a1
    c2 = b1
    c1 = 1 - c2 - c3
    y = np.empty_like(x)
    for i in range(len(x)):
        if i < 3:
            y[i] = c1 * x[i] + c2 * x[max(i - 1, 0)] + c3 * x[max(i - 2, 0)]
        else:
            y[i] = c1 * x[i] + c2 * y[i - 1] + c3 * y[i - 2]
    return y


def mrc(d, length=200, inner=1.0, outer=2.415):
    src = ((d["h"] + d["l"] + d["c"]) / 3).values
    prev_c = d["c"].shift(1).fillna(d["c"]).values
    tr = np.maximum(d["h"].values, prev_c) - np.minimum(d["l"].values, prev_c)
    mean = supersmoother(src, length)
    rng = supersmoother(tr, length)
    out = pd.DataFrame(index=d.index)
    out["mean"] = mean
    out["up1"] = mean + rng * PI * inner
    out["lo1"] = mean - rng * PI * inner
    out["up2"] = mean + rng * PI * outer
    out["lo2"] = mean - rng * PI * outer
    out.iloc[: length + 1] = np.nan  # bands start after `length` candles
    return out


def macd(c, fast=12, slow=26, sig=9):
    m = c.ewm(span=fast, adjust=False).mean() - c.ewm(span=slow, adjust=False).mean()
    return m, m.ewm(span=sig, adjust=False).mean()


def backtest(d, use_macd=False, cost=0.0015):
    ch = mrc(d)
    c = d["c"].values; o = d["o"].values
    lo1, up1, mean = ch["lo1"].values, ch["up1"].values, ch["mean"].values
    long_sig = (np.roll(c, 1) < np.roll(lo1, 1)) & (c > lo1)
    short_sig = (np.roll(c, 1) > np.roll(up1, 1)) & (c < up1)
    long_exit = (np.roll(c, 1) <= np.roll(mean, 1)) & (c > mean)
    short_exit = (np.roll(c, 1) >= np.roll(mean, 1)) & (c < mean)
    if use_macd:
        m, s = macd(d["c"])
        long_sig &= (m > s).values
        short_sig &= (m < s).values
    trades, pos, entry, et = [], 0, 0.0, None
    idx = d.index
    for i in range(201, len(c) - 1):
        if pos == 1 and long_exit[i]:
            trades.append((et, idx[i + 1], 1, entry, o[i + 1])); pos = 0
        elif pos == -1 and short_exit[i]:
            trades.append((et, idx[i + 1], -1, entry, o[i + 1])); pos = 0
        if pos == 0:
            if long_sig[i]:
                pos, entry, et = 1, o[i + 1], idx[i + 1]
            elif short_sig[i]:
                pos, entry, et = -1, o[i + 1], idx[i + 1]
    t = pd.DataFrame(trades, columns=["entry_time", "exit_time", "side", "entry", "exit"])
    t["gross"] = t["side"] * (t["exit"] / t["entry"] - 1)
    t["net"] = t["gross"] - cost
    t["win"] = t["net"] > 0
    return t


def stats(t, d=None):
    if len(t) == 0:
        return {"trades": 0}
    eq = (1 + t["net"]).cumprod()
    dd = (eq / eq.cummax() - 1).min()
    gw, gl = t.loc[t.net > 0, "net"].sum(), -t.loc[t.net <= 0, "net"].sum()
    s = {
        "trades": int(len(t)),
        "winRate": float(t["win"].mean()),
        "avgTrade": float(t["net"].mean()),
        "avgWin": float(t.loc[t.win, "net"].mean()) if t.win.any() else 0.0,
        "avgLoss": float(t.loc[~t.win, "net"].mean()) if (~t.win).any() else 0.0,
        "profitFactor": float(gw / gl) if gl > 0 else None,
        "totalReturn": float(eq.iloc[-1] - 1),
        "maxDrawdown": float(dd),
    }
    if d is not None:
        a, b = t["entry_time"].iloc[0], t["exit_time"].iloc[-1]
        s["buyHold"] = float(d["c"].loc[b] / d["c"].loc[a] - 1)
    return s


if __name__ == "__main__":
    d = load_btc5m()
    print("candles", len(d), d.index[0], "->", d.index[-1])
    res = {}
    for name, um in [("noMacd", False), ("withMacd", True)]:
        for cname, cost in [("cost0", 0.0), ("cost015", 0.0015)]:
            t = backtest(d, use_macd=um, cost=cost)
            st = stats(t, d)
            # yearly
            st["byYear"] = {str(y): stats(g) for y, g in t.groupby(t["entry_time"].dt.year)}
            # how often does a 25-trade streak look like 88%+?
            w = t["win"].astype(int).rolling(25).mean().dropna()
            st["windows25"] = {"count": int(len(w)), "max": float(w.max()), "share88": float((w >= 0.88).mean()),
                               "share70": float((w >= 0.70).mean())}
            res[f"{name}_{cname}"] = st
            print(f"{name:9s} {cname:8s} trades={st['trades']:5d} win={st['winRate']*100:5.1f}% avg={st['avgTrade']*100:+.3f}% "
                  f"PF={st['profitFactor'] and round(st['profitFactor'],2)} total={st['totalReturn']*100:+.0f}% maxDD={st['maxDrawdown']*100:.0f}% "
                  f"| 25-trade windows >=88%: {st['windows25']['share88']*100:.1f}% (max {st['windows25']['max']*100:.0f}%)")
            if name == "withMacd" and cname == "cost015":
                t.to_csv(HERE / "mrc_trades.csv", index=False)
    # the original video's period: TradingView free history around early January 2023
    for a, b in [("2022-12-01", "2023-01-09")]:
        dd_ = d.loc[a:b]
        for um in (False, True):
            st = stats(backtest(dd_, use_macd=um, cost=0.0))
            print(f"video period {a}..{b} macd={um}: trades={st['trades']} win={st.get('winRate',0)*100:.0f}% PF={st.get('profitFactor')}")
            res[f"videoPeriod_macd{um}"] = st
    (HERE / "mrc_results.json").write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
