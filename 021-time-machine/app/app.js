"use strict";
const $ = (id) => document.getElementById(id), Q = new URLSearchParams(location.search);
const API = "https://data-api.binance.vision/api/v3/klines", TF = 15, BEFORE = 960, SESSION = 480, TOTAL = 1800; // 15-minute candles, 5 days to trade
const COINS = { BTCUSDT: ["Bitcoin", "2017-09-01"], ETHUSDT: ["Ethereum", "2017-09-01"], BNBUSDT: ["BNB", "2018-01-01"], XRPUSDT: ["XRP", "2018-06-01"], ADAUSDT: ["Cardano", "2018-06-01"], DOGEUSDT: ["Dogecoin", "2019-08-01"], SOLUSDT: ["Solana", "2020-09-01"] };
const DAYS = [ // [market, day it happened, what it was]
  ["BTCUSDT", "2020-03-12", "The Covid crash"], ["BTCUSDT", "2020-12-16", "Bitcoin's first day above $20,000"], ["BTCUSDT", "2021-05-19", "The May 2021 crash"], ["BTCUSDT", "2022-05-11", "The week Terra Luna collapsed"],
  ["SOLUSDT", "2022-11-08", "The week FTX fell"], ["BTCUSDT", "2024-01-10", "The Bitcoin ETF approval"], ["BTCUSDT", "2024-08-05", "The August 2024 global sell-off"], ["ETHUSDT", "2025-10-10", "The October 2025 crash"]];
const C = { bg: "#111214", ink: "#EDEDEF", dim: "#A0A2A8", sun: "#F2C14B", up: "#3FB97A", dn: "#E5534B" };
const clamp = (x, a, b) => Math.min(b, Math.max(a, x)), money = (v, d = 0) => (v < 0 ? "−$" : "$") + Math.abs(v).toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d }), sgn = (v, d) => (+Math.abs(v).toFixed(d) === 0 ? "" : v < 0 ? "−" : "+"), sg = (v, d = 1) => sgn(v, d) + Math.abs(v).toFixed(d), hue = (r) => (Math.abs(r) < 0.02 ? C.dim : r < 0 ? C.dn : C.up); // hue: a break-even exit is neither a win nor a loss
let G = null, playing = false, speed = 6, queue = 0, anim = null, stopK = 1.5, rr = 2, drag = null, mouse = null, risk = 1, type = "market", tf = 1, ord = 0, multi = true;
const FR = { 1: "15m", 4: "1h", 16: "4h", 96: "1D" }; // candle sizes for the side charts, in 15-minute steps
const lay = (() => { const d = { w: 0.245, h: 0.5, p: [[4, "A"], [16, "A"]] }; try { return Object.assign(d, JSON.parse(localStorage.getItem("tm-lay") || "{}")); } catch { return d; } })(), keep = () => { try { localStorage.setItem("tm-lay", JSON.stringify(lay)); } catch {} };
const on = { "EMA 20": true, "EMA 50": false, RSI: false };
const cam = { head: 0, n: 110, lo: 0, hi: 1, pan: 0, fog: 1, now: 0.62, m: 0, side: {} };

// ---------- data
async function load(sym, start) {
  const get = async (from, n) => { const r = await fetch(`${API}?symbol=${sym}&interval=${TF}m&startTime=${from}&limit=${n}`); if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); }, ms = TF * 6e4;
  const raw = (await Promise.all([get(start, 1000), get(start + 1000 * ms, TOTAL - 1000)])).flat(), m = new Map(raw.map((k) => [k[0], { t: k[0], o: +k[1], h: +k[2], l: +k[3], c: +k[4], v: +k[5] }])), b = [];
  for (let i = 0; i < TOTAL; i++) { // exchange downtime: flat candles are fine in the history, but never in the days you trade
    const t = start + i * ms, q = m.get(t); if (q) b.push(q); else if (!i || i >= BEFORE - 200) return null; else { const c = b[i - 1].c; b.push({ t, o: c, h: c, l: c, c, v: 0 }); }
  }
  return b;
}
async function older(sym, end) { // two months of 4-hour candles before the 15-minute data, for the 4h and daily charts
  try { const r = await fetch(`${API}?symbol=${sym}&interval=4h&endTime=${end - 1}&limit=400`); return r.ok ? (await r.json()).map((k) => ({ t: k[0], o: +k[1], h: +k[2], l: +k[3], c: +k[4], v: +k[5] })) : []; } catch { return []; }
}
async function others(g) { // up to three more hidden markets from the same days
  const t = g.b[0].t; older(g.sym, t).then((h) => (g.mk.A.h = h)); const ks = Object.keys(COINS).filter((q) => q !== g.sym && Date.parse(COINS[q][1]) <= t); for (let i = ks.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [ks[i], ks[j]] = [ks[j], ks[i]]; }
  const got = await Promise.all(ks.slice(0, 5).map(async (q) => { try { const [b, h] = await Promise.all([load(q, t), older(q, t)]); return b && { sym: q, b, h, k: 100 / b[BEFORE].c }; } catch { return null; } }));
  got.filter(Boolean).slice(0, 3).forEach((m, i) => (g.mk["BCD"[i]] = m)); if (G === g) heads();
}
async function begin(famous) {
  const msg = $("msg"); msg.textContent = "Travelling…";
  try {
    let b = null, sym, ev = null;
    for (let k = 0; k < 8 && !b; k++) {
      let day;
      if (Q.get("market") && Q.get("start") && !G) { sym = Q.get("market"); day = Date.parse(Q.get("start") + "T00:00:00Z"); }
      else if (famous) { ev = DAYS[Math.floor(Math.random() * DAYS.length)]; sym = ev[0]; day = Date.parse(ev[1] + "T00:00:00Z") - (1 + Math.floor(Math.random() * 3)) * 864e5; }
      else { const ks = Object.keys(COINS); sym = ks[Math.floor(Math.random() * ks.length)]; const a = Date.parse(COINS[sym][1]), z = Date.now() - 14 * 864e5; day = Math.floor((a + Math.random() * (z - a)) / 864e5) * 864e5; }
      b = await load(sym, day - BEFORE * TF * 6e4);
    }
    if (!b) throw new Error("no clean data");
    const t0 = b[BEFORE].t, t1 = b[BEFORE + SESSION].t; ev = DAYS.find((d) => { const t = Date.parse(d[1] + "T12:00:00Z"); return t >= t0 && t <= t1; }) || null;
    G = { b, sym, ev, i: BEFORE, end: BEFORE + SESSION, k: 100 / b[BEFORE].c, s: Engine.create(), done: false, t: performance.now() }; G.mk = { A: { sym, b, h: [], k: G.k } }; others(G); heads();
    Object.assign(cam, { head: BEFORE - 40, n: 110, nT: (multi && W > 1300 ? 78 : 110) * Math.min(tf, 6), pan: 0, fog: 1, now: 0.62, lo: 0, hi: 0 }); anim = null; queue = 0; ord = 0; setType("market"); setPlay(false);
    document.body.classList.remove("done", "idle"); $("card").hidden = true; $("title").className = ""; $("intro").classList.add("off"); $("market").textContent = "Mystery market A"; document.activeElement?.blur(); ui();
  } catch (e) { console.warn(e); msg.textContent = "Couldn't get the prices. Check your connection and press the button again."; }
}

