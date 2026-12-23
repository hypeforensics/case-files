/* Trading rules for the Time Machine. No DOM, so the same file runs in the browser and in Node tests.
   - Orders fill at the close of the last finished candle.
   - If one candle touches both the stop and the target, the stop counts. If price opens beyond the stop, you get the open.
   - Fees are charged on the way in and on the way out.
   - R = result divided by the amount risked at entry. */
(function (root, make) { if (typeof module === "object" && module.exports) module.exports = make(); else root.Engine = make(); })(typeof self !== "undefined" ? self : this, function () {
  "use strict";
  // Checks one candle. Returns null, or { px, why }.
  function hit(side, sl, tp, b) {
    if (side > 0 ? b.l <= sl : b.h >= sl) return { px: side > 0 ? Math.min(sl, b.o) : Math.max(sl, b.o), why: "Stop" };
    if (side > 0 ? b.h >= tp : b.l <= tp) return { px: tp, why: "Target" };
    return null;
  }
  const netR = (side, entry, exit, dist, fee) => (side * (exit - entry) - fee * (entry + exit)) / dist;
  // What a trade opened at candle `i` would have made, held no later than candle `last`.
  // `fill` is set for limit and stop orders: they fill inside candle i, so that candle can already hit the stop (never the target).
  function outcome(bars, i, side, dist, rr, last, fee, fill) {
    const e = fill == null ? bars[i].c : fill, sl = e - side * dist, tp = e + side * dist * rr;
    if (fill != null && (side > 0 ? bars[i].l <= sl : bars[i].h >= sl)) return netR(side, e, sl, dist, fee);
    for (let j = i + 1; j <= last; j++) { const x = hit(side, sl, tp, bars[j]); if (x) return netR(side, e, x.px, dist, fee); }
    return netR(side, e, bars[last].c, dist, fee);
  }
  function create(opt) { const o = Object.assign({ balance: 10000, risk: 0.01, fee: 0.0005 }, opt); return { start: o.balance, balance: o.balance, risk: o.risk, fee: o.fee, pos: null, order: null, trades: [], n: 0 }; }
  function enter(s, i, side, dist, rr, entry, fill) {
    const usd = s.balance * s.risk;
    return (s.pos = { id: ++s.n, side, i, entry, dist, rr, sl: entry - side * dist, tp: entry + side * dist * rr, usd, qty: usd / dist, left: 1, fill });
  }
  const open = (s, bars, i, side, dist, rr) => (s.pos || !(dist > 0) ? null : enter(s, i, side, dist, rr, bars[i].c, null));
  // type "limit": buy lower or sell higher than now. type "stop": buy higher or sell lower than now. Returns an error text, or null.
  function place(s, type, side, price, dist, rr, now) {
    if (s.pos || !(dist > 0) || !(price > 0)) return "Set a price first.";
    if (type === "limit" && (side > 0 ? price >= now : price <= now)) return side > 0 ? "A buy limit goes below the price." : "A sell limit goes above the price.";
    if (type === "stop" && (side > 0 ? price <= now : price >= now)) return side > 0 ? "A buy stop goes above the price." : "A sell stop goes below the price.";
    s.order = { type, side, price, dist, rr }; return null;
  }
  // Closes `part` of the original trade (default: all that is left).
  function finish(s, px, j, why, part) {
    const p = s.pos, w = Math.min(part || p.left, p.left), r = netR(p.side, p.entry, px, p.dist, s.fee), usd = r * p.usd * w; s.balance += usd; p.left -= w;
    const t = { id: p.id, side: p.side, i: p.i, j, entry: p.entry, exit: px, dist: p.dist, rr: p.rr, r, w, usd, why, fill: p.fill, fee: (p.usd * w / p.dist) * s.fee * (p.entry + px) }; s.trades.push(t); if (p.left < 1e-9) s.pos = null; return t;
  }
  function step(s, bars, j) {
    const b = bars[j], o = s.order;
    if (o && !s.pos) {
      const up = o.type === "limit" ? o.side < 0 : o.side > 0; // does price have to rise to reach the order?
      if (up ? b.h >= o.price : b.l <= o.price) {
        const px = o.type === "limit" ? o.price : up ? Math.max(o.price, b.o) : Math.min(o.price, b.o); s.order = null; const p = enter(s, j, o.side, o.dist, o.rr, px, px);
        return (p.side > 0 ? b.l <= p.sl : b.h >= p.sl) ? finish(s, p.sl, j, "Stop") : null;
      }
      return null;
    }
    if (!s.pos || j <= s.pos.i) return null; const x = hit(s.pos.side, s.pos.sl, s.pos.tp, b); return x ? finish(s, x.px, j, x.why) : null;
  }
  const close = (s, bars, j, why, part) => (s.pos ? finish(s, bars[j].c, j, why || "Closed", part) : null);
  const openR = (s, px) => (s.pos ? netR(s.pos.side, s.pos.entry, px, s.pos.dist, s.fee) : 0); // for the part still open, multiply by pos.left
  // One row per entry, with its partial closes added up.
  function entries(s) { const m = new Map(); for (const t of s.trades) { const q = m.get(t.id) || { id: t.id, side: t.side, i: t.i, r: 0, usd: 0, parts: [] }; q.r += t.r * t.w; q.usd += t.usd; q.parts.push(t); m.set(t.id, q); } return [...m.values()]; }
  function rng(seed) { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  // Both sides of every entry you made: same moment, same price, same stop distance, same target.
  // Whatever you closed by hand, the coin flipper has closed by that candle too.
  const pairs = (list, bars, end, fee) => list.map((q) => [1, -1].map((side) => q.parts.reduce((a, t) => a + t.w * outcome(bars, t.i, side, t.dist, t.rr, t.why === "Stop" || t.why === "Target" ? end : t.j, fee, t.fill), 0)));
  function coinflip(pr, n, seed) { const f = rng(seed || 7), out = []; for (let k = 0; k < n; k++) { let r = 0; for (const p of pr) r += f() < 0.5 ? p[0] : p[1]; out.push(r); } return out; }
  function atr(bars, i, n) { let s = 0, k = 0; for (let j = Math.max(1, i - n + 1); j <= i; j++, k++) s += Math.max(bars[j].h - bars[j].l, Math.abs(bars[j].h - bars[j - 1].c), Math.abs(bars[j].l - bars[j - 1].c)); return s / Math.max(1, k); }
  return { create, open, place, entries, step, close, openR, outcome, pairs, coinflip, atr, rng, hit };
});
