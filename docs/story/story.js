// The 3D story: an architect's section model of the bank, driven by scroll. Nothing is invented here: every figure is one
// customer of day.json (written by make_web_app.py from bank_sim.py), and the same scroll position always shows the same minute.
// The last step runs sim.js, the JavaScript port of the same simulator, so the visitor can change the bank and watch it.
import * as THREE from "./three.module.min.js";

const $ = id => document.getElementById(id);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ease = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const mix = (a, b, u) => a + (b - a) * u;
const clock = t => { const m = Math.round(t) + 555; return String(Math.floor(m / 60) % 24).padStart(2, "0") + ":" + String(m % 60).padStart(2, "0"); };
const still = matchMedia("(prefers-reduced-motion: reduce)");

// ---- the conductor: s = step number + how far through it ---------------------------------------------------------------
const chapters = [...document.querySelectorAll(".chapters section")];
const AT = Object.fromEntries(chapters.map((c, i) => [c.dataset.step, i]));   // AT.grow = number of the step "grow"
const LAB = AT.lab;
let tops = [], S = 0;
const measure = () => { tops = chapters.map(c => c.offsetTop); tops.push($("story").offsetHeight); };
function where(y = scrollY) {
  let i = 0;
  while (i < chapters.length - 1 && y >= tops[i + 1]) i++;
  return i + clamp((y - tops[i]) / (tops[i + 1] - tops[i]));
}
const yOf = s => { const i = Math.min(Math.floor(s), chapters.length - 1); return tops[i] + (s - i) * (tops[i + 1] - tops[i]); };
/** Value at s of a track [[s, value], ...]; `soft` eases in and out of every key. */
function track(keys, s, soft) {
  if (s <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) if (s < keys[i][0]) {
    const [a, u] = keys[i - 1], [b, v] = keys[i], w = soft ? ease((s - a) / (b - a)) : (s - a) / (b - a);
    return Array.isArray(u) ? u.map((x, k) => mix(x, v[k], w)) : mix(u, v, w);
  }
  return keys.at(-1)[1];
}
// Every step moves into its view, holds from IN to OUT while its minutes run, and leaves with the text.
const IN = 0.16, OUT = 0.72, STOP = 0.7;
const steps = table => Object.entries(table).flatMap(([k, [from, to = from]]) => [[AT[k] + (k === "intro" ? 0 : IN), from], [AT[k] + OUT, to]]).sort((a, b) => a[0] - b[0]);

const PEAK = 403.2, SECOND = 23;                                         // 15:58, the longest line; how far in front the other bank stands
const MINUTE = steps({ intro: [PEAK], ticket: [2, 42], table: [101.5, 107.3], line: [108, 145], broken: [147, 164], noon: [172, 206],
                       grow: [206, PEAK], third: [PEAK], why: [PEAK], close: [PEAK, 552] });

// camera: [x, y, z,  target x, y, z,  field of view,  shift right, shift down (parts of the screen)]
const WIDE = steps({
  intro: [[-13.6, 17, 28.5, 0, 0.4, 0, 31, 0.19, 0.02]],
  ticket: [[14, 9, 20, 4.4, 0.7, 2.2, 31, 0.17, 0.02], [12, 9.5, 21, 3.6, 0.7, 1.4, 31, 0.17, 0.02]],
  line: [[-3, 12, 22, 1.6, 0.9, -1, 31, 0.17, 0.02], [1, 12, 22, 1.8, 0.9, -1, 31, 0.17, 0.02]],
  table: [[-11, 10, 19, -4.4, 0.9, 0.4, 31, 0.17, 0.02], [-9, 10, 19, -4.2, 0.9, 0.4, 31, 0.17, 0.02]],
  broken: [[3, 11.5, 21, 2.2, 1.1, -1.4, 31, 0.17, 0.02], [6, 11, 20.5, 2.4, 1.1, -1.4, 31, 0.17, 0.02]],
  noon: [[-8, 14, 23, -0.4, 0.4, 0, 31, 0.17, 0.02], [-6, 14.5, 23.5, 0, 0.4, 0, 31, 0.17, 0.02]],
  grow: [[-3, 20, 31, 0, 0, 1.6, 31, 0.17, 0.01], [3, 19, 31.5, 0, 0, 1.6, 31, 0.17, 0.01]],
  third: [[-6, 50, 56, 0, 0, 15, 34, 0.17, 0], [-3, 49, 56, 0, 0, 15, 34, 0.17, 0]],
  why: [[-3, 32, SECOND + 21.5, 0, 0, SECOND + 1.6, 31, 0.17, 0.01], [3, 32, SECOND + 21.5, 0, 0, SECOND + 1.6, 31, 0.17, 0.01]],
  close: [[-3, 49, 56, 0, 0, 15, 34, 0.17, 0], [3, 49, 56, 0, 0, 15, 34, 0.17, 0]],
  days: [[0, 23, 14, 0, 1.5, -36, 34, 0.14, 0.06], [-1.5, 11.5, -1, 1, 2.4, -36, 36, 0.14, 0.04]],
  read: [[-2, 10, -4, 1, 2.6, -36, 35, 0.15, 0.06], [1, 9.5, -4, 1, 2.6, -36, 35, 0.15, 0.06]],
  test: [[1.5, 9.5, -2, 1, 2.6, -36, 36, 0.14, 0.05]],
  lab: [[-3, 23, SECOND + 34, 0, 0, SECOND + 1.6, 31, 0.18, 0.01]],
});
const TALL = steps({
  intro: [[-9, 17, 30, 0, 0, 0, 44, 0, 0.16]],
  ticket: [[9, 10, 22, 4.4, 0.6, 1.6, 40, 0, 0.1]],
  line: [[-1, 11, 22, 1, 1, -1.6, 40, 0, 0.1]],
  table: [[-8, 11, 22, -4.4, 0.8, 0, 40, 0, 0.08]],
  broken: [[3, 11, 21, 1.6, 1, -2, 40, 0, 0.1]],
  noon: [[-4, 18, 27, 0, 0, 0, 44, 0, 0.07]],
  grow: [[-1, 24, 31, 0, 0, 1.6, 44, 0, 0.05], [1, 24, 31, 0, 0, 1.6, 44, 0, 0.05]],
  third: [[-3, 47, 51, 0, 0, 13, 44, 0, 0.04]],
  why: [[0, 17, SECOND + 27, 0, 0.5, SECOND + 0.4, 42, 0, 0.07]],
  close: [[3, 47, 51, 0, 0, 13, 44, 0, 0.04]],
  days: [[0, 26, 14, 0, 1, -36, 48, 0, 0.08], [0, 18, 16, 0.2, 2, -36, 48, 0, 0.06]],
  read: [[0, 16, 16, 0.2, 2, -36, 48, 0, 0.06]],
  test: [[0, 16, 16, 0.2, 2, -36, 48, 0, 0.06]],
  lab: [[0, 24, SECOND + 33, 0, 0, SECOND + 1.6, 44, 0, 0.16]],
});