// ---------- time
const price = () => G.b[G.i].c, dist = () => Engine.atr(G.b, G.i, 14) * stopK;
function commit() { if (!anim) return; anim = null; G.i++; const t = Engine.step(G.s, G.b, G.i); if (t) flash(t); if (G.i >= G.end) { setPlay(false); queue = 0; reveal(); } ui(); }
function next(ms) { if (!G || G.done || anim || G.i >= G.end) return; anim = { t0: performance.now(), ms }; }
function setPlay(p) { playing = p; $("playI").setAttribute("d", p ? "M6 4h4.5v16H6zM13.5 4H18v16h-4.5z" : "M7 4l13 8-13 8z"); }
let pops = []; const flash = (t) => pops.push({ t, at: performance.now() });
const mul = () => (G.done ? 1 : G.k), show = (p) => { const q = p * mul(); return q.toFixed(q >= 1000 ? 1 : q >= 1 ? 2 : 5); }, lbl = (p) => { cam.pan = 0; $("note").textContent = p || ""; };
function trade(side) {
  if (!G || G.done || G.s.pos || G.s.order) return; commit(); if (G.done || G.s.pos) return; G.s.risk = risk / 100;
  if (type === "market") { Engine.open(G.s, G.b, G.i, side, dist(), rr); lbl(); } else lbl(Engine.place(G.s, type, side, ord, dist(), rr, price())); ui();
}
function shut(half) { if (!G || !G.s.pos) return; commit(); if (!G.s.pos) return; const t = Engine.close(G.s, G.b, G.i, half ? "Half" : "Closed", half ? G.s.pos.left / 2 : 0); if (t) flash(t); ui(); }
function even() { // stop to the price where fees are covered
  const p = G && G.s.pos; if (!p) return; commit(); if (!G.s.pos) return; const q = p.side > 0 ? p.entry * (1 + G.s.fee) / (1 - G.s.fee) : p.entry * (1 - G.s.fee) / (1 + G.s.fee); if (p.side * (price() - q) > 0) p.sl = q; ui();
}
const dl = (rows) => rows.map(([a, b, c]) => `<dt>${a}</dt><dd${c ? ` style="color:${c}"` : ""}>${b}</dd>`).join(""), usd = (v, d = 0) => sgn(v, d) + "$" + Math.abs(v).toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });
const held = (n) => (n * TF < 60 ? n * TF + "m" : Math.floor(n * TF / 60) + "h " + String(n * TF % 60).padStart(2, "0") + "m");
function live(px) { // the numbers that move with every tick
  const s = G.s, p = s.pos, r = p ? Engine.openR(s, clamp(px, Math.min(p.sl, p.tp), Math.max(p.sl, p.tp))) : 0, eq = s.balance + (p ? r * p.usd * p.left : 0), d = eq - s.start; $("bal").textContent = money(eq); $("day").textContent = sg(d / s.start * 100, 2) + "%"; $("day").style.color = d < -0.5 ? C.dn : d > 0.5 ? C.up : C.dim;
  if (p) { $("pUsd").textContent = usd(r * p.usd * p.left); $("pR").textContent = sg(r, 2) + "R"; $("pUsd").style.color = $("pR").style.color = r < 0 ? C.dn : C.up; const f = clamp((px - p.sl) / (p.tp - p.sl), 0, 1) * 100, g = $("gauge"); g.lastElementChild.style.left = f + "%"; g.style.setProperty("--z", clamp((p.entry - p.sl) / (p.tp - p.sl) * 100, 0, 100) + "%"); }
  else if (!s.order) { const at = type === "market" ? px : ord || px; $("buyS").textContent = $("sellS").textContent = show(at); }
}
function ui() {
  if (!G) return; const s = G.s, p = s.pos, o = s.order, px = price(); if (!ord) ord = px; live(px);
  $("ticket").hidden = !!(p || o); $("pos").hidden = !p; $("wait").hidden = !o; $("pxRow").hidden = type === "market"; if (document.activeElement !== $("px")) $("px").value = show(ord);
  $("stopO").textContent = (dist() / px * 100).toFixed(2) + "%"; $("rrO").textContent = rr + "×";
  if (!p && !o) { const u = s.balance * risk / 100, size = u / dist() * (type === "market" ? px : ord), fee = size * 2 * s.fee; $("sum").innerHTML = dl([["Position", `${money(size)} (${(size / s.balance).toFixed(1)}×)`], ["If stopped", usd(-u - fee), C.dn], ["If target hit", usd(u * rr - fee), C.up], ["Fees, both ways", money(fee, 2)]]); }
  if (p) { $("pSide").textContent = p.side > 0 ? "Long" : "Short"; $("pSide").style.color = p.side > 0 ? C.up : C.dn; $("pHeld").textContent = held(G.i - p.i); $("pInfo").innerHTML = dl([["Entry", show(p.entry)], ["Stop", show(p.sl)], ["Target", show(p.tp)], ["Position", money(p.qty * p.entry * p.left)]]); $("half").disabled = p.left < 0.3; $("be").disabled = p.side * (px - p.entry) <= p.entry * 2.1 * s.fee; }
  if (o) $("wTxt").innerHTML = `<b>${o.side > 0 ? "Buy" : "Sell"} ${o.type} at ${show(o.price)}</b><br>Waiting for the price. You can drag the line.`;
  $("log").innerHTML = s.trades.slice(-12).reverse().map((t) => `<div><span>${t.id}</span><span>${t.side > 0 ? "Long" : "Short"}</span><span>${t.why === "Stop" && Math.abs(t.r) < 0.02 ? "Even" : t.why}</span><b>${sg(t.r, 2)}R</b><b style="color:${hue(t.r)}">${usd(t.usd)}</b></div>`).join(""); $("log").hidden = !s.trades.length;
  const m = (G.i - BEFORE + 1) * TF, d = Math.floor((m - 1) / 1440); // closing time of the last finished candle
  $("clock").textContent = G.done ? "" : `Day ${Math.min(d + 1, 5)} of 5, ${String(Math.floor(m / 60) % 24).padStart(2, "0")}:${String(m % 60).padStart(2, "0")}`;
  const f = (G.i - BEFORE) / SESSION * 100; $("fill").style.width = f + "%"; $("knob").style.left = f + "%";
  $("dots").innerHTML = s.trades.map((t) => `<i style="left:${(t.j - BEFORE) / SESSION * 100}%;background:${hue(t.r)}"></i>`).join("");
}

