// The 3D story: an architect's section model of the bank, driven by scroll. Nothing is invented here: every figure is one
// customer of day.json (written by make_web_app.py from bank_sim.py), and the same scroll position always shows the same minute.
import * as THREE from "./three.module.min.js";

const $ = id => document.getElementById(id);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ease = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const mix = (a, b, u) => a + (b - a) * u;
const clock = t => { const m = Math.round(t) + 555; return String(Math.floor(m / 60)).padStart(2, "0") + ":" + String(m % 60).padStart(2, "0"); };
const still = matchMedia("(prefers-reduced-motion: reduce)");

// ---- the conductor: s = chapter number + how far through it ----------------------------------------------------------
const chapters = [...document.querySelectorAll(".chapters section")];
let tops = [], S = 0;
const measure = () => { tops = chapters.map(c => c.offsetTop); tops.push($("story").offsetHeight); };
function where() {
  const y = scrollY;
  let i = 0;
  while (i < chapters.length - 1 && y >= tops[i + 1]) i++;
  return i + clamp((y - tops[i]) / (tops[i + 1] - tops[i]));
}
/** Value at s of a track [[s, value], ...]; `soft` eases in and out of every key. */
function track(keys, s, soft) {
  if (s <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) if (s < keys[i][0]) {
    const [a, u] = keys[i - 1], [b, v] = keys[i], w = soft ? ease((s - a) / (b - a)) : (s - a) / (b - a);
    return Array.isArray(u) ? u.map((x, k) => mix(x, v[k], w)) : mix(u, v, w);
  }
  return keys.at(-1)[1];
}
const PEAK = 403.2;                                                     // 15:58, the longest line of the day
const MINUTE = [[0.35, PEAK], [0.95, 40], [2, 125], [2.85, PEAK], [4.1, PEAK], [4.9, 552]];

// camera: [x, y, z,  target x, y, z,  field of view,  shift right, shift down (parts of the screen)]
const WIDE = [
  [0, [-13.6, 16.5, 27.5, 0, 0.4, 0, 31, 0.17, 0.02]],
  [0.35, [-13.6, 16.5, 27.5, 0, 0.4, 0, 31, 0.17, 0.02]],
  [1.05, [12, 12, 25.5, 0, 0.6, 0, 31, 0.17, 0.02]],
  [1.8, [-9, 12.8, 26.5, 0, 0.6, 0, 31, 0.17, 0.02]],
  [2.25, [-3, 21, 28, 0, 0, 0, 31, 0.17, 0.02]],
  [2.95, [2, 20.5, 28.5, 0, 0, 0, 31, 0.17, 0.02]],
  [3.5, [-7, 37, 43, 0, 0, 8.6, 33, 0.17, 0.0]],
  [4.9, [-3, 38, 43, 0, 0, 8.6, 33, 0.17, 0.0]],
  [5.35, [0, 21, 12, 0, 1.5, -36, 34, 0.14, 0.06]],
  [5.8, [-1.5, 11.5, -1, 1, 2.4, -36, 36, 0.14, 0.05]],
  [6.9, [1.5, 9.5, -2, 1, 2.6, -36, 36, 0.14, 0.05]],
];
const TALL = [
  [0, [-9, 17, 30, 0, 0, 0, 44, 0, 0.16]],
  [0.35, [-9, 17, 30, 0, 0, 0, 44, 0, 0.16]],
  [1.05, [6, 18, 35, 0, 0, 0, 44, 0, 0.1]],
  [1.8, [-5, 18, 35, 0, 0, 0, 44, 0, 0.1]],
  [2.25, [-1, 21, 28, 0, 0, 0, 44, 0, -0.02]],
  [2.95, [1, 20, 28, 0, 0, 0, 44, 0, -0.02]],
  [3.5, [-3, 42, 46, 0, 0, 8.6, 44, 0, -0.03]],
  [4.9, [3, 41, 46, 0, 0, 8.6, 44, 0, -0.03]],
  [5.35, [0, 26, 14, 0, 1, -36, 48, 0, 0.08]],
  [5.8, [0, 18, 16, 0.2, 2, -36, 48, 0, 0.06]],
  [6.9, [0, 16, 16, 0.2, 2, -36, 48, 0, 0.06]],
];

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

