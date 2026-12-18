// node docs/test_sim.cjs : the web simulator against the Python results (3000 days each, crosscheck.json)
const { simulate, PRESETS } = require("./sim.js");
const X = require("../crosscheck.json").scenarios;
const N = 3000;
for (const k of Object.keys(PRESETS)) {
  const w = Array.from({ length: N }, (_, i) => simulate(PRESETS[k], i + 1).waitQ2);
  const m = w.reduce((a, b) => a + b, 0) / N;
  const sd = Math.sqrt(w.reduce((a, b) => a + (b - m) ** 2, 0) / (N - 1));
  const py = X[k].ours_long, hw = 1.96 * Math.sqrt(2) * sd / Math.sqrt(N);
  console.log(k.padEnd(8), "web", m.toFixed(2), "python", py.toFixed(2), "diff", (m - py).toFixed(2), "±", hw.toFixed(2),
              Math.abs(m - py) <= hw ? "agree" : "DIFFER");
}