// ---------- the reveal
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
function when(a, b) { // "March 10 to 14, 2020"
  const f = (d, m) => d.toLocaleDateString("en-US", { month: m, day: "numeric", timeZone: "UTC" }), y = b.getUTCFullYear(); if (f(a, "long") === f(b, "long")) return `${f(a, "long")}, ${y}`;
  return a.getUTCMonth() === b.getUTCMonth() ? `${f(a, "long")} to ${b.getUTCDate()}, ${y}` : `${f(a, "short")} to ${f(b, "short")}, ${y}`;
}
async function reveal() {
  if (!G || G.done) return; const g = G; setPlay(false); queue = 0; anim = null; if (G.s.pos) { const t = Engine.close(G.s, G.b, G.i, G.i >= G.end ? "End" : "Closed"); flash(t); }
  G.s.order = null; G.done = true; ui(); document.body.classList.add("done"); const ds = new Date(G.b[BEFORE].t);
  await wait(500); if (G !== g) return; $("tDate").textContent = when(ds, new Date(G.b[G.i].t)); $("tSub").textContent = COINS[G.sym][0] + (G.ev ? ". " + G.ev[2] : ""); $("title").className = "on";
  await wait(3400); if (G !== g) return; $("title").className = "on top"; card();
}
function card() {
  const s = G.s, T = Engine.entries(s), sum = T.reduce((a, t) => a + t.r, 0), net = s.balance - s.start; $("card").hidden = false; $("cHead").textContent = T.length ? (net < 0 ? "Lost " : "Made ") + money(Math.abs(net)) : "You never traded";
  const w = T.filter((t) => t.r > 0).length, hold = (G.b[G.i].c / G.b[BEFORE].c - 1) * 100;
  $("cStats").innerHTML = [["Trades", T.length], ["Winners", T.length ? `${w} of ${T.length}` : "none"], ["Best and worst", T.length ? `${usd(Math.max(...T.map((t) => t.usd)))} / ${usd(Math.min(...T.map((t) => t.usd)))}` : "none"], ["Fees paid", money(s.trades.reduce((q, t) => q + t.fee, 0))], ["Result in risk units", T.length ? sg(sum) + "R" : "0R"], ["Market in the same time", sg(hold) + "%"]].map(([a, b]) => `<dt>${a}</dt><dd>${b}</dd>`).join("");
  let life = []; try { life = JSON.parse(localStorage.getItem("tm-life") || "[]"); } catch {}
  if (!T.length) { $("cLine").textContent = "No trades, so there is nothing to compare."; hist([], 0); }
  else {
    const pr = Engine.pairs(T, G.b, G.end, s.fee), cf = Engine.coinflip(pr, 1000, 7), beat = cf.filter((x) => x < sum - 1e-9).length; hist(cf, sum);
    $("cLine").textContent = `You beat ${beat.toLocaleString("en-US")} of them.` + (T.length < 200 ? ` But ${T.length} trade${T.length > 1 ? "s are" : " is"} too few to rule out luck.` : "");
    T.forEach((t, i) => life.push([+t.r.toFixed(4), +pr[i][0].toFixed(4), +pr[i][1].toFixed(4)])); try { localStorage.setItem("tm-life", JSON.stringify(life.slice(-5000))); } catch {}
  }
  const nm = "BCD".split("").filter((q) => G.mk[q]).map((q) => `${q} was ${COINS[G.mk[q].sym][0]}`); $("cMk").textContent = nm.length && multi ? `Market ${nm.join(", ")}.` : "";
  if (life.length > T.length || (!T.length && life.length)) { const my = life.reduce((a, x) => a + x[0], 0), b = Engine.coinflip(life.map((x) => [x[1], x[2]]), 1000, 11).filter((x) => x < my - 1e-9).length; $("cLife").textContent = `All your sessions: ${life.length} trades, ${sg(my)}R, better than ${b.toLocaleString("en-US")} of 1,000 coin flippers.`; } else $("cLife").textContent = "";
}
function hist(a, me) {
  const c = $("hist"), d = devicePixelRatio || 1, W = c.clientWidth, H = c.clientHeight; c.width = W * d; c.height = H * d; const x = c.getContext("2d"); x.scale(d, d); if (!a.length) return;
  let lo = Math.min(me, ...a), hi = Math.max(me, ...a); const p = (hi - lo || 1) * 0.08; lo -= p; hi += p; const n = 27, q = Array(n).fill(0), at = (v) => (v - lo) / (hi - lo); a.forEach((v) => q[Math.min(n - 1, Math.floor(at(v) * n))]++); const m = Math.max(...q), bw = W / n;
  q.forEach((v, i) => { if (!v) return; const h = Math.max(3, v / m * (H - 62)); x.fillStyle = "#5A5C63"; x.beginPath(); x.roundRect(i * bw + 1.5, H - 26 - h, bw - 3, h, 3); x.fill(); });
  const mx = at(me) * W; x.fillStyle = C.sun; x.fillRect(mx - 2, 26, 4, H - 52); x.font = "800 17px Archivo"; x.textAlign = "center"; x.fillText("You", clamp(mx, 18, W - 18), 18); x.fillStyle = C.dim; x.font = "500 14px Archivo"; x.textAlign = "left"; x.fillText(sg(lo) + "R", 0, H - 6); x.textAlign = "right"; x.fillText(sg(hi) + "R", W, H - 6);
}

