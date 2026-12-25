// The bank simulator for the web page: a line-by-line port of bank_sim.simulate (Python).
// The official numbers in the report come from the Python version; this one uses another random generator,
// so single days differ, but averages over many days agree (checked with test_sim.mjs).
"use strict";

const T_STOP = 435, T_17 = 465;

function makeRng(seed) {                       // mulberry32: small, fast, seedable
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const expo = (r, mean) => -mean * Math.log(1 - r());
const unif = (r, a, b) => a + (b - a) * r();

class Heap {                                    // event list, ordered by time then by insertion
  constructor() { this.a = []; }
  push(x) { const a = this.a; a.push(x); let i = a.length - 1;
    while (i > 0) { const p = (i - 1) >> 1; if (less(a[i], a[p])) { [a[i], a[p]] = [a[p], a[i]]; i = p; } else break; } }
  pop() { const a = this.a, top = a[0], last = a.pop();
    if (a.length) { a[0] = last; let i = 0;
      for (;;) { const l = 2 * i + 1, r = l + 1; let m = i;
        if (l < a.length && less(a[l], a[m])) m = l;
        if (r < a.length && less(a[r], a[m])) m = r;
        if (m === i) break; [a[i], a[m]] = [a[m], a[i]]; i = m; } }
    return top; }
  get size() { return this.a.length; }
}
const less = (x, y) => x[0] < y[0] || (x[0] === y[0] && x[1] < y[1]);

// cfg: {counters: [{name, mean, close (minutes after 9:15, or null = until the bank is empty), fails}],
//       table: closing minute or null, scale: arrival multiplier, mtbf, repair}
// log: filled with every customer when called, as in Python: [ticket time, type, called, server (-1 = table), leaves]
function simulate(cfg, seed, trace, log) {
  const ra = makeRng(seed * 7919 + 1), rs = makeRng(seed * 104729 + 17);
  const scale = cfg.scale ?? 1, mtbf = cfg.mtbf ?? 180, repair = cfg.repair ?? 12;
  const C = cfg.counters.map(c => ({ ...c, busy: false, down: false, failPending: false, busyTime: 0, downTime: 0,
                                     served: 0, lastEnd: 0 }));
  const tableClose = cfg.table;
  const table = { busy: false, served: 0, lastEnd: 0 };
  const q2 = [], q2p = [], q3 = [], w2 = [], w3 = [];
  const ev = new Heap(); let seq = 0, now = 0, n = 0, qArea = 0, lastT = 0;
  const push = (t, kind, data) => ev.push([t, ++seq, kind, data]);
  const gap = typ => typ === 2 ? unif(ra, 29, 39) / scale : expo(ra, (typ === 1 ? 3.89 : 29.62) / scale);
  const isOpen = c => now < (c.close ?? 5000);      // 5000: without it breakdowns would repeat for ever
  const canServe = c => !c.busy && !c.down && (c.close == null || isOpen(c));
  const q2len = () => q2.length + q2p.length;

  for (const typ of [1, 2, 3]) push(gap(typ), "arr", typ);
  C.forEach((c, i) => { if (c.fails && mtbf > 0) push(expo(rs, mtbf), "fail", i); });

  function startCounter(i) {
    const c = C[i];
    if (!canServe(c)) return;
    if (c.failPending) { c.failPending = false; c.down = true; c.downTime += repair; push(now + repair, "repair", i); return; }
    if (!(q2.length || q2p.length)) return;
    const [tk, typ] = (q2p.length ? q2p : q2).shift();
    w2.push(now - tk);
    const s = expo(rs, c.mean);
    c.busy = true; c.busyTime += s; c.served++;
    push(now + s, "dep", i);
    if (log) log.push([tk, typ, now, i, now + s]);
  }
  function startTable() {
    if (table.busy || !q3.length || tableClose == null || now >= tableClose) return;
    const [tk] = q3.shift();
    w3.push(now - tk);
    const s = unif(rs, 9.5, 10.5);
    table.busy = true; table.served++;
    push(now + s, "tdep");
    if (log) log.push([tk, 3, now, -1, now + s]);
  }
  function dispatch() {
    const free = C.map((c, i) => i).filter(i => canServe(C[i]));
    for (let k = free.length - 1; k > 0; k--) { const j = Math.floor(rs() * (k + 1)); [free[k], free[j]] = [free[j], free[k]]; }
    free.forEach(startCounter);
    startTable();
  }

  while (ev.size) {
    const [t, , kind, data] = ev.pop();
    qArea += q2len() * (t - lastT); lastT = now = t;
    if (kind === "arr") {
      n++;
      if (data === 3 && tableClose != null && now < tableClose) q3.push([now, 3]);
      else if (data === 2) q2p.push([now, 2]);
      else q2.push([now, data]);
      const nxt = now + gap(data);
      if (nxt < T_STOP) push(nxt, "arr", data);
    } else if (kind === "dep") { C[data].busy = false; C[data].lastEnd = now; }
    else if (kind === "tdep") { table.busy = false; table.lastEnd = now; }
    else if (kind === "fail") {
      const c = C[data];
      if (isOpen(c)) {
        if (c.busy) c.failPending = true;
        else { c.down = true; c.downTime += repair; push(now + repair, "repair", data); }
      }
    } else if (kind === "repair") {
      const c = C[data]; c.down = false;
      if (isOpen(c)) push(now + expo(rs, mtbf), "fail", data);
    }
    if (tableClose != null && now >= tableClose && q3.length && !table.busy) {
      q2.push(...q3.splice(0)); q2.sort((x, y) => x[0] - y[0]);
    }
    dispatch();
    if (trace) trace.push({
      t: now, q2: q2len(), prime: q2p.length, q3: q3.length, served: w2.length + w3.length,
      meanWait: w2.length ? w2.reduce((a, b) => a + b, 0) / w2.length : 0,
      counters: C.map(c => c.down ? "down" : c.busy ? "busy" : isOpen(c) ? "idle" : "closed"),
      table: tableClose == null ? null : table.busy ? "busy" : now < tableClose ? "idle" : "closed",
    });
  }
  const end = Math.max(table.lastEnd, ...C.map(c => c.lastEnd));
  const staffMin = C.reduce((s, c) => s + (c.close == null ? Math.max(c.lastEnd, T_17) : c.close), 0) + (tableClose ?? 0);
  return {
    customers: n, end, waitQ2: w2.length ? w2.reduce((a, b) => a + b, 0) / w2.length : 0,
    maxWait: w2.length ? Math.max(...w2) : 0, over15: w2.length ? w2.filter(w => w > 15).length / w2.length : 0,
    lenQ2: qArea / Math.max(600, end), staffHours: staffMin / 60,
    busy: C.map(c => c.busyTime / Math.max(1, c.close == null ? Math.max(c.lastEnd, 1) : c.close)),
  };
}

const T_CRIT_100 = 1.9842;
function manyDays(cfg, R = 100) {
  const days = Array.from({ length: R }, (_, k) => simulate(cfg, k + 1));
  const ci = key => {
    const xs = days.map(d => d[key]), m = xs.reduce((a, b) => a + b, 0) / R;
    const sd = Math.sqrt(xs.reduce((a, b) => a + (b - m) ** 2, 0) / (R - 1));
    return [m, (R === 100 ? T_CRIT_100 : 1.96) * sd / Math.sqrt(R)];
  };
  return { wait: ci("waitQ2"), over15: ci("over15"), staff: ci("staffHours"), end: ci("end"),
           days: days.map(d => d.waitQ2) };
}

const PRESETS = {
  Current: { label: "Current bank", table: 180, counters: [
    { name: "Counter 2", mean: 6.7, close: T_17, fails: true }, { name: "Counter 3", mean: 7.14, close: null, fails: false }] },
  I: { label: "I: tellers trained", table: 180, counters: [
    { name: "Counter 2", mean: 6.2, close: T_17, fails: true }, { name: "Counter 3", mean: 6.5, close: null, fails: false }] },
  II: { label: "II: add counter 1", table: 180, counters: [
    { name: "Counter 1", mean: 6.92, close: T_17, fails: false }, { name: "Counter 2", mean: 6.7, close: T_17, fails: true },
    { name: "Counter 3", mean: 7.14, close: null, fails: false }] },
  IIIa: { label: "III.a: add counter 1, no table", table: null, counters: [
    { name: "Counter 1", mean: 6.92, close: T_17, fails: false }, { name: "Counter 2", mean: 6.7, close: T_17, fails: true },
    { name: "Counter 3", mean: 7.14, close: null, fails: false }] },
  IIIb: { label: "III.b: counter 1 only to 13:00, no table", table: null, counters: [
    { name: "Counter 1", mean: 6.92, close: 225, fails: false }, { name: "Counter 2", mean: 6.7, close: T_17, fails: true },
    { name: "Counter 3", mean: 7.14, close: null, fails: false }] },
  IV: { label: "IV: III.a, every counter to 17:00", table: null, counters: [
    { name: "Counter 1", mean: 6.92, close: T_17, fails: false }, { name: "Counter 2", mean: 6.7, close: T_17, fails: true },
    { name: "Counter 3", mean: 7.14, close: null, fails: false }] },
};

if (typeof module !== "undefined") module.exports = { simulate, manyDays, PRESETS, T_STOP, T_17 };