// ---- materials and small parts ---------------------------------------------------------------------------------------
const mat = (color, rough = 0.92) => new THREE.MeshStandardMaterial({ color, roughness: rough });
const M = { plaster: mat(0xfbfbfb), stone: mat(0xe4e6e8), ink: mat(0x222222, 0.75), mid: mat(0xc4c8cc), wood: mat(0xd9dbdd),
            blue: mat(0x4a6380, 0.7), red: mat(0xc92025, 0.7), white: mat(0xffffff, 0.6) };
const scene = new THREE.Scene();
const boxGeo = new THREE.BoxGeometry(1, 1, 1);
function box(parent, m, w, h, d, x, y, z) {                              // y is the underside
  const b = new THREE.Mesh(boxGeo, m);
  b.scale.set(w, h, d); b.position.set(x, y + h / 2, z);
  b.castShadow = b.receiveShadow = true;
  parent.add(b); return b;
}
function rod(parent, m, r, h, x, y, z, seg = 20) {
  const c = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, seg), m);
  c.position.set(x, y + h / 2, z); c.castShadow = c.receiveShadow = true;
  parent.add(c); return c;
}
/** A wall along x or z cut at height H, its cut face in black as in a section drawing. holes: [from, to, sill, head]. */
function wall(parent, axis, at, from, to, H, holes = []) {
  const T = 0.32, put = (a, b, y0, y1) => {
    if (b - a < 0.01 || y1 - y0 < 0.01) return;
    axis === "x" ? box(parent, M.plaster, b - a, y1 - y0, T, (a + b) / 2, y0, at) : box(parent, M.plaster, T, y1 - y0, b - a, at, y0, (a + b) / 2);
  }, cap = (a, b) => axis === "x" ? box(parent, M.ink, b - a, 0.05, T, (a + b) / 2, H, at) : box(parent, M.ink, T, 0.05, b - a, at, H, (a + b) / 2);
  let a = from;
  for (const [p, q, sill, head] of holes) {
    put(a, p, 0, H); put(p, q, 0, sill); put(p, q, head, H); cap(a, p);
    if (head < H) cap(p, q);
    if (sill > 0) {                                                      // a window: frame and one mullion
      const c = (p + q) / 2, h = head - sill;
      axis === "x" ? box(parent, M.mid, 0.06, h, 0.1, c, sill, at) : box(parent, M.mid, 0.1, h, 0.06, at, sill, c);
      axis === "x" ? box(parent, M.mid, q - p, 0.06, 0.1, c, sill + h / 2, at) : box(parent, M.mid, 0.1, 0.06, q - p, at, sill + h / 2, c);
    }
    a = q;
  }
  put(a, to, 0, H); cap(a, to);
}
const tiles = (() => {
  const c = document.createElement("canvas"); c.width = c.height = 128;
  const g = c.getContext("2d");
  g.fillStyle = "#eceeef"; g.fillRect(0, 0, 128, 128); g.strokeStyle = "#d3d6d9"; g.lineWidth = 2; g.strokeRect(0, 0, 128, 128);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(19 / 1.2, 12.6 / 1.2); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
})();
// one turned figure, like the people of an architecture model
const figure = new THREE.LatheGeometry([[0, 0], [0.24, 0], [0.25, 0.05], [0.2, 0.32], [0.17, 0.72], [0.2, 0.98], [0.17, 1.12], [0.08, 1.2],
  [0.075, 1.24], [0.13, 1.3], [0.155, 1.4], [0.13, 1.5], [0.07, 1.555], [0, 1.57]].map(p => new THREE.Vector2(...p)), 18);

// ---- one simulated day, from Python (day.json) or from sim.js ----------------------------------------------------------------
const BIN = 5, BINS = 120;                                               // the 3D graph: one bar every 5 minutes, to 19:15
/** Who waits for a counter at minute t, first in line first. A question stays at the table until 12:15. */
function lineAt(d, t) {
  const line = [];
  d.people.forEach((p, i) => { if (t >= p[0] && t < p[2] && !(d.table && p[1] === 3 && p[0] < 180 && t < 180)) line.push(i); });
  const P = d.people;
  return line.sort((a, b) => (P[b][1] === 2) - (P[a][1] === 2) || P[a][0] - P[b][0]);
}
function prepare(d, table) {
  d.table = table; d.bars = [];
  for (let k = 0; k < BINS; k++) {
    const t = k * BIN, l = lineAt(d, t);
    d.bars.push([l.length, l.reduce((a, i) => a + t - d.people[i][0], 0) / (l.length || 1)]);
  }
  d.top = Math.max(...d.bars.map(b => b[0]));
  return d;
}
/** The same kind of day, computed here by sim.js. */
function browserDay(cfg, seed) {
  const trace = [], people = [], day = simulate(cfg, seed, trace, people);
  people.sort((a, b) => a[0] - b[0]);
  return prepare({ people, end: day.end, line: trace.map(e => [e.t, e.q2, e.meanWait]),
                   states: trace.map(e => [e.t, e.counters.map(c => c[0]).join("") + (e.table ? e.table[0] : "")]) }, cfg.table != null);
}