// ---------- drawing
const cv = $("cv"), x = cv.getContext("2d"); let W = 0, H = 0;
function size() { const d = Math.min(2, devicePixelRatio || 1); W = innerWidth; H = innerHeight; cv.width = W * d; cv.height = H * d; x.setTransform(d, 0, 0, d, 0, 0); } addEventListener("resize", size); size();
const cloud = (() => { const c = document.createElement("canvas"); c.width = c.height = 1024; const g = c.getContext("2d"), f = Engine.rng(5); for (let i = 0; i < 150; i++) { const r = 70 + f() * 190, X = f() * 1024, Y = f() * 1024, a = 0.03 + f() * 0.06; for (const ox of [-1024, 0, 1024]) for (const oy of [-1024, 0, 1024]) { if (X + ox + r < 0 || X + ox - r > 1024 || Y + oy + r < 0 || Y + oy - r > 1024) continue; const q = g.createRadialGradient(X + ox, Y + oy, 0, X + ox, Y + oy, r); q.addColorStop(0, `rgba(214,216,222,${a})`); q.addColorStop(1, "rgba(214,216,222,0)"); g.fillStyle = q; g.fillRect(X + ox - r, Y + oy - r, 2 * r, 2 * r); } } return c; })();
let V = {}; const Y = (p) => V.top + (cam.hi - p) / (cam.hi - cam.lo) * (V.bot - V.top), P = (y) => cam.hi - (y - V.top) / (V.bot - V.top) * (cam.hi - cam.lo), X = (i) => V.now + (i - cam.head) * V.bw;
function shown(i, g, bars = G.b) { // the candle being formed: open, first extreme, second extreme, close
  const b = bars[i]; if (g >= 1) return b; const up = b.c >= b.o, a = up ? b.l : b.h, z = up ? b.h : b.l, path = [b.o, a, z, b.c], u = g * 3, k = Math.min(2, Math.floor(u)), c = path[k] + (path[k + 1] - path[k]) * (u - k); let h = Math.max(b.o, c), l = Math.min(b.o, c); for (let j = 0; j <= k; j++) { h = Math.max(h, path[j]); l = Math.min(l, path[j]); } return { ...b, c, h, l };
}
const label = (p) => { if (!G.done) return (p * G.k).toFixed(2); const d = p >= 1000 ? 0 : p >= 10 ? 2 : 4; return "$" + p.toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d }); };
let tags = [];
function tag(y, txt, col, solid) { x.font = "700 16px Archivo"; const w = x.measureText(txt).width + 20, V = { tag: tagX(y, w) }; x.fillStyle = solid ? col : "#191A1D"; x.beginPath(); x.roundRect(V.tag - w, y - 15, w, 30, 8); x.fill(); if (!solid) { x.strokeStyle = col; x.lineWidth = 1.5; x.stroke(); } x.fillStyle = solid ? "#111214" : col; x.textAlign = "center"; x.fillText(txt, V.tag - w / 2, y + 6); }
function tagX(y, w) { let r = V.tag; for (const q of tags) if (Math.abs(q.y - y) < 32) r = Math.min(r, q.l - 6); tags.push({ y, l: r - w }); return r; } // step aside when two labels meet
let last = performance.now();
function frame(now) {
  requestAnimationFrame(frame); const dt = Math.min(0.05, (now - last) / 1000); last = now; tags = []; x.globalAlpha = 1; x.fillStyle = C.bg; x.fillRect(0, 0, W, H);
  if (!G) { fog(now, W * 0.35, 1); return; }
  if (anim && now - anim.t0 >= anim.ms) commit(); if (!anim && !G.done) { if (queue > 0) { queue--; next(16); } else if (playing) next(1000 / speed); }
  const g = anim ? clamp((now - anim.t0) / anim.ms, 0, 1) : 1, head = G.done ? TOTAL - 1 : G.i + (anim ? g : 0), k = 1 - Math.exp(-dt * (G.done ? 1.7 : 7)); cam.head += (head + cam.pan - cam.head) * k; cam.n += ((G.done ? TOTAL - BEFORE + 60 : cam.nT || (multi && W > 1300 ? 78 : 110)) - cam.n) * k; const big = multi && !G.done && W > 1300, desk = W > 900 && !document.body.classList.contains("clean") ? 388 : 24, SW = clamp(W * lay.w, 340, W - desk - 560); cam.m += ((big ? 1 : 0) - cam.m) * (G.done ? 1 - Math.exp(-dt * 12) : k); const nowT = G.done ? (W > 900 ? 1 - 580 / W : 0.84) : big ? (W - desk - SW - 24) * 0.74 / W : W > 900 ? 0.62 : 0.8; cam.now += (nowT - cam.now) * k; cam.fog += ((G.done ? 0 : 1) - cam.fog) * (1 - Math.exp(-dt * 1.6));
  V = { now: W * cam.now, top: G.done || W <= 820 ? Math.max(130, H * 0.15) : 250, bot: H - (G.done ? 70 : W > 820 ? 190 + (on.RSI ? 120 : 0) : 435), bw: W * cam.now / cam.n, tag: G.done ? W * cam.now + 74 : W - desk - (SW + 24) * cam.m }; const L = G.done ? TOTAL - 1 : anim ? G.i + 1 : G.i, i0 = Math.max(0, Math.floor(cam.head - cam.n - 1)), i1 = Math.min(L, Math.ceil(cam.head + (W - V.now) / V.bw)); let lo = Infinity, hi = -Infinity, vm = 0;
  for (let i = i0; i <= i1; i++) { const b = i > G.i && !G.done ? shown(i, g) : G.b[i]; lo = Math.min(lo, b.l); hi = Math.max(hi, b.h); vm = Math.max(vm, b.v); }
  const p = G.s.pos, want = G.s.order ? G.s.order.price : !p && !G.done && type !== "market" ? ord : 0; if (want) { lo = Math.min(lo, want); hi = Math.max(hi, want); } if (p && !cam.pan) { lo = Math.min(lo, p.sl, p.tp); hi = Math.max(hi, p.sl, p.tp); } const pad = (hi - lo) * 0.06 || hi * 0.001; lo -= pad; hi += pad; if (!cam.hi) { cam.lo = lo; cam.hi = hi; } cam.lo += (lo - cam.lo) * k; cam.hi += (hi - cam.hi) * k;
  // grid
  const span = cam.hi - cam.lo, m = G.done ? 1 : G.k, raw = span * m / 5, e = Math.pow(10, Math.floor(Math.log10(raw))), st = [1, 2, 5, 10].find((q) => q * e >= raw) * e; x.font = "500 15px Archivo"; const ticks = []; for (let q = Math.ceil(cam.lo * m / st) * st; q < cam.hi * m; q += st) { const y = Y(q / m); ticks.push([y, q / m]); x.fillStyle = "rgba(255,255,255,.055)"; x.fillRect(0, y, W, 1); }
  // trades already closed, position zones
  if (p) { const xa = X(p.i), xb = V.now + (W - V.now) * 0.42, ye = Y(p.entry); for (const [q, col] of [[p.tp, C.up], [p.sl, C.dn]]) { const y = Y(q), gr = x.createLinearGradient(xa, 0, xb, 0); gr.addColorStop(0, col + "14"); gr.addColorStop(0.75, col + "3D"); gr.addColorStop(1, col + "00"); x.fillStyle = gr; x.fillRect(xa, Math.min(y, ye), xb - xa, Math.abs(y - ye)); } }
  // candles, joined into the chosen size. Only candles that already happened are used.
  const gs = groups(L, g), lines = [["EMA 20", 20, "#F2C14B"], ["EMA 50", 50, "#6FA8FF"]].filter((q) => on[q[0]]); let over = null, vq = 0; for (const q of gs) if (q.b >= i0) vq = Math.max(vq, q.v);
  for (const q of gs) {
    if (q.b < i0 || q.a > i1) continue; const u = q.c >= q.o, col = u ? C.up : C.dn, cx = X((q.a + q.b) / 2), w = Math.max(1, V.bw * (q.b - q.a + 1) * 0.66), al = G.done && (q.b < BEFORE || q.a > G.i) ? 0.42 : 1; x.fillStyle = col;
    const vh = q.v / vq * (H * 0.07); x.globalAlpha = al * 0.22; x.fillRect(cx - w / 2, V.bot + 34 - vh, w, vh); x.globalAlpha = al; const ww = Math.max(1, Math.min(2.5, w * 0.16)); x.fillRect(cx - ww / 2, Y(q.h), ww, Math.max(1, Y(q.l) - Y(q.h))); const ya = Y(Math.max(q.o, q.c)), h = Math.max(1.5, Y(Math.min(q.o, q.c)) - ya); if (w > 5) { x.beginPath(); x.roundRect(cx - w / 2, ya, w, h, Math.min(2.5, h / 2)); x.fill(); } else x.fillRect(cx - w / 2, ya, w, h);
    if (mouse && (cam.m < 0.5 || mouse.x < V.tag) && Math.abs(mouse.x - cx) <= V.bw * (q.b - q.a + 1) / 2 + 0.5) over = q;
  }
  x.globalAlpha = G.done ? 0.6 : 0.9; x.lineWidth = 2; x.lineJoin = "round"; for (const [, n, col] of lines) { x.strokeStyle = col; x.beginPath(); let v = 0, f = false; gs.forEach((q, k) => { v = k < n ? v + q.c / n : v + (q.c - v) * 2 / (n + 1); if (k < n || q.b < i0) return; const xx = X((q.a + q.b) / 2); f ? x.lineTo(xx, Y(v)) : x.moveTo(xx, Y(v)); f = true; }); x.stroke(); }
  if (on.RSI && !G.done) rsi(gs, i0);
  x.globalAlpha = 1;
  for (const t of G.s.trades) { const a = X(t.i), b = X(t.j), ya = Y(t.entry), yb = Y(t.exit), col = hue(t.r); x.strokeStyle = C.ink; x.lineWidth = 2; x.setLineDash([5, 5]); x.beginPath(); x.moveTo(a, ya); x.lineTo(b, yb); x.stroke(); x.setLineDash([]); mark(a, ya, C.ink, t.side); dot(b, yb, col); }
  if (p) mark(X(p.i), Y(p.entry), C.ink, p.side);
  // the edge of time
  const px = anim ? shown(G.i + 1, g).c : price(), ex = X(L) + V.bw * 0.5; if (cam.fog > 0.01) fog(now, ex, cam.fog);
  if (!G.done) { const gl = x.createLinearGradient(0, V.top - 60, 0, V.bot + 60); gl.addColorStop(0, "rgba(242,193,75,0)"); gl.addColorStop(0.5, "rgba(242,193,75,.95)"); gl.addColorStop(1, "rgba(242,193,75,0)"); x.save(); x.shadowColor = C.sun; x.shadowBlur = 26; x.fillStyle = gl; x.fillRect(ex, V.top - 60, 2.5, V.bot - V.top + 120); x.restore(); }
  x.font = "500 15px Archivo"; x.textAlign = "right"; x.fillStyle = C.dim; const busy = [Y(px), ...(p ? [Y(p.sl), Y(p.tp), Y(p.entry)] : [])]; for (const [y, q] of ticks) if (y > V.top - 20 && y < V.bot + 20 && (G.done || busy.every((b) => Math.abs(b - y) > 26))) x.fillText(label(q), V.tag - 8, y + 5);
  const o = G.s.order; if (o) { const y = Y(o.price), col = o.side > 0 ? C.up : C.dn; x.strokeStyle = col; x.lineWidth = drag?.k === "order" ? 3.5 : 2; x.setLineDash([10, 7]); x.beginPath(); x.moveTo(0, y); x.lineTo(V.tag - 150, y); x.stroke(); x.setLineDash([]); tag(y, `${o.side > 0 ? "Buy" : "Sell"} ${o.type} ${label(o.price)}`, col); }
  else if (!G.done && !p && type !== "market") { const y = Y(ord); x.strokeStyle = C.ink; x.lineWidth = 1.5; x.setLineDash([4, 6]); x.beginPath(); x.moveTo(0, y); x.lineTo(V.tag - 110, y); x.stroke(); x.setLineDash([]); tag(y, `Price ${label(ord)}`, C.ink); }
  if (p) for (const [q, col, n] of [[p.tp, C.up, "Target"], [p.sl, C.dn, "Stop"]]) { const y = Y(q); x.strokeStyle = col; x.lineWidth = drag?.k === (n === "Stop" ? "sl" : "tp") ? 3.5 : 2; x.beginPath(); x.moveTo(X(p.i), y); x.lineTo(V.tag - 130, y); x.stroke(); tag(y, `${n} ${label(q)}`, col); }
  if (!G.done) { x.strokeStyle = C.sun; x.globalAlpha = 0.6; x.lineWidth = 1.5; x.setLineDash([3, 6]); x.beginPath(); x.moveTo(ex, Y(px)); x.lineTo(V.tag - 80, Y(px)); x.stroke(); x.setLineDash([]); x.globalAlpha = 1; tag(Y(px), label(px), C.sun, true); }
  else { x.globalAlpha = clamp(1.4 - cam.fog * 3, 0, 1); const near = X(G.i) - X(BEFORE) < 230; for (const [i, n] of [[BEFORE, "You arrived"], [G.i, "You left"]]) { const q = X(i); x.fillStyle = C.sun; x.fillRect(q - 1, V.top + 30, 2, V.bot - V.top - 32); x.font = "700 17px Archivo"; const L = (i === BEFORE) !== near, m = near ? 5 : 9; x.textAlign = L ? "left" : "right"; x.fillText(n, L ? q + m : Math.max(q - m, x.measureText(n).width + 4), V.bot + 18); } x.globalAlpha = 1; }
  if (cam.m > 0.01) sides(Math.min(L, anim ? G.i + 1 : G.i), g, W - desk + (1 - cam.m) * 60, SW, k); else box = null; const sh = cam.m > 0.6 && !G.done; if ($("heads").hidden === sh) $("heads").hidden = !sh;
  pops = pops.filter((q) => now - q.at < 1900); for (const q of pops) { const u = (now - q.at) / 1900, col = hue(q.t.r); x.globalAlpha = Math.min(1, (1 - u) * 2.2); x.font = "850 46px Archivo"; x.textAlign = "center"; x.lineWidth = 9; x.strokeStyle = C.bg; x.lineJoin = "round"; const s = usd(q.t.usd), yy = clamp(Y(q.t.exit), V.top + 90, V.bot) - 40 - 50 * (1 - Math.pow(1 - u, 3)); x.strokeText(s, X(q.t.j), yy); x.fillStyle = col; x.fillText(s, X(q.t.j), yy); x.globalAlpha = 1; }
  if (anim && !G.done) live(px);
  const free = mouse && !drag && (cam.m < 0.5 || mouse.x < V.tag) && mouse.y > V.top - 40 && mouse.y < V.bot + 40; if (free && (over || G.done)) { x.strokeStyle = "rgba(255,255,255,.28)"; x.lineWidth = 1; x.setLineDash([4, 4]); x.beginPath(); x.moveTo(mouse.x, V.top - 40); x.lineTo(mouse.x, V.bot + 34); x.moveTo(0, mouse.y); x.lineTo(V.tag - 90, mouse.y); x.stroke(); x.setLineDash([]); tag(mouse.y, label(P(mouse.y)), C.dim); }
  const q = over || gs[gs.length - 1], ch = (q.c / q.o - 1) * 100; if (!G.done) $("ohlc").innerHTML = `O<b>${show(q.o)}</b>H<b>${show(q.h)}</b>L<b>${show(q.l)}</b>C<b>${show(q.c)}</b><span style="color:${ch < 0 ? C.dn : C.up}">${sg(ch, 2)}%</span>`;
}
// two side charts: any candle size, this market or another hidden one from the same days
let box = null; // where the side charts are, for the mouse
function joined(m, L, g, f) { // nothing after "now" is ever used
  const out = [], ms = f * TF * 6e4; let q = null, key = -1; const add = (b) => { const k = Math.floor(b.t / ms); if (k !== key) { key = k; out.push((q = { t: k * ms, o: b.o, h: b.h, l: b.l, c: b.c })); } else { q.h = Math.max(q.h, b.h); q.l = Math.min(q.l, b.l); q.c = b.c; } };
  if (f >= 16) for (const b of m.h) add(b); for (let i = 0; i <= L; i++) add(i > G.i ? shown(i, g, m.b) : m.b[i]); return out;
}
function sides(L, g, right, w, k) {
  const y0 = 28, y1 = H - 126, gap = 16, l = right - w, h0 = (y1 - y0 - gap) * lay.h; box = { l, r: right, y0, y1, mid: y0 + h0 + gap / 2 }; x.save(); x.globalAlpha = cam.m;
  x.fillStyle = C.bg; x.fillRect(l - 16, 0, W - l + 16, H); // the fog ends where the side charts begin
  lay.p.forEach(([f, id], n) => {
    const t = n ? y0 + h0 + gap : y0, h = n ? y1 - t : h0, mk = G.mk[id] || G.mk.A, own = mk === G.mk.A, gs = joined(mk, L, g, f), xr = l + w - 104, N = clamp(Math.round((xr - l - 14) / 6.2), 24, 200), v = gs.slice(-N), bw = (xr - l - 14) / N, top = t + 70, bot = t + h - 22; let lo = Infinity, hi = -Infinity; for (const q of v) { lo = Math.min(lo, q.l); hi = Math.max(hi, q.h); }
    const p = own && G.s.pos, ls = p ? [[p.tp, C.up], [p.sl, C.dn], [p.entry, C.ink]] : []; for (const [q] of ls) { lo = Math.min(lo, q); hi = Math.max(hi, q); } const pd = (hi - lo) * 0.04 || hi * 0.001, id2 = n + "/" + f + "/" + mk.sym; let c = cam.side[n]; if (!c || c.id !== id2 || c.g !== G) c = cam.side[n] = { id: id2, g: G, lo: lo - pd, hi: hi + pd }; c.lo += (lo - pd - c.lo) * k; c.hi += (hi + pd - c.hi) * k; const yy = (q) => top + (c.hi - q) / (c.hi - c.lo) * (bot - top);
    x.save(); x.beginPath(); x.roundRect(l, t, w, h, 18); x.fillStyle = "#17181B"; x.fill(); x.strokeStyle = "rgba(255,255,255,.09)"; x.lineWidth = 1; x.stroke(); x.clip();
    const gr = x.createLinearGradient(xr, 0, l + w, 0); gr.addColorStop(0, "rgba(242,193,75,.20)"); gr.addColorStop(1, "rgba(150,152,160,.10)"); x.fillStyle = gr; x.fillRect(xr, t + 54, w, h);
    for (let j = 1; j < 4; j++) { x.fillStyle = "rgba(255,255,255,.045)"; x.fillRect(l, top + (bot - top) * j / 4, w, 1); }
    v.forEach((q, j) => { const col = q.c >= q.o ? C.up : C.dn, cx = xr - (v.length - j - 0.5) * bw, b = Math.max(1.5, bw * 0.66); x.fillStyle = col; x.fillRect(cx - 0.8, yy(q.h), 1.6, Math.max(1, yy(q.l) - yy(q.h))); const ya = yy(Math.max(q.o, q.c)); x.fillRect(cx - b / 2, ya, b, Math.max(1.5, yy(Math.min(q.o, q.c)) - ya)); });
    if (on["EMA 20"]) { x.strokeStyle = C.sun; x.lineWidth = 1.8; x.lineJoin = "round"; x.beginPath(); let e = 0, first = true; gs.forEach((q, j) => { e = j < 20 ? e + q.c / 20 : e + (q.c - e) * 2 / 21; const m = j - (gs.length - v.length); if (j < 20 || m < 0) return; const cx = xr - (v.length - m - 0.5) * bw; first ? x.moveTo(cx, yy(e)) : x.lineTo(cx, yy(e)); first = false; }); x.stroke(); }
    for (const [q, col] of ls) { x.strokeStyle = col; x.lineWidth = 1.6; x.setLineDash(col === C.ink ? [4, 5] : []); x.beginPath(); x.moveTo(l + w * 0.42, yy(q)); x.lineTo(l + w, yy(q)); x.stroke(); } x.setLineDash([]);
    const px = gs[gs.length - 1].c, s = (px * (own ? G.k : mk.k)).toFixed(2), yp = yy(px); x.fillStyle = C.sun; x.fillRect(xr, t + 54, 2, h - 54); x.font = "700 15px Archivo"; const tw = x.measureText(s).width + 16; x.beginPath(); x.roundRect(l + w - tw - 10, yp - 13, tw, 26, 7); x.fill(); x.fillStyle = "#111214"; x.textAlign = "center"; x.fillText(s, l + w - 10 - tw / 2, yp + 5); x.restore();
    const el = $("h" + n), st = `left:${l + 12}px;top:${t + 12}px;width:${w - 24}px`; if (el.dataset.st !== st) { el.style.cssText = st; el.dataset.st = st; }
  });
  const gx = l - 8, hot = grip(mouse) || drag?.k; for (const [k2, a, b, ww, hh] of [["sw", gx - 2, (y0 + y1) / 2 - 32, 4, 64], ["sh", l + w / 2 - 32, box.mid - 2, 64, 4]]) { x.fillStyle = hot === k2 ? C.sun : "rgba(255,255,255,.28)"; x.beginPath(); x.roundRect(a, b, ww, hh, 2); x.fill(); } x.restore();
}
function grip(e) { // the two lines you can drag to resize the charts
  if (!e || !box || cam.m < 0.5 || G?.done) return null; const X0 = e.clientX ?? e.x, Y0 = e.clientY ?? e.y; if (Math.abs(X0 - box.l + 8) < 9 && Y0 > box.y0 && Y0 < box.y1) return "sw"; return X0 > box.l && X0 < box.r && Math.abs(Y0 - box.mid) < 9 ? "sh" : null;
}
function heads() { [0, 1].forEach((n) => { const pick = (i) => (v) => { lay.p[n] = [...lay.p[n]]; lay.p[n][i] = v; keep(); }; seg("f" + n, Object.keys(FR).map((f) => [+f, FR[f]]), (v) => v === lay.p[n][0], pick(0)); seg("m" + n, "ABCD".split("").map((q) => [q, q, q === "A" ? "The market you trade" : "Another hidden market, same days"]), (v) => v === (G?.mk?.[lay.p[n][1]] ? lay.p[n][1] : "A"), pick(1)); [...$("m" + n).children].forEach((b, i) => (b.disabled = !G?.mk?.["ABCD"[i]])); }); }
function groups(L, g, f = tf) { const out = [], ms = f * TF * 6e4; let q = null, key = -1; for (let i = 0; i <= L; i++) { const b = i > G.i && !G.done ? shown(i, g) : G.b[i], k = Math.floor(b.t / ms); if (k !== key) { key = k; out.push((q = { a: i, b: i, o: b.o, h: b.h, l: b.l, c: b.c, v: b.v })); } else { q.b = i; q.h = Math.max(q.h, b.h); q.l = Math.min(q.l, b.l); q.c = b.c; q.v += b.v; } } return out; }
function rsi(gs, i0) {
  const t = V.bot + 52, h = 92, yy = (v) => t + (100 - v) / 100 * h; x.globalAlpha = 1; x.fillStyle = "rgba(255,255,255,.035)"; x.fillRect(0, yy(70), V.tag, yy(30) - yy(70)); x.font = "600 14px Archivo"; x.textAlign = "left"; x.fillStyle = C.dim; x.fillText("RSI 14", 38, t + 14);
  let up = 0, dn = 0, f = false, v = 50; x.strokeStyle = "#C79BF2"; x.lineWidth = 2; x.beginPath(); for (let k = 1; k < gs.length; k++) { const d = gs[k].c - gs[k - 1].c, a = Math.max(d, 0), b = Math.max(-d, 0); if (k <= 14) { up += a / 14; dn += b / 14; } else { up = (up * 13 + a) / 14; dn = (dn * 13 + b) / 14; } if (k < 14) continue; v = dn ? 100 - 100 / (1 + up / dn) : 100; if (gs[k].b < i0) continue; const xx = X((gs[k].a + gs[k].b) / 2); f ? x.lineTo(xx, yy(v)) : x.moveTo(xx, yy(v)); f = true; } x.stroke(); x.fillStyle = "#C79BF2"; x.textAlign = "left"; x.font = "700 16px Archivo"; x.fillText(v.toFixed(0), X(gs[gs.length - 1].b) + 14, yy(v) + 5);
}
function mark(a, y, col, side) { x.fillStyle = col; x.strokeStyle = C.bg; x.lineWidth = 3; x.beginPath(); x.moveTo(a, y - side * 11); x.lineTo(a + 10, y + side * 8); x.lineTo(a - 10, y + side * 8); x.closePath(); x.stroke(); x.fill(); }
function dot(a, y, col) { x.fillStyle = col; x.strokeStyle = C.bg; x.lineWidth = 3; x.beginPath(); x.arc(a, y, 7, 0, 7); x.stroke(); x.fill(); }
const fc = document.createElement("canvas"), fx = fc.getContext("2d");
function fog(now, x0, a) { // drawn at half size on its own canvas, then faded in from the edge of time
  const w = fc.width = Math.max(2, Math.ceil((W - x0) / 2)), h = fc.height = Math.ceil(H / 2), t = now / 1000; fx.fillStyle = "#1D1E22"; fx.fillRect(0, 0, w, h);
  for (const [vx, vy, s, al] of [[-9, 3, 0.95, 0.62], [-19, -6, 0.6, 0.5], [-33, 4, 0.36, 0.28]]) { const S = 1024 * s, ox = ((t * vx) % S + S) % S - S, oy = ((t * vy) % S + S) % S - S; fx.globalAlpha = al; for (let i = ox; i < w; i += S) for (let j = oy; j < h; j += S) fx.drawImage(cloud, i, j, S, S); }
  fx.globalAlpha = 1; let g = fx.createRadialGradient(0, h * 0.45, 0, 0, h * 0.45, 300); g.addColorStop(0, "rgba(242,193,75,.42)"); g.addColorStop(1, "rgba(242,193,75,0)"); fx.fillStyle = g; fx.fillRect(0, 0, w, h);
  g = fx.createLinearGradient(0, 0, 0, h); g.addColorStop(0, "rgba(17,18,20,.85)"); g.addColorStop(0.35, "rgba(17,18,20,.1)"); g.addColorStop(0.7, "rgba(17,18,20,.1)"); g.addColorStop(1, "rgba(17,18,20,.9)"); fx.fillStyle = g; fx.fillRect(0, 0, w, h);
  fx.globalCompositeOperation = "destination-in"; g = fx.createLinearGradient(0, 0, Math.min(w, 150), 0); g.addColorStop(0, "rgba(0,0,0,.12)"); g.addColorStop(0.5, "rgba(0,0,0,.72)"); g.addColorStop(1, "#000"); fx.fillStyle = g; fx.fillRect(0, 0, w, h); fx.globalCompositeOperation = "source-over";
  x.globalAlpha = a; x.drawImage(fc, x0, 0, W - x0, H); x.globalAlpha = 1;
}
requestAnimationFrame(frame);