// ---- the hall ----------------------------------------------------------------------------------------------------------
const DESK_X = { 1: -4, 2: 0, 3: 4 }, DESK_Z = -4.3, SECOND = 17.6;     // SECOND: how far in front the other bank stands
const ENTRANCE = [6.7, 7.4], EXIT = [-10.6, -2.5], TABLE = [-7.1, 2.3];
const slot = k => {                                                      // the line folds back every 10 places
  const lane = Math.floor(k / 10), i = k % 10;
  return [lane % 2 ? 4.05 - 0.9 * i : -4.05 + 0.9 * i, -1.35 + 1.15 * lane];
};
class Hall {
  constructor(data, z0, counters, table) {
    this.data = data; this.counters = counters; this.table = table;
    this.root = new THREE.Group(); this.root.position.z = z0; scene.add(this.root);
    const g = this.shell = new THREE.Group(); this.root.add(g);
    box(this.root, M.stone, 20.6, 0.35, 14.2, 0, -0.42, -0.1);
    const floor = box(this.root, new THREE.MeshStandardMaterial({ map: tiles, roughness: 0.9 }), 19.2, 0.07, 12.8, 0, -0.07, -0.1);
    floor.castShadow = false;
    wall(g, "x", -6.5, -9.6, 9.6, 3.3, [[-8.4, -6.4, 1, 2.6], [6.4, 8.4, 1, 2.6]]);
    wall(g, "z", -9.6, -6.5, 6.3, 3.3, [[-3.3, -1.7, 0, 2.5], [0.4, 2.2, 1, 2.6], [3.2, 5, 1, 2.6]]);
    wall(g, "z", 9.6, -6.5, 6.3, 3.3, [[-4.6, -2.8, 1, 2.6], [-1.6, 0.2, 1, 2.6], [1.4, 3.2, 1, 2.6]]);
    wall(g, "x", 6.3, -9.6, 9.6, 0.9, [[5.5, 7.9, 0, 0.9]]);
    for (const x of [-6.4, 6.4]) { rod(g, M.plaster, 0.27, 3.3, x, 0, -1.3, 32); rod(g, M.ink, 0.27, 0.05, x, 3.3, -1.3, 32); }
    for (const z of [-3.7, -0.7, 2.3]) {                                 // benches under the windows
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

    this.desks = counters.map(n => {
      const d = new THREE.Group(), body = n === 1 ? M.blue : M.plaster; d.position.set(DESK_X[n], 0, DESK_Z); this.root.add(d);
      box(d, body, 2.5, 0.98, 0.72, 0, 0, 0); box(d, M.ink, 2.66, 0.07, 0.9, 0, 0.98, 0.02);
      box(d, M.mid, 0.5, 0.34, 0.05, -0.8, 1.13, -0.12); box(d, M.mid, 0.08, 0.1, 0.08, -0.8, 1.04, -0.12);
      const lamp = box(d, new THREE.MeshStandardMaterial({ roughness: 0.5 }), 0.62, 0.24, 0.16, 0.85, 1.05, 0.1);
      const teller = new THREE.Mesh(figure, M.ink); teller.position.set(0, 0.06, -0.95); teller.castShadow = true; d.add(teller);
      return { d, lamp, teller };
    });
    if (!counters.includes(1)) {                                         // the empty place of the third counter, dashed
      for (let x = -5.3; x < -2.7; x += 0.4) for (const z of [-0.45, 0.45]) box(g, M.mid, 0.22, 0.012, 0.05, x + 0.1, 0, DESK_Z + z).castShadow = false;
      for (const x of [-5.3, -2.62]) for (const z of [-0.28, 0.05, 0.36]) box(g, M.mid, 0.05, 0.012, 0.2, x, 0, DESK_Z + z - 0.03).castShadow = false;
    }
    if (table) {
      const top = rod(g, M.white, 0.85, 0.07, ...[TABLE[0], 0.72, TABLE[1]], 40); top.receiveShadow = true;
      rod(g, M.mid, 0.07, 0.72, TABLE[0], 0, TABLE[1]); rod(g, M.mid, 0.4, 0.04, TABLE[0], 0, TABLE[1], 32);
      this.clerk = new THREE.Mesh(figure, M.ink); this.clerk.position.set(TABLE[0], 0, TABLE[1] - 1.25); this.clerk.castShadow = true; g.add(this.clerk);
    }
    const n = data.people.length;
    this.crowd = new THREE.InstancedMesh(figure, mat(0xffffff, 0.8), n);
    this.crowd.castShadow = this.crowd.receiveShadow = true; this.crowd.frustumCulled = false; this.root.add(this.crowd);
    this.now = data.people.map(() => [ENTRANCE[0], ENTRANCE[1], 0]);     // x, z, size as drawn
    for (let i = 0; i < n; i++) this.crowd.setColorAt(i, GREY);
  }
  /** Where everybody is at minute t, then one step of `k` towards it (k = 1 jumps). Returns how far the crowd still has to walk. */
  update(t, k, open) {
    const P = this.data.people, line = [], ask = [];
    P.forEach((p, i) => { if (t >= p[0] && t < p[2]) (this.table && p[1] === 3 && p[0] < 180 && t < 180 ? ask : line).push(i); });
    line.sort((a, b) => (P[b][1] === 2) - (P[a][1] === 2) || P[a][0] - P[b][0]);
    const rank = new Map(line.map((i, r) => [i, slot(r)]));
    ask.forEach((i, r) => rank.set(i, [TABLE[0] + 1.5 + 0.8 * r, TABLE[1] + 2]));
    let far = 0;
    P.forEach((p, i) => {
      const c = this.now[i]; let to;
      if (t < p[0]) to = [...ENTRANCE, 0];
      else if (t < p[2]) to = [...rank.get(i), 1];
      else if (t < p[4]) to = p[3] < 0 ? [TABLE[0], TABLE[1] + 1.25, 1] : [DESK_X[this.counters[p[3]]], DESK_Z + 1.1, 1];
      else to = [...EXIT, t < p[4] + 2.5 ? 1 : 0];
      if (c[2] < 0.02 && to[2]) { c[0] = t < p[2] ? ENTRANCE[0] : to[0]; c[1] = t < p[2] ? ENTRANCE[1] : to[1]; }
      const grow = to[2] * open, step = Math.hypot(to[0] - c[0], to[1] - c[1]);
      far = Math.max(far, c[2] > 0.02 || grow ? step : 0, Math.abs(grow - c[2]));
      c[0] += (to[0] - c[0]) * k; c[1] += (to[1] - c[1]) * k; c[2] += (grow - c[2]) * k;
      dummy.position.set(c[0], 0, c[1]); dummy.scale.setScalar(Math.max(c[2], 1e-4)); dummy.updateMatrix();
      this.crowd.setMatrixAt(i, dummy.matrix);
      this.crowd.setColorAt(i, warm(Math.min(t, p[2]) - p[0]));
    });
    this.crowd.instanceMatrix.needsUpdate = this.crowd.instanceColor.needsUpdate = true;
    const state = at(this.data.states, t)?.[1] ?? "iiii", over = t >= this.data.end;
    this.desks.forEach((d, i) => {
      const c = over ? "c" : state[i];
      d.lamp.material.color.set(c === "b" ? 0x222222 : c === "d" ? 0xc92025 : c === "i" ? 0xffffff : 0xc4c8cc);
      d.teller.visible = c !== "c" && c !== "d";
    });
    if (this.clerk) this.clerk.visible = t < 180;
    this.minutes.rotation.z = -((t + 15) / 60) * 2 * Math.PI; this.hours.rotation.z = -((t + 555) / 720) * 2 * Math.PI;
    return far;
  }
}
const dummy = new THREE.Object3D(), tone = new THREE.Color(), GREY = new THREE.Color(0x8c8c8c), RED = new THREE.Color(0xc92025);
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
    this.root.visible = s > 4.85;
    if (!this.root.visible) return;
    this.items.forEach((d, i) => {
      const u = clamp((s - 4.95 - d.day * 0.0052) / 0.36), v = ease(u);
      dummy.position.set(mix(d.from[0], d.to[0], v), mix(d.from[1], d.to[1], v) + 9 * Math.sin(Math.PI * u) * (1 - u * 0.4), mix(d.from[2], d.to[2], v));
      dummy.rotation.set(0, (1 - v) * 2.5, 0); dummy.scale.setScalar(Math.max(1e-4, (H.u - 0.05) * clamp(u * 6)));
      dummy.updateMatrix(); this.mesh.setMatrixAt(i, dummy.matrix);
    });
    dummy.rotation.set(0, 0, 0); this.mesh.instanceMatrix.needsUpdate = true;
    const g = ease((s - 5.85) / 0.25), h = ease((s - 6.05) / 0.3);
    this.marks.visible = g > 0.01; this.marks.scale.y = Math.max(g, 0.01);
    this.gap.visible = h > 0.01; this.gap.scale.x = Math.max(0.01, (this.b - this.a) * h); this.gap.position.x = this.b - (this.b - this.a) * h / 2;
  }
}