// ---- number boards standing in the model -------------------------------------------------------------------------------------
class Board {
  constructor(parent, w, x, y, z) {
    this.c = document.createElement("canvas"); this.c.width = 320; this.c.height = 160;
    this.t = new THREE.CanvasTexture(this.c); this.t.colorSpace = THREE.SRGBColorSpace; this.t.anisotropy = 8;
    this.g = new THREE.Group(); this.g.position.set(x, y, z); parent.add(this.g);
    box(this.g, M.ink, w + 0.1, w / 2 + 0.1, 0.08, 0, -0.05, -0.06);
    const face = new THREE.Mesh(new THREE.PlaneGeometry(w, w / 2), new THREE.MeshBasicMaterial({ map: this.t }));
    face.position.set(0, w / 4, 0); this.g.add(face);
    for (const q of [-1, 1]) rod(this.g, M.ink, 0.035, y, q * w * 0.38, -y, -0.06, 8);
  }
  /** title, big number, small words after it; drawn again only when something changed. */
  show(title, big, small, bg = "#fff", fg = "#222") {
    const key = [title, big, small, bg].join("|");
    if (key === this.key) return;
    this.key = key;
    const g = this.c.getContext("2d");
    g.fillStyle = bg; g.fillRect(0, 0, 320, 160); g.fillStyle = fg;
    g.font = '600 36px "Source Sans", sans-serif'; g.fillText(title, 16, 42);
    g.font = '650 96px "Source Sans", sans-serif'; g.fillText(big, 14, 138);
    const x = 24 + g.measureText(big).width;
    g.font = '400 32px "Source Sans", sans-serif'; g.fillText(small, x, 136, 306 - x);
    this.t.needsUpdate = true;
  }
}
const LOOK = { b: ["serving", "#222222", "#fff"], i: ["free", "#ffffff", "#222"], d: ["broken", "#C92025", "#fff"], c: ["closed", "#C4C8CC", "#333"] };

// ---- the live graph in front of each bank: the length of the line, bar by bar ------------------------------------------------
const GZ = 8.7, GX = t => -9 + 18 * t / 600;
class Graph {
  constructor(parent, ghost) {
    const g = this.root = new THREE.Group(); g.position.z = GZ; parent.add(g);
    box(g, M.stone, 20.6, 0.35, 2.6, 0, -0.42, 0); box(g, M.white, 18.6, 0.07, 1.5, 0, -0.07, 0);
    box(g, M.ink, 18.1, 0.03, 0.05, 0.05, 0, 0.62); box(g, M.ink, 0.05, 2.9, 0.05, -9.08, 0, -0.55);
    for (let t = 45; t <= 600; t += 60) box(g, M.ink, 0.04, 0.03, 0.2, GX(t), 0, 0.72);
    for (const i of [1, 2, 3]) box(g, M.mid, 18.1, 0.025, 0.025, 0, i * 0.85, -0.55).castShadow = false;
    this.bars = new THREE.InstancedMesh(boxGeo, mat(0xffffff, 0.8), BINS); this.bars.castShadow = true; this.bars.frustumCulled = false; g.add(this.bars);
    for (let k = 0; k < BINS; k++) this.bars.setColorAt(k, GREY);
    if (ghost) { this.ghost = new THREE.InstancedMesh(boxGeo, M.line, BINS); this.ghost.frustumCulled = false; g.add(this.ghost); }
  }
  update(d, t, other) {
    const mul = Math.max(1, Math.ceil(Math.max(d.top, other ? other.top : 0) / 36)), unit = 0.085 / mul;
    this.mul = mul;
    for (let k = 0; k < BINS; k++) {
      const on = k * BIN <= t, [q, w] = d.bars[k], h = on ? q * unit : 0;
      dummy.position.set(GX(k * BIN + BIN / 2), h / 2, 0); dummy.scale.set(0.13, Math.max(h, 1e-4), on && q ? 0.9 : 1e-4); dummy.updateMatrix();
      this.bars.setMatrixAt(k, dummy.matrix); this.bars.setColorAt(k, warm(w));
      if (other) {
        const y1 = other.bars[k][0] * unit, y0 = k ? other.bars[k - 1][0] * unit : 0;
        dummy.position.y = (y0 + y1) / 2 + 0.03; dummy.position.z = 0.52; dummy.scale.set(on ? 0.152 : 1e-4, Math.abs(y1 - y0) + 0.05, on ? 0.1 : 1e-4); dummy.updateMatrix();
        this.ghost.setMatrixAt(k, dummy.matrix);
      }
    }
    this.bars.instanceMatrix.needsUpdate = this.bars.instanceColor.needsUpdate = true;
    if (other) this.ghost.instanceMatrix.needsUpdate = true;
  }
}

