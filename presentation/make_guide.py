"""Speaker material from the deck itself: speaker_guide.pdf (every slide as an image, who presents it, what to say =
the notes word for word, and the likely questions) and script.md (the spoken text only, per presenter, with timing).

    python3 make_guide.py      (after build_deck.py)
"""
import html
import json
import subprocess
import tempfile
from pathlib import Path

from pptx import Presentation

HERE = Path(__file__).resolve().parent
R = json.loads((HERE.parent / "results.json").read_text())
SC = R["scenarios"]
WPM = 130
WHO = [("Farah", 1, 7, "the paper and its data"), ("Abdallah", 8, 15, "our simulation and how we checked it"),
       ("Ahmed", 16, 25, "formula or simulation, then the results")]

prs = Presentation(HERE / "Bank_Simulation.pptx")
slides = []
for i, s in enumerate(prs.slides, 1):
    title = s.shapes.title.text_frame.text.replace("\n", " ") if s.shapes.title else ""
    note = s.notes_slide.notes_text_frame.text if s.has_notes_slide else ""
    say = "\n\n".join(p.replace("[click] ", "") for p in note.split("\n\n") if not p.startswith("[source]"))
    src = [p[9:] for p in note.split("\n\n") if p.startswith("[source]")]
    slides.append(dict(n=i, title=title, say=say, src=src, words=len(say.split())))


def who(n):
    return next(w for w, a, b, _ in WHO if a <= n <= b)


cur, iv = SC["Current"], SC["IV"]
QA = {
    "Chi-Squared Test": [
        ("Why 6 degrees of freedom?", "8 classes, minus 1 because the counts add up to n, minus 1 more because the mean "
                                      "3.89 was estimated from the same data."),
        ("What if χ² had been above 12.59?", "Then we would reject the exponential model and fit another distribution, "
                                             "for example Erlang or lognormal, and test that one.")],
    "Our Goal": [("Why rebuild the model if the paper already did it?",
                  "To check that the paper's numbers follow from its inputs, and to add what it lacks: confidence "
                  "intervals and the open questions.")],
    "Tools": [("Why not WITNESS, Arena or SimPy?", "WITNESS and Arena are commercial. Writing the event loop ourselves "
                                                   "shows exactly how it works, and it is the method of the lectures.")],
    "Simulation Loop": [("Why a heap?", "The event list must always give the earliest event; a heap does that in "
                                        "log n time."),
                        ("Is type 2 allowed to interrupt a service?", "No, the paper assumes no interruption: type 2 "
                                                                      "only goes to the front of the line.")],
    "Rules We Added": [("What are common random numbers?", "Arrivals and services use separate random streams. With "
                                                           "the same seed every alternative gets the same customers, so a "
                                                           "difference between alternatives is caused by the alternative, "
                                                           "not by luck.")],
    "Many Simulated Days": [("Why no warm-up period?", "The bank opens empty and closes empty every day. That is a "
                                                       "terminating simulation; a warm-up is only for steady-state "
                                                       "(non-terminating) systems."),
                            ("Why t and not 1.96?", "With R days the mean follows Student's t with R − 1 degrees of "
                                                    "freedom; for 100 days t = 1.984, almost 1.96.")],
    "Verification": [("Verification vs validation?", "Verification: the program does what the model says (we compare "
                                                     "with Erlang-C). Validation: the model behaves like the real bank "
                                                     "(we compare with the paper).")],
    "Second Implementation": [("Why are the SimPy bars a little lower?",
                               "Random noise. With 100 days the intervals overlap for every setup, and over 3000 days "
                               "the gap is under half a minute and inside its own 95% interval."),
                              ("What is different in the SimPy model?",
                               "It is written as processes instead of one event loop. Two small rules differ, both "
                               "allowed by the paper: the teller free longest takes the next customer, and a broken "
                               "teller goes down right after its current customer.")],
    "Validation": [("Why are your counters busier than the paper's?",
                    f"We admit {cur['customers'][0]:.0f} customers a day, which is what the paper's arrival rates give; "
                    f"the paper's run had 129. More customers means more busy time. The paper also does not say how it "
                    f"measures a shift.")],
    "Why the Line Grows": [("What is ρ here?", "The share of time the counters are busy: λ·Ts/m = 0.286 × 6.92 / 2 "
                                               "≈ 0.99, before type 3 customers and breakdowns.")],
    "Formula or Simulation": [("Why is the formula so wrong for two counters?",
                               "At ρ ≈ 0.99 the queue needs far longer than a day to reach steady state. The bank "
                               "closes every evening, so it never gets there.")],
    "Mean Wait": [("Why are your three-counter waits half of the paper's?",
                   f"The paper does not give the new counter's speed; we used 6.92 min. A new teller at about 12 min "
                   f"per customer gives {R['new_counter_speed']['12.0'][0]:.1f} min, close to the paper's 9.07."),
                  ("Why are III.a and IV the same?", "In both, counters 1 and 2 work to 17:00 and counter 3 serves "
                                                     "whoever is left. The bank is empty by about 17:00 anyway, so only "
                                                     "the paid hours differ.")],
    "How Many Days": [("How many days would be enough?", "It depends on the gap you want to detect. For the current "
                                                         f"bank 100 days give ±{R['reps'][-1]['hw']:.1f} min; four "
                                                         "times more days would halve that.")],
    "Staff Time and Waiting": [("Why not money?", "The paper gives no wages or waiting costs. Hours show the trade-off "
                                                  "without inventing prices; any price ratio can be applied to them.")],
    "Conclusion": [("What would you do next?", "Collect more than one day of data, measure the new counter's speed, and "
                                               "put real wages on the staff hours.")],
}

