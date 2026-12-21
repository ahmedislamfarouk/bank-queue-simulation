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
ST = json.loads((HERE.parent / "stats.json").read_text())
WHO = [("Farah", 1, 8, "the paper and its data"), ("Abdallah", 9, 18, "our simulator, its code and how we checked it"),
       ("Ahmed", 19, 31, "the results in graphs and hypothesis tests")]
LAST = 31                      # slides after this are backup, not timed

prs = Presentation(HERE / "Bank_Simulation.pptx")
slides = []
for i, s in enumerate(prs.slides, 1):
    title = s.shapes.title.text_frame.text.replace("\n", " ") if s.shapes.title else ""
    note = s.notes_slide.notes_text_frame.text if s.has_notes_slide else ""
    say = "\n\n".join(p.replace("[click] ", "") for p in note.split("\n\n") if not p.startswith("[source]"))
    src = [p[9:] for p in note.split("\n\n") if p.startswith("[source]")]
    slides.append(dict(n=i, title=title, say=say, src=src, words=len(say.split()) if i <= LAST else 0))


def who(n):
    return next((w for w, a, b, _ in WHO if a <= n <= b), "backup, if asked")


cur, iv = SC["Current"], SC["IV"]
VP, VS, IND = ST["vs_paper"], ST["vs_simpy"], ST["independence"]
PR = {(p["a"], p["b"]): p for p in ST["paired"]}
QA = {
    "2  Input data: the chi-squared test": [
        ("Why 6 degrees of freedom?", "8 classes, minus 1 because the counts add up to n, minus 1 more because the mean "
                                      "3.89 was estimated from the same data."),
        ("What if χ² had been above 12.59?", "Then we would reject the exponential model, fit another distribution "
                                             "(for example Erlang or lognormal) and test that one.")],
    "Backup: the chi-squared test worked out": [
        ("Why is your last cell 1.482 and the paper's 1.497?", "Rounding: the paper rounds the expected count of the "
                                                                "open class; the total is the same, 10.96.")],
    "3  Our simulator: the event loop": [
        ("Why a heap?", "The event list must always give the earliest event; a heap does that in log n time."),
        ("Why not WITNESS or Arena?", "They are commercial. Writing the loop ourselves shows exactly how it works, and "
                                      "the SimPy model is the independent second implementation.")],
    "3  Code: who is called next": [("Can type 2 interrupt a service?", "No, the paper assumes no interruption: type 2 "
                                                                         "only goes to the front of the line.")],
    "2  The model: customers, lines and counters": [
        ("What are common random numbers?", "Arrivals and services use separate random streams. With the same seed "
                                            "every alternative gets the same customers, so a difference between "
                                            "alternatives is caused by the alternative, not by luck. It also lets us "
                                            "use the paired t-test.")],
    "3  Code: same customers, many days": [
        ("Why no warm-up period?", "The bank opens and closes empty every day: a terminating simulation. A warm-up is "
                                   "only for steady-state systems."),
        ("Why t and not 1.96?", "With n days the mean follows Student's t with n − 1 degrees of freedom; for 100 days "
                                "t = 1.984, almost 1.96.")],
    "4  Verification: the M/M/m special case": [
        ("Verification vs validation?", "Verification: the program does what the model says (Erlang-C, SimPy). "
                                        "Validation: the model behaves like the real bank (the paper).")],
    "4  Our model against SimPy: two-sample t-test": [
        ("Why two-sample and not paired?", "The SimPy model uses other random numbers, so day i of one is not the same "
                                           "customers as day i of the other: the samples are independent."),
        ("II has p = 0.068, is that close?", "It is above 0.05, so we keep H0. Over 3000 days the gap is under half a "
                                             "minute and inside its own interval.")],
    "4  Validation: one-sample t-test against the paper": [
        ("Is rejecting for three counters a problem?", "It means our new counter is faster than the paper's; the next "
                                                       "slide shows that a 12-minute new teller gives the paper's value. "
                                                       "The ranking does not change."),
        ("The paper's value is itself a mean of 5 runs. Is a one-sample test fair?",
         "It treats the paper's value as fixed. Its own uncertainty is large (±17 min for 5 days), so the test is, if "
         "anything, strict.")],
    "5  Scatter diagrams: what is one observation": [
        ("Why does r1 for customers matter?", f"Successive waits are strongly correlated (r1 = {IND['r1_cust_day']:.2f}). "
                                              "Treating 14,000 customers as independent would make the interval far too "
                                              "narrow. Days are independent, so the day is the observation."),
        ("Where does ±0.20 come from?", "For independent data r_k is roughly normal with standard deviation 1/√n; "
                                        "1.96/√100 = 0.196.")],
    "5  Histogram of 100 days and the mean": [
        ("The days are not normal. Is the t interval valid?", "The central limit theorem: the mean of 100 days is close "
                                                              "to normal even if the days are skewed. The lecture says "
                                                              "n above 30 is enough for skewed data.")],
    "5  Box plots: six alternatives, 100 days each": [
        ("Why does III.b have such a high box?", "Counter 1 leaves at 13:00 and the afternoon is busiest, so the line "
                                                 "grows again like in the current bank.")],
    "6  Paired t-test: which changes matter": [
        ("Why paired?", "Common random numbers: day i has the same customers in both alternatives, so the differences "
                        "remove the day-to-day noise. For Current vs I the paired t is "
                        f"{PR[('Current', 'I')]['t']:.1f}, the unpaired one only {PR[('Current', 'I')]['t_unpaired']:.1f}."),
        ("Why are III.a and IV identical?", "In both, counters 1 and 2 work to 17:00 and counter 3 serves whoever is "
                                            "left. The bank is empty by about 17:00 anyway, so only the paid hours "
                                            "differ."),
        ("Several tests at once: multiple comparisons?", "With six comparisons at 5% a Bonferroni level would be 0.0083. "
                                                          "Every rejected pair has p < 0.001, so the conclusions do not "
                                                          "change.")],
    "6  How many days are enough": [("How many days would be enough?", "It depends on the gap to detect. 100 days give "
                                                                       f"±{R['reps'][-1]['hw']:.1f} min for the "
                                                                       "current bank; four times more days halve that.")],
    "6  Staff time and waiting": [("Why not money?", "The paper gives no wages or waiting costs. Hours show the "
                                                     "trade-off without inventing prices.")],
    "Summary": [("What would you do next?", "Collect more than one day of data, measure the new counter's speed, and "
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
ran every alternative for 100 simulated days. The results are analysed with the tools of lecture 9: scatter diagrams, histograms, a time series plot, box plots, confidence intervals and t-tests.</p>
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
<li>All 5 Erlang-C checks inside the 95% interval; SimPy: keep H0 for all 6 setups (two-sample t).</li>
<li>Validation: current bank t = {VP['Current']['t']:.2f}, p = {VP['Current']['p']:.2f}; every 3-counter setup rejected (faster new teller).</li>
<li>r1 of successive customers {IND['r1_cust_day']:.2f}, of successive days {IND['r1_days']:.2f} (bound ±{IND['bound']:.2f}): one day = one observation.</li>
<li>Paired t: II vs III.a p = {PR[('II', 'IIIa')]['p']:.3f}, not significant; III.a and IV identical; so cost picks IV.</li>
<li>5 days give ±{R['reps'][0]['hw']:.1f} min; 100 days give ±{R['reps'][-1]['hw']:.1f} min.</li>
<li>IV: +{R['cost']['IV']['teller_h'] - R['cost']['Current']['teller_h']:.1f} staff hours, −{R['cost']['Current']['wait_h'] - R['cost']['IV']['wait_h']:.0f} customer hours of waiting per day.</li></ul>
<h2>Handovers</h2><ul><li>Farah ends slide 8: “Now Abdallah will show our simulator.”</li>
<li>Abdallah ends slide 18: “Now Ahmed presents the results.”</li>
<li>Slides 32–38 are backup: show them only if asked.</li></ul></div>""")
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