// ---- the hall ----------------------------------------------------------------------------------------------------------
const DESK_X = { 1: -4, 2: 0, 3: 4, 4: -7.75 }, DESK_Z = -4.3, CROWD = 330;
const ENTRANCE = [6.7, 7.4], EXIT = [-10.6, -2.5], TABLE = [-7.1, 2.3];
const slot = (k, n) => {                                                 // the line folds back every 10 places
  if (n > 60) { const lane = Math.floor(k / 20), i = k % 20; return [lane % 2 ? 4.05 - 0.43 * i : -4.05 + 0.43 * i, -1.35 + 0.62 * lane]; }      // too many for that: a dense crowd
  const lane = Math.floor(k / 10), i = k % 10;
  return [lane % 2 ? 4.05 - 0.9 * i : -4.05 + 0.9 * i, -1.35 + 1.15 * lane];
};
class Hall {
  constructor(z0, ghost) {
    this.root = new THREE.Group(); this.root.position.z = z0; scene.add(this.root);
    const g = this.shell = new THREE.Group(); this.root.add(g);
    box(this.root, M.stone, 20.6, 0.35, 14.2, 0, -0.42, -0.1);
    const floor = box(this.root, new THREE.MeshStandardMaterial({ map: tiles, roughness: 0.9 }), 19.2, 0.07, 12.8, 0, -0.07, -0.1);
    floor.castShadow = false;
    wall(g, "x", -6.5, -9.6, 9.6, 3.3, [[-8.4, -6.4, 1, 2.6], [6.4, 8.4, 1, 2.6]]);
    wall(g, "z", -9.6, -6.5, 6.3, 3.3, [[-3.3, -1.7, 0, 2.5], [0.4, 2.2, 1, 2.6], [3.2, 5, 1, 2.6]]);
    wall(g, "z", 9.6, -6.5, 6.3, 3.3, [[-4.6, -2.8, 1, 2.6], [-1.6, 0.2, 1, 2.6], [1.4, 3.2, 1, 2.6]]);
    wall(g, "x", 6.3, -9.6, 9.6, 0.9, [[5.5, 7.9, 0, 0.9]]);
    for (const x of [-6.1, 6.1]) { rod(g, M.plaster, 0.24, 3.3, x, 0, -1.6, 32); rod(g, M.ink, 0.24, 0.05, x, 3.3, -1.6, 32); }
    for (const z of [-3.7, 2.9]) {                                       // benches under the windows
      box(g, M.wood, 0.55, 0.09, 1.9, 9, 0.42, z); box(g, M.mid, 0.45, 0.42, 0.08, 9, 0, z - 0.75); box(g, M.mid, 0.45, 0.42, 0.08, 9, 0, z + 0.75);
    }
    box(g, M.mid, 0.6, 1.15, 0.5, 6.7, 0, 3.4); box(g, M.ink, 0.44, 0.32, 0.04, 6.7, 0.72, 3.66); box(g, M.white, 0.2, 0.12, 0.1, 6.7, 0.5, 3.67);   // tickets
    [[-4.6, 3.55, -0.78], [-3.55, 4.6, 0.37], [-4.6, 3.55, 1.52]].forEach(([a, b, z]) => {       // posts and ropes
      const n = 4; let prev;
      for (let i = 0; i <= n; i++) {
        const x = mix(a, b, i / n); rod(g, M.ink, 0.035, 0.85, x, 0, z, 10); rod(g, M.ink, 0.14, 0.03, x, 0, z, 18);
        if (prev !== undefined) {
          const curve = new THREE.QuadraticBezierCurve3(new THREE.Vector3(prev, 0.8, z), new THREE.Vector3((prev + x) / 2, 0.58, z), new THREE.Vector3(x, 0.8, z));
          const r = new THREE.Mesh(new THREE.TubeGeometry(curve, 10, 0.022, 6), M.ink); r.castShadow = true; g.add(r);
        }
        prev = x;
      }
    });
    // the wall clock shows the simulated minute
    const face = rod(g, M.white, 0.72, 0.08, 0, 0, 0, 48); face.rotation.x = Math.PI / 2; face.position.set(2, 2.45, -6.28);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.72, 0.05, 10, 60), M.ink); ring.position.set(2, 2.45, -6.24); g.add(ring);
    for (let i = 0; i < 12; i++) {
      const a = i * Math.PI / 6, m = new THREE.Mesh(boxGeo, M.ink);
      m.scale.set(0.035, i % 3 ? 0.08 : 0.15, 0.02); m.position.set(2 + Math.sin(a) * 0.58, 2.45 + Math.cos(a) * 0.58, -6.22); m.rotation.z = -a; g.add(m);
    }
    const hand = (l, w) => { const p = new THREE.Group(), m = new THREE.Mesh(boxGeo, M.ink); m.scale.set(w, l, 0.03); m.position.y = l * 0.42; p.add(m); p.position.set(2, 2.45, -6.19); g.add(p); return p; };
    this.hours = hand(0.4, 0.07); this.minutes = hand(0.56, 0.045);

    this.desks = {};
    for (const n of [1, 2, 3, 4]) {
      const d = new THREE.Group(), body = n === 1 || n === 4 ? M.blue : M.plaster; d.position.set(DESK_X[n], 0, DESK_Z); this.root.add(d);
      box(d, body, 2.5, 0.98, 0.72, 0, 0, 0); box(d, M.ink, 2.66, 0.07, 0.9, 0, 0.98, 0.02);
      box(d, M.mid, 0.5, 0.34, 0.05, -0.8, 1.13, -0.12); box(d, M.mid, 0.08, 0.1, 0.08, -0.8, 1.04, -0.12);
      const teller = new THREE.Mesh(figure, M.ink); teller.position.set(0, 0.06, -0.95); teller.castShadow = true; d.add(teller);
      this.desks[n] = { d, teller, board: new Board(d, 2.2, 0, 2.05, -0.4) };
    }
    this.empty = new THREE.Group(); g.add(this.empty);                   // the empty place of the third counter, dashed
    for (let x = -5.3; x < -2.7; x += 0.4) for (const z of [-0.45, 0.45]) box(this.empty, M.mid, 0.22, 0.012, 0.05, x + 0.1, 0, DESK_Z + z).castShadow = false;
    for (const x of [-5.3, -2.62]) for (const z of [-0.28, 0.05, 0.36]) box(this.empty, M.mid, 0.05, 0.012, 0.2, x, 0, DESK_Z + z - 0.03).castShadow = false;

    const q = this.tableSet = new THREE.Group(); q.position.set(TABLE[0], 0, TABLE[1]); g.add(q);
    rod(q, M.white, 0.85, 0.07, 0, 0.72, 0, 40); rod(q, M.mid, 0.07, 0.72, 0, 0, 0); rod(q, M.mid, 0.4, 0.04, 0, 0, 0, 32);
    this.clerk = new THREE.Mesh(figure, M.ink); this.clerk.position.set(0, 0, -1.25); this.clerk.castShadow = true; q.add(this.clerk);
    this.tableBoard = new Board(q, 1.9, 0, 2, -1.7);
    this.lineBoard = new Board(g, 2.4, 7.7, 1.25, 0.2);

    this.crowd = new THREE.InstancedMesh(figure, mat(0xffffff, 0.8), CROWD);
    this.crowd.castShadow = this.crowd.receiveShadow = true; this.crowd.frustumCulled = false; this.root.add(this.crowd);
    this.now = Array.from({ length: CROWD }, () => [...ENTRANCE, 0]);    // x, z, size as drawn
    for (let i = 0; i < CROWD; i++) this.crowd.setColorAt(i, GREY);
    this.graph = new Graph(this.root, ghost);
  }
  /** Another bank or another day in the same hall. */
  set(data, counters) {
    this.data = data; this.counters = counters;
    this.crowd.count = Math.min(CROWD, data.people.length);
    this.tableSet.visible = data.table; this.empty.visible = !counters.includes(1);
    for (const n in this.desks) this.desks[n].d.visible = counters.includes(+n);
  }
  /** Where everybody is at minute t, then one step of `k` towards it (k = 1 jumps). Returns how far the crowd still has to walk. */
  update(t, k, open, other) {
    const d = this.data, P = d.people, line = lineAt(d, t), rank = new Map(line.map((i, r) => [i, slot(r, line.length)])), called = {};
    let far = 0, asks = 0;
    for (let i = 0; i < this.crowd.count; i++) {
      const p = P[i], c = this.now[i]; let to;
      if (t >= p[2]) called[p[3]] = (called[p[3]] ?? 0) + 1;
      if (t < p[0]) to = [...ENTRANCE, 0];
      else if (t < p[2]) to = rank.has(i) ? [...rank.get(i), 1] : [TABLE[0] + 1.5 + 0.8 * asks++, TABLE[1] + 2, 1];
      else if (t < p[4]) to = p[3] < 0 ? [TABLE[0], TABLE[1] + 1.25, 1] : [DESK_X[this.counters[p[3]]], DESK_Z + 1.1, 1];
      else to = [...EXIT, t < p[4] + 2.5 ? 1 : 0];
      if (c[2] < 0.02 && to[2]) { c[0] = t < p[2] ? ENTRANCE[0] : to[0]; c[1] = t < p[2] ? ENTRANCE[1] : to[1]; }
      const grow = to[2] * open, step = Math.hypot(to[0] - c[0], to[1] - c[1]);
      far = Math.max(far, c[2] > 0.02 || grow ? step : 0, Math.abs(grow - c[2]));
      c[0] += (to[0] - c[0]) * k; c[1] += (to[1] - c[1]) * k; c[2] += (grow - c[2]) * k;
      dummy.position.set(c[0], 0, c[1]); dummy.scale.setScalar(Math.max(c[2], 1e-4)); dummy.updateMatrix();
      this.crowd.setMatrixAt(i, dummy.matrix);
      this.crowd.setColorAt(i, warm(Math.min(t, p[2]) - p[0]));
    }
    this.crowd.instanceMatrix.needsUpdate = this.crowd.instanceColor.needsUpdate = true;

    const state = at(d.states, t)?.[1] ?? "iiiii", over = t >= d.end;
    this.counters.forEach((n, i) => {
      const s = over ? "c" : state[i], [word, bg, fg] = LOOK[s], desk = this.desks[n];
      desk.board.show(`Counter ${n}  ${word}`, called[i] ?? 0, "called", bg, fg);
      desk.teller.visible = s === "b" || s === "i";
    });
    if (d.table) {
      const s = t >= 180 ? "c" : state[this.counters.length] ?? "i", [word, bg, fg] = LOOK[s];
      this.tableBoard.show(`Table  ${word}`, called[-1] ?? 0, "called", bg, fg); this.clerk.visible = t < 180;
    }
    this.waits = line.length ? Math.max(...line.map(i => t - P[i][0])) : 0;
    this.lineBoard.show("Waiting line", line.length, line.length ? `longest ${Math.round(this.waits)} min` : "waiting");
    this.graph.update(d, open ? t : -1, other);
    this.minutes.rotation.z = -((t + 15) / 60) * 2 * Math.PI; this.hours.rotation.z = -((t + 555) / 720) * 2 * Math.PI;
    return far;
  }
}
const dummy = new THREE.Object3D(), tone = new THREE.Color(), GREY = new THREE.Color(0x8c8c8c), RED = new THREE.Color(0xc92025);
M.line = new THREE.MeshBasicMaterial({ color: 0x222222 });
const warm = wait => tone.copy(GREY).lerp(RED, clamp(wait / 60));
/** Last row of a time table [[t, ...], ...] that has happened by minute t. */
function at(rows, t) {
  let a = 0, b = rows.length;
  while (a < b) { const m = (a + b) >> 1; rows[m][0] <= t ? a = m + 1 : b = m; }
  return rows[a - 1];
}