// ---- names in the model, drawn as page text over it ------------------------------------------------------------------------
const labels = [];
function label(text, pos, from, to, cls = "", anchor = -50) {
  const e = document.createElement("span"); e.className = cls; e.innerHTML = text; $("labels").append(e);
  labels.push({ e, p: new THREE.Vector3(...pos), from, to, anchor });
  return e;
}
const v3 = new THREE.Vector3();
function placeLabels(s, w, h) {
  for (const l of labels) {
    v3.copy(l.p).project(camera);
    const o = v3.z < 1 ? clamp(Math.min(s - l.from, l.to - s) / 0.06) : 0;
    l.e.style.opacity = o;
    if (o) l.e.style.transform = `translate(${((v3.x + 1) / 2 * w).toFixed(1)}px, ${((1 - v3.y) / 2 * h).toFixed(1)}px) translate(${l.anchor}%, -50%)`;
  }
}

// each text belongs to its own chapter: it fades in as it arrives at its place and out as it is pushed away
const texts = [...document.querySelectorAll(".copy")];
function copies() {
  const rest = parseFloat(getComputedStyle(texts[0]).top);
  for (const c of texts) {
    const r = c.getBoundingClientRect();
    c.style.opacity = clamp(1 - (r.top - rest) / (HH * 0.2)) * clamp(1 - (rest - r.top) / (HH * 0.06));
  }
}