# ---- script.md: spoken text only -------------------------------------------------------------------------------------
md = ["# Bank Queuing Simulation: speaker script", "",
      f"Timing at {WPM} words per minute, from the speaker notes of Bank_Simulation.pptx.", ""]
for name, a, b, what in WHO:
    part = [s for s in slides if a <= s["n"] <= b]
    w = sum(s["words"] for s in part)
    md += [f"## {name}: slides {a}–{b}, {what} (about {w / WPM:.1f} min)", ""]
    for s in part:
        md += [f"**{s['n']}. {s['title']}**", "", s["say"], ""]
total = sum(s["words"] for s in slides)
md += [f"Total: {total} words, about {total / WPM:.1f} minutes."]
(HERE / "script.md").write_text("\n".join(md))

# ---- speaker_guide.pdf: slide images, what to say, questions ---------------------------------------------------------
with tempfile.TemporaryDirectory() as tmp:
    subprocess.run(["pdftoppm", "-r", "45", "-png", str(HERE / "Bank_Simulation.pdf"), f"{tmp}/s"], check=True)
    imgs = sorted(Path(tmp).glob("s-*.png"))
    e = html.escape
    parts = [f"""<html><head><meta charset="utf-8"><style>
body{{font-family:Calibri,Carlito,sans-serif;color:#222;margin:0}}
.pg{{page-break-after:always;padding:16mm 16mm 10mm}}
h1{{color:#1E1F5C;margin:0 0 6px}} h2{{color:#1E1F5C;margin:0 0 4px;font-size:20px}}
.who{{color:#4A6380;font-weight:bold;font-size:14px}} img{{width:78%;border:1px solid #BDBDBD;display:block;margin:8px 0}}
p,li{{font-size:14px;line-height:1.45}} .q{{font-weight:bold}} .src{{color:#5E5E5E;font-size:12px}}
table{{border-collapse:collapse;font-size:14px}} td,th{{border-bottom:1px solid #ddd;padding:4px 10px;text-align:left}}
</style></head><body>
<div class="pg"><h1>Bank Queuing Simulation: speaker guide</h1>
<p>Mini-project on Madadi et al. (2013), <i>Modeling and Simulation of a Bank Queuing System</i>. We rebuilt the
paper's bank as a Python discrete-event simulation, checked it against the Erlang-C formula and against the paper, and
ran every alternative for 100 simulated days with 95% confidence intervals.</p>
<table><tr><th>Presenter</th><th>Slides</th><th>Part</th><th>Time</th></tr>"""]
    for name, a, b, what in WHO:
        w = sum(s["words"] for s in slides if a <= s["n"] <= b)
        parts.append(f"<tr><td>{name}</td><td>{a}–{b}</td><td>{what}</td><td>about {w / WPM:.1f} min</td></tr>")
    parts.append(f"""</table><p>Total about {total / WPM:.1f} minutes at {WPM} words per minute.</p>
<h2>The numbers to remember</h2><ul>
<li>Current bank: {cur['wait_Q2'][0]:.1f} ± {cur['wait_Q2'][1]:.1f} min wait (paper 39.47), {cur['customers'][0]:.0f} customers a day.</li>
<li>Two counters run at ρ ≈ {R['formula'][0]['rho']:.2f}; the line reaches about 20 people at 16:30.</li>
<li>Alternative IV: {iv['wait_Q2'][0]:.1f} ± {iv['wait_Q2'][1]:.1f} min (paper 10.88); {100 * iv['over15'][0]:.0f}% wait over 15 min (today {100 * cur['over15'][0]:.0f}%).</li>
<li>Chi-squared {R['chi2']['total']:.3f} &lt; 12.592 with 6 degrees of freedom: arrivals are exponential.</li>
<li>All 5 Erlang-C checks inside the 95% interval.</li>
<li>5 days give ±{R['reps'][0]['hw']:.1f} min; 100 days give ±{R['reps'][-1]['hw']:.1f} min.</li>
<li>IV: +{R['cost']['IV']['teller_h'] - R['cost']['Current']['teller_h']:.1f} staff hours, −{R['cost']['Current']['wait_h'] - R['cost']['IV']['wait_h']:.0f} customer hours of waiting per day.</li></ul>
<h2>Handovers</h2><ul><li>Farah ends slide 7: “Now Abdallah will show how our simulation works.”</li>
<li>Abdallah ends slide 15: “Now Ahmed will show why a formula is not enough, and then the results.”</li></ul></div>""")
    for s, img in zip(slides, imgs):
        qa = "".join(f"<li><span class='q'>{e(q)}</span> {e(a)}</li>" for q, a in QA.get(s["title"], []))
        say = "".join(f"<p>{e(p)}</p>" for p in s["say"].split("\n\n"))
        src = f"<p class='src'>Source: {e('; '.join(s['src']))}</p>" if s["src"] else ""
        parts.append(f"""<div class="pg"><h2>{s['n']}. {e(s['title'])}</h2><div class="who">{who(s['n'])} · about
{s['words'] / WPM * 60:.0f} s</div><img src="file://{img}"><h2>What to say</h2>{say}{src}
{'<h2>If asked</h2><ul>' + qa + '</ul>' if qa else ''}</div>""")
    parts.append("</body></html>")
    page = Path(tmp) / "guide.html"
    page.write_text("".join(parts))
    subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    "--allow-file-access-from-files", f"--print-to-pdf={HERE / 'speaker_guide.pdf'}", f"file://{page}"],
                   check=True, capture_output=True)
for name, a, b, _ in WHO:
    w = sum(s["words"] for s in slides if a <= s["n"] <= b)
    print(f"{name:9s} slides {a:2d}-{b:2d}  {w:4d} words  {w / WPM:.1f} min")
print(f"total {total} words, {total / WPM:.1f} min; wrote script.md and speaker_guide.pdf")