// ---- the 100 days: a histogram of blocks, ten days to a layer ------------------------------------------------------------
const H = { x: -10, bin: 1.5, u: 0.6, front: -34, back: -39.2 };
const X = wait => H.x + (wait / 10) * H.bin;
class Days {
  constructor(banks) {
    const n = banks.reduce((a, b) => a + b.days.length, 0);
    this.root = new THREE.Group(); scene.add(this.root);
    this.mesh = new THREE.InstancedMesh(boxGeo, mat(0xffffff, 0.85), n);
    this.mesh.castShadow = this.mesh.receiveShadow = true; this.mesh.frustumCulled = false; this.root.add(this.mesh);
    this.items = [];
    banks.forEach((b, k) => {
      const count = {}, z = k ? H.back : H.front;
      b.days.forEach((w, day) => {
        const bin = Math.floor(w / 10), c = count[bin] = (count[bin] ?? -1) + 1, in10 = c % 10;
        this.items.push({ from: [0, 2, k ? SECOND : 0], day, wait: w,
          to: [X(bin * 10) + H.bin / 2 + (in10 % 2 - 0.5) * H.u, (Math.floor(c / 10) + 0.5) * H.u, z + 1.2 - Math.floor(in10 / 2) * H.u] });
      });
      box(this.root, M.stone, 14 * H.bin + 0.5, 0.2, 3.5, H.x + 7 * H.bin, -0.2, z);
      box(this.root, M.ink, 14 * H.bin, 0.03, 0.05, H.x + 7 * H.bin, 0, z + 1.68);
      for (let m = 0; m <= 140; m += 20) box(this.root, M.ink, 0.04, 0.03, 0.25, X(m), 0, z + 1.8);
    });
    const zb = H.back - 1.75;                                            // count axis, standing behind the back row
    box(this.root, M.ink, 0.05, 6.1, 0.05, H.x - 0.1, 0, zb);
    for (const d of [30, 60, 90]) box(this.root, M.mid, 14 * H.bin, 0.025, 0.025, H.x + 7 * H.bin, d / 10 * H.u, zb).castShadow = false;
    const zm = this.zm = (H.front + H.back) / 2;                         // the two means and the distance between them
    this.marks = new THREE.Group(); this.root.add(this.marks);
    for (const b of banks) box(this.marks, M.ink, 0.07, 7, 0.07, X(b.mean), 0, zm);
    this.gap = box(this.marks, M.red, 1, 0.07, 0.07, 0, 6.85, zm); this.a = X(banks[1].mean); this.b = X(banks[0].mean);
    this.mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    this.items.forEach((d, i) => this.mesh.setColorAt(i, warm(d.wait)));
  }
  update(s) {
    this.root.visible = s > AT.days - 0.1 && s < LAB + 0.1;
    if (!this.root.visible) return;
    this.items.forEach((d, i) => {
      const u = clamp((s - AT.days - 0.08 - d.day * 0.0042) / 0.2), v = ease(u);
      dummy.position.set(mix(d.from[0], d.to[0], v), mix(d.from[1], d.to[1], v) + 9 * Math.sin(Math.PI * u) * (1 - u * 0.4), mix(d.from[2], d.to[2], v));
      dummy.rotation.set(0, (1 - v) * 2.5, 0); dummy.scale.setScalar(Math.max(1e-4, (H.u - 0.05) * clamp(u * 6)));
      dummy.updateMatrix(); this.mesh.setMatrixAt(i, dummy.matrix);
    });
    dummy.rotation.set(0, 0, 0); this.mesh.instanceMatrix.needsUpdate = true;
    const g = ease((s - AT.test - 0.05) / 0.15), h = ease((s - AT.test - 0.22) / 0.2);
    this.marks.visible = g > 0.01; this.marks.scale.y = Math.max(g, 0.01);
    this.gap.visible = h > 0.01; this.gap.scale.x = Math.max(0.01, (this.b - this.a) * h); this.gap.position.x = this.b - (this.b - this.a) * h / 2;
  }
}