// ---- clock, table and the line of the day ------------------------------------------------------------------------------------
const plot = (() => {
  const L = 46, R = 432, T = 10, B = 150, END = 555, x = t => L + (R - L) * t / END, y = q => B - (B - T) * q / 35;
  let g = "";
  for (const q of [0, 10, 20, 30]) g += `<path d="M${L} ${y(q)}H${R}" stroke="#D6D6D6"/><path d="M${L - 5} ${y(q)}H${L}" stroke="#222"/><text x="${L - 9}" y="${y(q) + 5}" text-anchor="end">${q}</text>`;
  for (let m = 45; m <= END; m += 120) g += `<path d="M${x(m)} ${B}v5" stroke="#222"/><text x="${x(m)}" y="${B + 20}" text-anchor="middle">${clock(m)}</text>`;
  g += `<path d="M${L} ${T}V${B}H${R}" fill="none" stroke="#222" stroke-width="1.3"/><text x="${(L + R) / 2}" y="${B + 42}" text-anchor="middle">Time of day (h:min)</text>`
     + `<text transform="translate(13 ${(T + B) / 2}) rotate(-90)" text-anchor="middle">Customers waiting</text>`
     + `<path id="l0" fill="none" stroke="#8C8C8C" stroke-width="2.4"/><path id="l1" fill="none" stroke="#4A6380" stroke-width="2.4"/>`;
  $("plot").innerHTML = g;
  return (rows, t) => { let d = `M${x(0)} ${y(0)}`; for (const r of rows) { if (r[0] > t) break; d += `H${x(r[0]).toFixed(1)}V${y(r[1]).toFixed(1)}`; } return d + `H${x(Math.min(t, END)).toFixed(1)}`; };
})();
function hud(s, t) {
  const on = s > 1.93 && s < 4.97, both = s > 3.45;
  $("hud").style.opacity = on ? 1 : 0; $("ramp").style.opacity = s > 0.95 && s < 6.98 ? 1 : 0;
  if (!on) return;
  $("clock").textContent = clock(t); $("row1").style.visibility = both ? "visible" : "hidden";
  world.banks.forEach((b, k) => {
    const r = at(b.line, t) ?? [0, 0, 0];
    $("q" + k).textContent = r[1]; $("w" + k).textContent = r[2].toFixed(1) + " min";
    $("l" + k).setAttribute("d", k && !both ? "" : plot(b.line, t));
  });
}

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
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
camera = new THREE.PerspectiveCamera(35, 1, 0.5, 200);
scene.add(new THREE.HemisphereLight(0xffffff, 0xd4d8dc, 1.5));
sun = new THREE.DirectionalLight(0xffffff, 2.3); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.03;
scene.add(sun, sun.target);
const ground = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), new THREE.ShadowMaterial({ opacity: 0.16 }));
ground.rotation.x = -Math.PI / 2; ground.position.y = -0.43; ground.receiveShadow = true; scene.add(ground);
halls = [new Hall(world.banks[0], 0, [2, 3], true), new Hall(world.banks[1], SECOND, [1, 2, 3], false)];
days = new Days(world.banks);