// ---------- controls
function seg(id, items, cur, pick) { const el = $(id); el.innerHTML = ""; for (const [v, n, tip] of items) { const b = document.createElement("button"); b.textContent = n; if (tip) b.title = tip; b.setAttribute("aria-pressed", cur(v)); b.onclick = () => { pick(v); [...el.children].forEach((q, i) => q.setAttribute("aria-pressed", cur(items[i][0]))); b.blur(); ui(); }; el.append(b); } }
function setType(v) { type = v; ord = 0; $("note").textContent = ""; seg("type", [["market", "Market"], ["limit", "Limit"], ["stop", "Stop"]], (q) => q === type, (q) => { type = q; $("note").textContent = q === "limit" ? "Buy lower or sell higher than now." : q === "stop" ? "Buy higher or sell lower than now." : ""; ord = G ? price() : 0; }); }
heads(); setType("market"); seg("riskB", [0.5, 1, 2, 5].map((v) => [v, v + "%"]), (v) => v === risk, (v) => (risk = v)); seg("tf", [[1, "15m"], [4, "1h"], [16, "4h"]], (v) => v === tf, (v) => { cam.nT = clamp((cam.nT || 110) * Math.min(v, 6) / Math.min(tf, 6), 40, 900); tf = v; }); seg("lay", [[false, "1 chart"], [true, "3 charts", "Switch with M"]], (v) => v === multi, (v) => { multi = v; cam.nT = 0; }); seg("ind", Object.keys(on).map((k) => [k, k]), (k) => on[k], (k) => (on[k] = !on[k]));
$("px").oninput = (e) => { const v = +e.target.value; if (G && v > 0) ord = v / mul(); }; $("px").onchange = () => { $("px").blur(); ui(); }; $("pxNow").onclick = () => { ord = price(); ui(); }; $("half").onclick = () => shut(true); $("be").onclick = even; $("cancel").onclick = () => { G.s.order = null; ui(); }; const clean = () => document.body.classList.toggle("clean"); $("clean").onclick = clean;
$("speed").className = "seg"; for (const v of [2, 6, 15, 40]) { const b = document.createElement("button"); b.textContent = v + "×"; b.title = v + " candles a second"; b.setAttribute("aria-pressed", v === speed); b.onclick = () => { speed = v; [...$("speed").children].forEach((q) => q.setAttribute("aria-pressed", q === b)); b.blur(); }; $("speed").append(b); }
$("play").onclick = (e) => { cam.pan = 0; setPlay(!playing); e.currentTarget.blur(); }; $("one").onclick = () => { setPlay(false); cam.pan = 0; next(260); }; $("buy").onclick = () => trade(1); $("sell").onclick = () => trade(-1); $("close").onclick = () => shut(); $("reveal").onclick = reveal;
$("stop").oninput = (e) => { stopK = +e.target.value; ui(); }; $("rr").oninput = (e) => { rr = +e.target.value; ui(); }; $("goR").onclick = () => begin(false); $("goF").onclick = () => begin(true); $("again").onclick = () => { $("msg").textContent = "Real prices from Binance. No account, no real money."; $("intro").classList.remove("off"); $("card").hidden = true; $("title").className = ""; }; $("hide").onclick = () => { $("card").hidden = true; };
$("track").onclick = (e) => { if (!G || G.done) return; const r = $("track").getBoundingClientRect(), to = BEFORE + Math.round((e.clientX - r.left) / r.width * SESSION); if (to > G.i) { setPlay(false); cam.pan = 0; queue = to - G.i - (anim ? 1 : 0); } };
addEventListener("click", (e) => { if (e.detail) e.target.closest("button")?.blur(); }); // so that Space keeps meaning play
addEventListener("keydown", (e) => { if (!G || G.done || e.ctrlKey || e.metaKey || e.altKey || !$("intro").classList.contains("off")) return; const k = e.key.toLowerCase(); if (e.target.tagName === "BUTTON" && (k === " " || k === "enter")) return; if (e.target.type === "number" || (e.target.tagName === "INPUT" && k.startsWith("arrow"))) return; if (k === " ") { e.preventDefault(); $("play").click(); } else if (k === "arrowright") $("one").click(); else if (e.repeat) return; else if (k === "b") trade(1); else if (k === "s") trade(-1); else if (k === "x") shut(); else if (k === "h") shut(true); else if (k === "e") even(); else if (k === "c") clean(); else if (k === "m") $("lay").children[multi ? 0 : 1].click(); });
function near(e) { // which line is under the pointer?
  if (!G || G.done || (box && e.clientX > box.l - 16)) return null; const p = G.s.pos, o = G.s.order, c = p ? [["sl", p.sl], ["tp", p.tp]] : o ? [["order", o.price]] : type !== "market" ? [["ord", ord]] : []; if (p && e.clientX < X(p.i)) return null;
  const q = c.map(([k, v]) => [k, Math.abs(e.clientY - Y(v))]).sort((a, b) => a[1] - b[1])[0]; return q && q[1] <= 14 ? q[0] : null;
}
cv.addEventListener("pointerdown", (e) => { if (!G) return; const gk = grip(e), k = near(e); if (!gk && box && !G.done && e.clientX > box.l) return; drag = gk ? { k: gk } : k ? { k } : { x: e.clientX, pan: cam.pan }; cv.setPointerCapture(e.pointerId); });
cv.addEventListener("pointerleave", () => (mouse = null));
cv.addEventListener("pointermove", (e) => {
  if (!G) return; mouse = e.pointerType === "touch" ? null : { x: e.clientX, y: e.clientY }; if (drag?.k === "sw") { const desk = document.body.classList.contains("clean") ? 24 : 388; lay.w = clamp(W - desk - e.clientX - 8, 340, W - desk - 560) / W; return; } if (drag?.k === "sh") { lay.h = clamp((e.clientY - box.y0 - 8) / (box.y1 - box.y0 - 16), 0.25, 0.75); return; }
  if (!drag) { const gk = grip(e); cv.style.cursor = gk ? (gk === "sw" ? "col-resize" : "row-resize") : near(e) ? "ns-resize" : "crosshair"; return; } const p = G.s.pos, o = G.s.order, q = P(e.clientY), c = price(), gap = c * 0.0002;
  const keep = (up) => (up ? Math.min(q, c - gap) : Math.max(q, c + gap)); // never past the current price
  if (drag.k === "ord") { if (type !== "market" && !p && !o) ord = q; } else if (drag.k === "order") { if (o) o.price = keep(o.type === "limit" ? o.side > 0 : o.side < 0); } else if (drag.k) { if (p) p[drag.k] = keep((drag.k === "sl") === (p.side > 0)); } else if (!G.done) cam.pan = clamp(drag.pan - (e.clientX - drag.x) / V.bw, -(G.i - 60), 0);
  if (drag.k) ui();
});
for (const n of ["pointerup", "pointercancel"]) cv.addEventListener(n, () => { if (drag?.k === "sw" || drag?.k === "sh") keep(); drag = null; });
cv.addEventListener("wheel", (e) => { cam.nT = clamp((cam.nT || 110) * (e.deltaY > 0 ? 1.12 : 0.89), 40, 900); }, { passive: true });
if (Q.get("market")) begin(false);