// ---- names in the model, drawn as page text over it ------------------------------------------------------------------------
const labels = [];
const during = (a, b) => s => clamp(Math.min(s - a, b - s) / 0.05);
function label(text, pos, when, cls = "", anchor = -50) {
  const e = document.createElement("span"); e.className = cls; e.innerHTML = text; $("labels").append(e);
  const l = { e, p: new THREE.Vector3(...pos), when, anchor }; labels.push(l);
  return l;
}
const v3 = new THREE.Vector3();
function placeLabels(s, w, h) {
  for (const l of labels) {
    v3.copy(l.p).project(camera);
    const o = v3.z < 1 ? l.when(s) : 0;
    l.e.style.opacity = o;
    if (!o) continue;
    if (l.wide !== w + l.e.textContent) { l.size = l.e.offsetWidth; l.wide = w + l.e.textContent; }      // measured once per window width
    const back = -l.anchor / 100 * l.size, x = clamp((v3.x + 1) / 2 * w, 6 + back, w - 6 - l.size + back);      // never past the edge
    l.e.style.transform = `translate(${x.toFixed(1)}px, ${((1 - v3.y) / 2 * h).toFixed(1)}px) translate(${l.anchor}%, -50%)`;
  }
}
// each text belongs to its own step: it fades in as it arrives at its place and out as it is pushed away
const texts = [...document.querySelectorAll(".copy")];
function copies() {
  for (const c of texts) {
    const rest = parseFloat(getComputedStyle(c).top), r = c.getBoundingClientRect(), o = clamp(1 - (r.top - rest) / (HH * 0.2)) * clamp(1 - (rest - r.top) / (HH * 0.06));
    c.style.opacity = o; c.style.visibility = o ? "visible" : "hidden";
  }
}

// ---- the numbers on the left ---------------------------------------------------------------------------------------------------
function hud(s, t, banks) {
  const lab = s > LAB + 0.05, on = (s > AT.ticket - 0.05 && s < AT.close + 0.85) || lab, both = s > AT.third + 0.12;
  $("hud").style.opacity = on ? 1 : 0; $("hud").classList.toggle("own", lab); $("ramp").style.opacity = s > AT.ticket - 0.05 && !lab ? 1 : 0;
  if (!on) return;
  $("clock").textContent = clock(t); $("row1").style.visibility = both ? "visible" : "hidden";
  $("name1").textContent = lab ? "Your bank" : "Third counter";
  banks.forEach((b, k) => {
    const r = at(b.line, t) ?? [0, 0, 0];
    $("q" + k).textContent = r[1]; $("n" + k).textContent = b.people.filter(p => p[2] <= t).length; $("w" + k).textContent = r[2].toFixed(1) + " min";
  });
}

// ---- the last step: the visitor's own bank, simulated here --------------------------------------------------------------------
const lab = { t: 100, seed: 1, playing: true, banks: null };
const WHICH = { 1: [2], 2: [2, 3], 3: [1, 2, 3], 4: [1, 2, 3, 4] };
function labRun() {
  const n = +$("cN").value, mean = +$("cM").value, scale = 1 + $("cS").value / 100;
  $("oN").textContent = n; $("oM").textContent = mean.toFixed(1); $("oS").textContent = (scale >= 1 ? "+" : "−") + Math.abs(Math.round(scale * 100 - 100)) + "%";
  const counters = WHICH[n], today = { ...PRESETS.Current, scale };
  const cfg = { scale, table: $("cI").checked ? 180 : null, counters: counters.map((c, i) => ({
    name: `Counter ${c}`, mean, close: i === n - 1 ? null : T_17, fails: c === 2 && $("cB").checked })) };
  lab.banks = [browserDay(today, lab.seed), browserDay(cfg, lab.seed)]; lab.counters = counters;
  halls[1].set(lab.banks[1], counters); lab.shown = true; dirty = true;
  const a = manyDays(today).wait, b = manyDays(cfg).wait, f = w => `<b>${w[0].toFixed(1)} ± ${w[1].toFixed(1)} min</b>`;
  $("result").innerHTML = `Mean wait over 100 days: your bank ${f(b)}, today's bank ${f(a)}.`;
}
for (const id of ["cN", "cM", "cS", "cB", "cI"]) $(id).addEventListener("input", labRun);
$("other").addEventListener("click", () => { lab.seed++; labRun(); });
const setPlaying = p => { lab.playing = p; $("run").textContent = p ? "Pause" : "Play the day"; dirty = true; };
$("run").addEventListener("click", () => { if (!lab.playing && lab.t >= 600) lab.t = 0; setPlaying(!lab.playing); });
$("cT").addEventListener("input", () => { setPlaying(false); lab.t = +$("cT").value; });

// ---- start -----------------------------------------------------------------------------------------------------------------------
const frame = document.querySelector("#app iframe");
const loadApp = () => { if (!frame.src) frame.src = frame.dataset.src; };      // Python loads while the visitor reads
addEventListener("scroll", () => {                                              // the wheel enters the app only once it fills the screen
  frame.style.pointerEvents = $("app").getBoundingClientRect().top > 2 ? "none" : "auto";
}, { passive: true });
new IntersectionObserver(e => e[0].isIntersecting && loadApp(), { rootMargin: "200%" }).observe($("app"));