const [a, b] = world.banks, num = b => `${b.mean.toFixed(1)} ± ${(Math.round(b.half * 10 - 0.001) / 10).toFixed(1)} min`;
label("Ticket machine", [6.7, 1.75, 3.4], 1.0, 1.95); label("Counter 2", [0, 2.05, -4.6], 1.0, 1.95); label("Counter 3", [4, 2.05, -4.6], 1.0, 1.95);
label("Information table", [-7.1, 2.3, 1.6], 1.0, 1.95); label("Waiting line", [4.9, 1.35, -0.8], 1.0, 1.95, "", 0);
label("Today's bank", [-9.7, 4.1, -6.5], 3.3, 4.95, "strong", 0); label("Third counter, no table", [-9.7, 4.1, SECOND - 6.5], 3.45, 4.95, "strong", 0);
label("Counter 1, new", [-4, 2.7, SECOND - 4.6], 3.6, 4.95);
for (let m = 0; m <= 140; m += 20) label(m, [X(m), -0.1, H.front + 2.35], 5.3, 7.1);
label("Mean wait of the day (min)", [X(70), -0.1, H.front + 3.7], 5.3, 7.1);
for (const d of [0, 30, 60, 90]) label(d, [H.x - 0.6, d / 10 * H.u, H.back - 1.75], 5.3, 7.1, "", -100);
label("Number<br>of days", [H.x - 1.5, 2.7, H.back - 1.75], 5.3, 7.1, "", -100);
label("Today's bank", [X(128), 0.9, H.front + 0.6], 5.4, 7.1, "strong", -100); label("Third counter, no table", [X(140), 1.1, H.back + 0.5], 5.4, 7.1, "strong", -100);
label(`mean ${num(a)}`, [X(a.mean) + 0.3, 6.2, days.zm], 5.95, 7.1, "", 0); label(`mean ${num(b)}`, [X(b.mean) - 0.3, 6.6, days.zm], 5.95, 7.1, "wide", -100);
label(`${num({ mean: world.test.saved, half: world.test.half })} saved`, [(X(a.mean) + X(b.mean)) / 2, 7.5, days.zm], 6.25, 7.1, "strong");

