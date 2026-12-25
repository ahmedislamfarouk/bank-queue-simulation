"""The project's web page: docs/index.html (the 3D story) with the Streamlit app at its end.

docs/app/             the Streamlit app, running inside the visitor's browser (stlite, Streamlit on WebAssembly), so there is
                      no server to pay for, wake up or keep alive
docs/story/day.json   what the story shows: one day in two banks, customer by customer, and the 100 daily means

    python3 make_web_app.py      (again after every change of app.py, bank_sim.py or results.json)
"""
import json
import re
import shutil
import statistics
from pathlib import Path

import bank_sim as B

HERE = Path(__file__).resolve().parent
OUT = HERE / "docs" / "app"
STLITE = "https://cdn.jsdelivr.net/npm/@stlite/browser@0.85.1/build"

# a browser cannot block, so the functions that sleep become async and every sleep an await
src = (HERE / "app.py").read_text()
for f in ("watch", "many"):
    assert src.count(f"\ndef {f}(") == 1
    src = src.replace(f"\ndef {f}(", f"\nasync def {f}(")
src, n = re.subn(r"\btime\.sleep\(", "await asyncio.sleep(", src)
assert n == 2, "a new sleep: check that its function is in the list above"
src = src.replace("import base64\n", "import asyncio\nimport base64\n")
call = "{VIEWS[0]: watch, VIEWS[1]: many, VIEWS[2]: compare}[view](scenario, options)"
assert src.count(call) == 1
src = src.replace(call, "if view == VIEWS[2]:\n        compare(scenario, options)\n    else:\n"
                        "        await {VIEWS[0]: watch, VIEWS[1]: many}[view](scenario, options)")
config = dict(re.findall(r'^(primaryColor|textColor|secondaryBackgroundColor|base|headingFont|baseRadius) = "(.*)"', (HERE / ".streamlit/config.toml").read_text(), re.M))
theme = ", ".join(f'"theme.{k}": "{v}"' for k, v in config.items())

OUT.mkdir(parents=True, exist_ok=True)
(OUT / "app.py").write_text(src)
for f in ("bank_sim.py", "results.json"):
    shutil.copy(HERE / f, OUT / f)
(OUT / "index.html").write_text(f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bank Queue Simulator</title>
<link rel="stylesheet" href="{STLITE}/stlite.css">
<style>
  #wait {{ position: fixed; inset: 0; display: grid; place-content: center; text-align: center; font: 20px sans-serif;
          color: #222; background: #fff; z-index: 10; }}
  #wait b {{ font-size: 32px; }}
</style>
</head>
<body>
<div id="wait"><b>Bank Queue Simulator</b><p>Loading Python in your browser. The first visit takes about a minute, longer on a slow connection.</p></div>
<div id="root"></div>
<script type="module">
  import {{ mount }} from "{STLITE}/stlite.js";
  mount({{
    requirements: ["altair", "pandas"],
    entrypoint: "app.py",
    files: {{ "app.py": {{ url: "./app.py" }}, "bank_sim.py": {{ url: "./bank_sim.py" }}, "results.json": {{ url: "./results.json" }} }},
    streamlitConfig: {{ {theme}, "theme.baseFontSize": 17, "client.toolbarMode": "minimal" }},
  }}, document.getElementById("root"));
  const t = setInterval(() => {{
    if ([...document.querySelectorAll("h1")].some(h => h.textContent.includes("Bank Queue"))) {{
      document.getElementById("wait").remove(); clearInterval(t);
    }}
  }}, 200);
</script>
</body>
</html>
""")

# the story: day 59 in both banks, customer by customer, and the mean wait of the 100 days
r1 = lambda v: round(v, 2)
story = dict(seed=59, banks=[])
for key in ("Current", "IV"):
    trace, log = [], []
    day = B.simulate(B.SCENARIOS[key], story["seed"], trace=trace, log=log)
    assert len(log) == day["customers"]
    line, states = [], []
    for t, q, _, state, table, _, mean in trace:
        if not line or line[-1][1:] != [q, r1(mean)]:
            line.append([r1(t), q, r1(mean)])
        now = "".join(s[0] for s in state) + (table[0] if table else "")        # busy, idle, down, closed
        if not states or states[-1][1] != now:
            states.append([r1(t), now])
    waits = [B.simulate(B.SCENARIOS[key], s)["wait_Q2"] for s in range(1, 101)]
    m, h = B.ci(waits)
    story["banks"].append(dict(end=r1(day["end"]), wait=r1(day["wait_Q2"]), people=[[r1(v) for v in p] for p in sorted(log)], line=line,
                               states=states, days=[r1(w) for w in waits], mean=round(m, 3), half=round(h, 3)))
diff = [a - b for a, b in zip(*(b["days"] for b in story["banks"]))]
m, h = B.ci(diff)
story["test"] = dict(saved=round(m, 3), half=round(h, 3), t=round(m / (statistics.stdev(diff) / 10), 2))
(HERE / "docs/story/day.json").write_text(json.dumps(story, separators=(",", ":")))
print("wrote", OUT, "and docs/story/day.json")