let renderer, camera, sun, halls, days, world;
try {
  world = await (await fetch(new URL("day.json", import.meta.url))).json();
  renderer = new THREE.WebGLRenderer({ canvas: $("world"), antialias: true, alpha: true });
} catch (e) { document.body.classList.add("flat"); loadApp(); throw e; }      // the text and the app work without the model
await Promise.all(["400", "600", "650"].map(w => document.fonts.load(`${w} 40px "Source Sans"`))).catch(() => {});      // the boards are painted once
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
camera = new THREE.PerspectiveCamera(35, 1, 0.5, 200);
scene.add(new THREE.HemisphereLight(0xffffff, 0xd4d8dc, 1.5));
sun = new THREE.DirectionalLight(0xffffff, 2.3); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.03;
scene.add(sun, sun.target);
const ground = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), new THREE.ShadowMaterial({ opacity: 0.16 }));
ground.rotation.x = -Math.PI / 2; ground.position.y = -0.43; ground.receiveShadow = true; scene.add(ground);
prepare(world.banks[0], true); prepare(world.banks[1], false);
halls = [new Hall(0, false), new Hall(SECOND, true)];
halls[0].set(world.banks[0], [2, 3]); halls[1].set(world.banks[1], [1, 2, 3]);
days = new Days(world.banks);

const [a, b] = world.banks, num = b => `${b.mean.toFixed(1)} ± ${(Math.round(b.half * 10 - 0.001) / 10).toFixed(1)} min`;
label("Ticket machine", [6.7, 1.75, 3.4], during(AT.ticket + 0.05, AT.ticket + 0.85)); label("Entrance", [6.7, 1.2, 6.4], during(AT.ticket + 0.05, AT.ticket + 0.85));
label("Prime customers stand first", [-4.4, 1.95, -1.35], during(AT.line + 0.4, AT.line + 0.85));
label("Information table", [-7.1, 0.35, 4.9], during(AT.table + 0.05, AT.table + 0.85));
label("Place for a third counter", [-4, 0.15, DESK_Z], during(AT.line + 0.05, AT.line + 0.4), "soft");
const twoBanks = during(AT.third + 0.12, AT.close + 0.85);
label("Today's bank", [-10.6, 2.2, -3], s => twoBanks(s) * (1 - during(AT.why, AT.why + 0.95)(s)), "strong", -100); label("Third counter,<br>no table", [-10.6, 2.2, SECOND - 3], twoBanks, "strong", -100);
[0, 1].forEach(k => {                                                    // the axes of the live graphs
  const z = k * SECOND + GZ, on = k ? s => Math.max(during(AT.third + 0.12, AT.close + 0.85)(s), during(LAB + 0.2, LAB + 2)(s))
                                    : s => during(AT.grow - 0.05, AT.close + 0.85)(s) * (1 - during(AT.why, AT.why + 0.95)(s));
  const time = k ? on : s => Math.min(on(s), 1 - during(AT.third + 0.1, LAB)(s));      // two banks share the time axis in front
  for (let m = 45; m <= 600; m += 120) label(clock(m), [GX(m), -0.1, z + 1.35], time);
  label("Time of day (h:min)", [0, -0.1, z + 2.5], time);
  halls[k].ticks = [0, 1, 2, 3].map(i => label(10 * i, [-9.35, i * 0.85, z - 0.55], on, "", -100));
  label("Customers<br>waiting", [-10.5, 1.3, z - 0.55], on, "", -100);
});
label("black line: today's bank", [9.2, 1.3, SECOND + GZ], s => Math.max(during(AT.third + 0.2, AT.close + 0.85)(s), during(LAB + 0.2, LAB + 2)(s)), "soft", -100);
const chart = during(AT.days + 0.3, LAB + 0.05), means = during(AT.test + 0.1, LAB + 0.05);
for (let m = 0; m <= 140; m += 20) label(m, [X(m), -0.1, H.front + 2.35], chart);
label("Mean wait of the day (min)", [X(70), -0.1, H.front + 3.7], chart);
for (const d of [0, 30, 60, 90]) label(d, [H.x - 0.6, d / 10 * H.u, H.back - 1.75], chart, "", -100);
label("Number<br>of days", [H.x - 1.5, 2.7, H.back - 1.75], chart, "", -100);
label("Today's bank", [X(121), 0.7, H.front + 0.6], chart, "strong", -100); label("Third counter, no table", [X(140), 1.1, H.back + 0.5], chart, "strong", -100);
const under = b => b.days.filter(w => w < 10).length, reading = during(AT.read + 0.1, AT.read + 0.9);
label(`${under(b)} days under 10 min`, [X(17), 5.2, H.back + 1], reading, "strong", 0); label(`${under(a)} days under 10 min`, [X(3), 1.7, H.front + 1.6], reading, "strong", -100);
label(`mean ${num(a)}`, [X(a.mean) + 0.3, 6.2, days.zm], means, "", 0); label(`mean ${num(b)}`, [X(b.mean) - 0.3, 6.6, days.zm], means, "wide", -100);
label(`${num({ mean: world.test.saved, half: world.test.half })} saved`, [(X(a.mean) + X(b.mean)) / 2, 7.5, days.zm], during(AT.test + 0.3, LAB + 0.05), "strong");

let W = 0, HH = 0, tall = false, last = 0, dirty = true, frames = 0, slow = 0, dpr = Math.min(devicePixelRatio, 2);
function resize() {
  measure(); W = $("world").clientWidth; HH = $("world").clientHeight; tall = W / HH < 0.9;
  renderer.setPixelRatio(dpr); renderer.setSize(W, HH, false); dirty = true;
}
addEventListener("resize", resize); document.fonts.ready.then(resize); resize(); S = where();