let W = 0, HH = 0, tall = false, last = 0, dirty = true, frames = 0, slow = 0, dpr = Math.min(devicePixelRatio, 2);
function resize() {
  measure(); W = $("world").clientWidth; HH = $("world").clientHeight; tall = W / HH < 0.9;
  renderer.setPixelRatio(dpr); renderer.setSize(W, HH, false); dirty = true;
}
addEventListener("resize", resize); document.fonts.ready.then(resize); resize(); S = where();

function draw(k) {
  const s = S, t = track(MINUTE, s), rise = ease((s - 3.02) / 0.35);
  const c = track(tall ? TALL : WIDE, s, true);
  const near = tall ? Math.max(1, 0.62 * HH / W) : Math.max(1, 1.78 * HH / W);                        // narrow windows step back instead of cropping
  camera.position.set(mix(c[3], c[0], near), mix(c[4], c[1], near), mix(c[5], c[2], near)); camera.fov = c[6]; camera.aspect = W / HH;
  camera.setViewOffset(W, HH, -c[7] * W, -c[8] * HH, W, HH); camera.lookAt(c[3], c[4], c[5]); camera.updateMatrixWorld();
  const second = halls[1];                                                    // the other bank is put up next to the first
  second.root.visible = rise > 0.001; second.root.position.y = -0.4 * (1 - rise); second.shell.scale.y = Math.max(0.001, ease((s - 3.1) / 0.35));
  second.desks.forEach((d, i) => { const u = ease((s - 3.25 - 0.09 * (2 - i)) / 0.2); d.d.scale.setScalar(Math.max(u, 0.001)); d.d.position.y = i ? 0 : 5 * (1 - u); });
  halls[0].root.visible = second.root.visible && s > 5.5 ? false : true; if (s > 5.5) second.root.visible = false;
  let far = halls[0].root.visible ? halls[0].update(t, k, 1) : 0;
  if (second.root.visible) far = Math.max(far, second.update(t, k, s > 3.5 ? 1 : 0));
  days.update(s);
  const chart = ease((s - 5) / 0.4), hour = (t - 280) / 280;                  // the sun crosses the day: east, south, west
  sun.target.position.set(0, 0, mix(s > 3 ? 8.8 : 0, -36, chart));
  sun.position.set(sun.target.position.x + mix(-14 * hour, -9, chart), 22, sun.target.position.z + mix(12 - 3 * Math.abs(hour), 13, chart));
  const r = s > 3 ? 23 : 15, q = sun.shadow.camera;
  if (q.right !== r) { q.left = -r; q.right = r; q.top = 20; q.bottom = -20; q.near = 1; q.far = 70; q.updateProjectionMatrix(); }
  renderer.render(scene, camera);
  placeLabels(s, W, HH); hud(s, t); copies();
  return far;
}
function loop(now) {
  requestAnimationFrame(loop);
  const dt = Math.min((now - last) / 1000, 1 / 20); last = now;
  if (document.hidden || $("app").getBoundingClientRect().top <= 0) return;     // the app covers the model: leave it the processor
  const goal = where(), jump = still.matches || Math.abs(goal - S) > 2.5;
  const before = S;
  S = jump ? goal : S + (goal - S) * (1 - Math.exp(-7 * dt));
  if (Math.abs(goal - S) < 1e-4) S = goal;
  if (S === before && !dirty) return;
  dirty = draw(jump || frames < 2 ? 1 : 1 - Math.exp(-6.5 * dt)) > 0.01;
  if (++frames > 20 && dt > 1 / 28) slow++; else slow = Math.max(0, slow - 1);
  if (slow > 25 && dpr > 1) { dpr = Math.max(1, dpr - 0.5); slow = 0; resize(); }      // weak graphics card: fewer pixels
}
requestAnimationFrame(loop);
$("world").addEventListener("webglcontextrestored", () => dirty = true);
document.documentElement.dataset.ready = "1";
setTimeout(loadApp, 2500);
window.story = { tops, stats: () => renderer.info.render };
