"""docs/app/: the Streamlit app as a web page on GitHub Pages. It runs inside the visitor's browser (stlite, Streamlit
on WebAssembly), so there is no server to pay for, wake up or keep alive.

    python3 make_web_app.py      (again after every change of app.py, bank_sim.py or results.json)
"""
import re
import shutil
from pathlib import Path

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
config = dict(re.findall(r'^(primaryColor|textColor|secondaryBackgroundColor|base) = "(.*)"', (HERE / ".streamlit/config.toml").read_text(), re.M))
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
<div id="wait"><b>Bank Queue Simulator</b><p>Loading Python in your browser. The first visit can take a minute.</p></div>
<div id="root"></div>
<script type="module">
  import {{ mount }} from "{STLITE}/stlite.js";
  mount({{
    requirements: ["altair", "pandas", "scipy"],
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
print("wrote", OUT)