function draw(k) {
  const s = S, inLab = s > LAB - 0.1, t = inLab ? lab.t : track(MINUTE, s), T3 = AT.third;
  if (inLab && !lab.shown) labRun();
  if (!inLab && lab.shown) { halls[1].set(world.banks[1], [1, 2, 3]); lab.shown = false; }
  const c = track(tall ? TALL : WIDE, s, true);
  const near = tall ? Math.max(1, 0.62 * HH / W) : Math.max(1, 1.78 * HH / W);      // narrow windows step back instead of cropping
  camera.position.set(mix(c[3], c[0], near), mix(c[4], c[1], near), mix(c[5], c[2], near)); camera.fov = c[6]; camera.aspect = W / HH;
  camera.setViewOffset(W, HH, -c[7] * W, -c[8] * HH, W, HH); camera.lookAt(c[3], c[4], c[5]); camera.updateMatrixWorld();
  const [one, two] = halls, rise = ease((s - T3 + 0.12) / 0.2);                // the other bank is put up in front of the first
  const gone = AT.days + (tall ? 0.08 : 0.5);
  one.root.visible = s < gone && !(s > AT.why + IN && s < AT.why + OUT);      // out of the picture during "why"
  $("world").classList.toggle("whole", s > AT.days + 0.05 && s < LAB); two.root.visible = inLab || (rise > 0.001 && s < gone);
  two.root.position.y = -0.4 * (1 - rise); two.shell.scale.y = Math.max(0.001, ease((s - T3 + 0.08) / 0.2));
  two.graph.root.visible = s > T3 + 0.1;
  for (const n of [1, 2, 3, 4]) {
    const u = inLab ? 1 : ease((s - T3 - 0.02 - 0.06 * (3 - n)) / 0.14), d = two.desks[n].d; d.scale.setScalar(Math.max(u, 0.001)); d.position.y = n === 1 ? 5 * (1 - u) : 0;
  }
  const banks = inLab ? lab.banks : world.banks;
  let far = one.root.visible ? one.update(t, k, 1) : 0;
  if (two.root.visible) far = Math.max(far, two.update(t, k, inLab || s > T3 + 0.2 ? 1 : 0, banks[0]));
  for (const h of halls) h.ticks.forEach((l, i) => { const x = String(10 * i * (h.graph.mul ?? 1)); if (l.e.textContent !== x) l.e.textContent = x; });
  days.update(s);
  if (inLab) { $("cT").value = t; $("oT").textContent = clock(t); }
  const hist = s > LAB - 0.1 ? 1 - ease((s - LAB + 0.1) / 0.2) : ease((s - AT.days) / 0.3), hour = (t - 280) / 280, wide = s > T3 - 0.15;     // the sun crosses the day
  const home = inLab ? SECOND + 1 : wide ? 13 : 1;
  sun.target.position.set(0, 0, mix(home, -36, hist));
  sun.position.set(mix(-14 * clamp(hour, -1, 1), -9, hist), 22, sun.target.position.z + mix(12 - 3 * Math.abs(clamp(hour, -1, 1)), 13, hist));
  const r = wide && !inLab ? 28 : 15, q = sun.shadow.camera;
  if (q.right !== r) { q.left = -r; q.right = r; q.top = r; q.bottom = -r; q.near = 1; q.far = 70; q.updateProjectionMatrix(); }
  renderer.render(scene, camera);
  placeLabels(s, W, HH); hud(s, t, banks); copies();
  return far;
}

// Play scrolls by itself; the right arrow (or a presentation clicker) plays one step; any touch of the wheel stops it.
let auto = null;
const stops = () => chapters.map((_, i) => i + (i ? STOP : 0));
function play(to, speed = 0.2) { auto = { to, y: scrollY, speed }; $("play").textContent = "Pause"; }
function halt() { auto = null; $("play").textContent = "Play the story"; }
$("play").addEventListener("click", () => auto ? halt() : play(yOf(S > LAB + 0.3 ? 0 : LAB + 0.4)));
for (const e of ["wheel", "touchmove", "pointerdown"]) addEventListener(e, ev => { if (auto && ev.target !== $("play")) halt(); }, { passive: true });
addEventListener("pointerup", e => { if (e.target.matches?.("input")) e.target.blur(); });      // after a drag the arrow keys belong to the story again
addEventListener("keydown", e => {
  if (e.target.matches("input") || e.altKey || e.ctrlKey || e.metaKey) return;
  const s = where(), fwd = e.key === "ArrowRight" || e.key === "PageDown", back = e.key === "ArrowLeft" || e.key === "PageUp";
  if (!fwd && !back) { if (auto && /Arrow|Home|End|^ $/.test(e.key)) halt(); return; }
  const now = auto ? where(auto.to) : s, next = fwd ? stops().find(x => x > now + 0.03) : stops().reverse().find(x => x < now - 0.03);
  e.preventDefault();
  if (next === undefined) { halt(); if (fwd) $("app").scrollIntoView({ behavior: "smooth" }); return; }
  fwd ? play(yOf(next), 0.55) : (halt(), scrollTo({ top: yOf(next), behavior: "smooth" }));
});

function loop(now) {
  requestAnimationFrame(loop);
  const real = Math.min((now - last) / 1000, 0.5), dt = Math.min(real, 1 / 20); last = now;      // Play keeps its pace on a slow computer
  if (document.hidden || $("app").getBoundingClientRect().top <= 0) { if (auto) halt(); return; }      // the app covers the model: leave it the processor
  if (auto) {
    auto.y += Math.sign(auto.to - auto.y) * Math.min(Math.abs(auto.to - auto.y), auto.speed * HH * real * (auto.to < auto.y ? 20 : 1));
    scrollTo(0, auto.y); if (Math.abs(auto.to - auto.y) < 1) halt();
  }
  const goal = where(), jump = still.matches || Math.abs(goal - S) > 2.5, before = S;
  S = jump ? goal : S + (goal - S) * (1 - Math.exp(-6 * dt));
  if (Math.abs(goal - S) < 1e-4) S = goal;
  const running = S > LAB + 0.12 && lab.playing;
  if (running) { lab.t = Math.min(600, lab.t + real * 14); if (lab.t >= 600) setPlaying(false); }      // a day in about 40 seconds
  if (S === before && !dirty && !running) return;
  dirty = false;
  if (draw(jump || frames < 2 ? 1 : 1 - Math.exp(-6.5 * dt)) > 0.01) dirty = true;
  if (++frames > 20 && dt > 1 / 28) slow++; else slow = Math.max(0, slow - 1);
  if (slow > 25 && dpr > 1) { dpr = Math.max(1, dpr - 0.5); slow = 0; resize(); }      // weak graphics card: fewer pixels
}
requestAnimationFrame(loop);
$("world").addEventListener("webglcontextrestored", () => dirty = true);
document.documentElement.dataset.ready = "1";
setTimeout(loadApp, 2500);
window.story = { AT, yOf, lab, stats: () => renderer.info.render };
