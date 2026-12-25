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
WHO = [("Farah", 1, 10, "the paper, what we did, the model and its data"),
       ("Abdallah", 11, 15, "our simulator and the live page"),
       ("Moaaz", 16, 22, "how we checked it, and today's bank"),
       ("Ahmed", 23, 35, "the designs compared in graphs and hypothesis tests")]
LAST = 35                      # slides after this are backup, not timed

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
        ("Did you test the service times too?", "No. The paper prints the counts only for type 1 arrivals, so only that test can be repeated."),
        ("What if χ² had been above 12.59?", "Then we would reject the exponential model, fit another distribution "
                                             "(for example Erlang or lognormal) and test that one.")],
    "Backup: the chi-squared test worked out": [
        ("Why is your last cell 1.482 and the paper's 1.497?", "Rounding: the paper rounds the expected count of the "
                                                                "open class; the total is the same, 10.96.")],
    "1  What we did: the paper's study, step by step": [
        ("What is new compared with the paper?", "Our own program, two extra checks, 100 days instead of 5, confidence "
                                                 "intervals and hypothesis tests, and the cost counted in hours."),
        ("Did you collect data yourselves?", "No. The inputs are the ones the authors measured in the bank and printed.")],
    "2  The four changes the paper tests": [
        ("III.a and IV look the same. What differs?", "Counter 3. In III.a it stays until the bank is empty; in IV every shift "
                                                      "ends at 17:00 and somebody still serves whoever is inside. The waits "
                                                      "are the same, only the paid hours differ."),
        ("Where does 6.92 for counter 1 come from?", "The paper gives no speed for the new counter. We take the mean of the "
                                                     "two measured ones, (6.7 + 7.14) / 2.")],
    "Backup: from the paper to the code": [
        ("What would you change to test five counters?", "One line: add two more counters to the list.")],
    "3  The system running: the same day in two banks": [
        ("Why day 59?", "It is a typical day: 42 minutes in today's bank, close to the 100-day mean of "
                        f"{cur['wait_Q2'][0]:.1f}."),
        ("Is it an animation or the real simulation?", "The real one. The video draws the state of bank_sim.py after every "
                                                       "event."),
        ("The video does not start?", "Click on the picture. If that fails, open docs/demo.mp4 from the repository.")],
    "3  The system: what goes in": [
        ("Can I type my own numbers?", "Yes. Every box can change, up to five counters. The app then calls it your bank and "
                                       "compares it with today's bank on the same customers."),
        ("Where do the starting numbers come from?", "From the paper: its measured service times, opening hours and arrivals.")],
    "3  The system: what comes out": [
        ("Is the bank always empty by 19:15?", "No. In 40 of our 100 days today's bank runs later. The mean finish is 18:40."),
        ("Are these the numbers of the report?", "Yes, it is the same program and the same 100 days."),
        ("What is the plus or minus?", "The 95% confidence interval of the mean, with Student's t.")],
    "3  Our simulator: the event loop": [
        ("Why a heap?", "The event list must always give the earliest event; a heap does that in log n time."),
        ("Why not WITNESS or Arena?", "They are commercial. Writing the loop ourselves shows exactly how it works, and "
                                      "the SimPy model is the independent second implementation.")],
    "Backup: code of who is called next": [("Can type 2 interrupt a service?", "No, the paper assumes no interruption: type 2 "
                                                                         "only goes to the front of the line.")],
    "2  The model: customers, lines and counters": [
        ("Are they really the same customers in both banks?", "The same people arrive at the same minutes. Their service times are drawn when a "
                                                              "counter calls them, so those can differ."),
        ("What are common random numbers?", "Arrivals and services use separate random streams. With the same seed "
                                            "every alternative gets the same customers, so a difference between "
                                            "alternatives is caused by the alternative, not by luck. It also lets us "
                                            "use the paired t-test.")],
    "Backup: code of the 100 days": [
        ("Why no warm-up period?", "The bank opens and closes empty every day: a terminating simulation. A warm-up is "
                                   "only for steady-state systems."),
        ("Why t and not 1.96?", "With n days the mean follows Student's t with n − 1 degrees of freedom; for 100 days "
                                "t = 1.984, almost 1.96.")],
    "4  Verification: the M/M/m special case": [
        ("Verification vs validation?", "Verification: the program does what the model says (Erlang-C, SimPy). "
                                        "Validation: the model behaves like the real bank (the paper).")],
    "4  SimPy check: a second program agrees": [
        ("Why two-sample and not paired?", "The SimPy model uses other random numbers, so day i of one is not the same "
                                           "customers as day i of the other: the samples are independent."),
        ("Does keeping H0 prove they are equal?", "No, it only says 100 days show no difference. That is why we also ran "
                                                  "3000 days: every gap is under half a minute and inside its interval."),
        ("Did the second program find anything?", "Yes. Reviewing the two programs side by side exposed a mistake in ours: a "
                                                  "teller that broke down while busy stayed free until the next customer "
                                                  "came. We fixed it; the mean waits moved by less than 0.6 minutes.")],
    "4  Little's law finds 141 customers in the paper": [
        ("The real bank had 134 customers. Why do you have 140?", "The paper's own arrival rates give 139 a day. One real day of 134 is well "
                                                                  "inside the day-to-day variation."),
        ("Is there a second way to count?", "Yes, busy time divided by service time. It is rougher: 132 to 153 over the six tables. "
                                            "We trust Little's law more because it needs no assumption about shifts."),
        ("Show me the calculation.", "Current bank: L = 8.75, W = 39.47, T = 600. N = 8.75 × 600 / 39.47 = 133 through Q2, "
                                     "plus 8 at the table (0.04 × 600 / 3.03) = 141."),
        ("Why 465 for alternative IV?", "With 600 it gives 182 customers, which is impossible with the same arrivals. With "
                                        "465, the time from 9:15 to 17:00, it gives 141 like the others.")],
    "4  Validation: today's wait matches the paper": [
        ("Where do the paper's intervals come from?", "The paper gives none. We assume its days vary as much as ours, so "
                                                      "its standard error is s/√5. The test uses s√(1/100 + 1/5)."),
        ("III.b has p = 0.050, reject or not?", "It is just above 0.05, so we keep H0 and call it borderline. The 600 "
                                                "repeated experiments put it at 1.5%, so it probably differs too.")],
    "Backup: is it bad luck in five runs?": [
        ("Why 600 experiments?", "3000 simulated days cut into groups of five, the paper's sample size. It needs no normal "
                                 "distribution, only counting.")],
    "4  Is it a slow new teller?": [
        ("So who is right, you or the paper?", "We cannot tell without the WITNESS file. Today's bank and training match; the "
                                               "customers match by Little's law. The gap only appears with the new counter, "
                                               "whose speed the paper does not print."),
        ("Can the busy times settle it?", "No. The paper gives the same new counter 60% busy in II and 82% in IV, so its own tables "
                                          f"disagree. Ours at 12 minutes is {R['slow_teller']['II']['12.0'][1]:.0f}% and {R['slow_teller']['IV']['12.0'][1]:.0f}%."),
        ("Does the gap change your recommendation?", f"No. Even with a 12-minute teller IV waits {R['slow_teller']['IV']['12.0'][0]:.0f} minutes, "
                                                     "against 41 today.")],
    "Backup: how busy the counters are": [
        ("Why IV and not III.a, if III.a needs fewer staff hours?", f"The waits are identical. III.a pays {60 * (R['cost']['IV']['teller_h'] - R['cost']['IIIa']['teller_h']):.0f} "
                                                                     "minutes a day less, because counter 3 goes home when the bank is empty. IV gives every "
                                                                     "teller the same fixed shift. The paper prefers IV; for the customers they are equal.")],
    "5  Scatter diagrams: one day is one observation": [
        ("What are the points along the two axes on the left?", "Prime-account customers. They skip the line, so a wait near "
                                                                "zero sits next to a long one."),
        ("Why does r1 for customers matter?", f"Successive waits are strongly correlated (r1 = {IND['r1_cust_day']:.2f}). "
                                              "Treating 13,000 customers as independent would make the interval far too "
                                              "narrow. Days are independent, so the day is the observation."),
        ("Where does ±0.20 come from?", "For independent data r_k is roughly normal with standard deviation 1/√n; "
                                        "1.96/√100 = 0.196.")],
    "5  Histogram: today's bank is slow and unpredictable": [
        ("The days are not normal. Is the t interval valid?", "The central limit theorem: the mean of 100 days is close "
                                                              "to normal even if the days are skewed. The lecture says "
                                                              "n above 30 is enough for skewed data.")],
    "5  Statistics: six metrics for today's bank and IV": [
        ("How is the interval made?", "Mean plus or minus t times s over root n, with n = 100 days and t = 1.98."),
        ("Can counters be busy more than 100%?", "On very full days, yes: we divide by the shift, and a teller stays after closing to finish the customer."),
        ("Why does s of 'counters busy' go up with IV?", "Today the counters are nearly always full, so there is little room to vary. With IV it depends on how busy the day is.")],
    "5  Box plots: the other metrics tell the same story": [
        ("What do the box and the lines mean?", "The box holds the middle half of the days, the thick line is the median, the ends are the lowest and highest day."),
        ("Is it bad that IV's counters are only 70% busy?", "No. Service comes at random, so the free 30% is what clears a rush before the next one.")],
    "5  Confidence intervals: every metric, every setup": [
        ("If two intervals overlap, are the means equal?", "Not necessarily. These are separate intervals; the paired test on the same days is sharper, and that is the next section.")],
    "6  Paired t-tests: IV beats today on every metric": [
        ("Why test so many metrics?", "To see that the advice does not depend on one measure. Against today all six p values are below 0.001, so even a Bonferroni correction for twelve tests (0.05 / 12 = 0.004) changes nothing there."),
        ("And II against IV with that correction?", "Then no difference is significant in 100 days. For the wait we ran 3000 days: II is 0.73 ± 0.12 min faster, real but small."),
        ("Are the daily values normal?", "Not exactly, but the test uses the mean of 100 daily differences, which is close to normal by the central limit theorem.")],
    "5  Box plots: a third counter tames the bad days": [
        ("Why does III.b have such a high box?", "Counter 1 leaves at 13:00 and the afternoon is busiest, so the line "
                                                 "grows again like in the current bank.")],
    "6  Paired t-test: the third counter saves the most": [
        ("Why paired?", "Common random numbers: day i has the same customers in both alternatives, so the differences "
                        "remove the day-to-day noise. For Current vs I the paired t is "
                        f"{PR[('Current', 'I')]['t']:.1f}, the unpaired one only {PR[('Current', 'I')]['t_unpaired']:.1f}."),
        ("Why are III.a and IV identical?", "In both, counters 1 and 2 work to 17:00 and counter 3 serves whoever is "
                                            "left at 17:00. That is our reading of the paper, so only the paid hours "
                                            "differ."),
        ("Several tests at once: multiple comparisons?", "With five tests at 5% the Bonferroni level is 0.01. "
                                                          "All pairs pass except II against III.a (p = 0.018). That is "
                                                          "why we ran 3000 days for it.")],
    "6  Sample size: five days are not enough": [("How many days would be enough?", "It depends on the gap to detect. 100 days give "
                                                                       f"±{R['reps'][-1]['hw']:.1f} min for the "
                                                                       "current bank; four times more days halve that. ±1 min needs "
                                                                       f"about {round(ST['long']['days_for_1min'], -2):,}. We "
                                                                       "ran 3000 where it was close.")],
    f"6  Cost: {R['cost']['IV']['teller_h'] - R['cost']['Current']['teller_h']:.0f} staff hours save {R['cost']['Current']['wait_h'] - R['cost']['IV']['wait_h']:.0f} customer hours": [("Why not money?", "The paper gives no wages or waiting costs. Hours show the "
                                                     "trade-off without inventing prices.")],
    "Summary: a third counter and no table": [("What would you do next?", "Collect more than one day of data, measure the new counter's speed, and "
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
<li>Chi-squared {R['chi2']['total']:.3f} &lt; 12.592 with 6 degrees of freedom, p = {ST['chi2_p']:.2f}: the data do not contradict exponential arrivals.</li>
<li>All 5 Erlang-C checks inside the 95% interval; SimPy: keep H0 for all 6 setups (two-sample t).</li>
<li>Validation: current bank t = {VP['Current']['t']:.2f}, p = {VP['Current']['p']:.2f}. With 3 counters ours are half the paper's: not luck (only {100 * ST['five_runs']['II']['share_ge']:.1f}% of 5-day runs reach 9.07), and a slow new teller (11 to 12 min) explains II, III.a and IV but not III.b.</li>
<li>Little's law on the paper's own tables: 141 customers a day; ours {cur['customers'][0]:.0f}; the paper's text says 129.</li>
<li>r1 of successive customers {IND['r1_cust_day']:.2f}, of successive days {IND['r1_days']:.2f} (bound ±{IND['bound']:.2f}): one day = one observation.</li>
<li>Paired t: Current vs IV {PR[('Current', 'IV')]['dbar']:.0f} min, p &lt; 0.001. II vs III.a: p = {PR[('II', 'IIIa')]['p']:.3f}, and {-ST['long']['dbar']:.2f} ± {ST['long']['hw']:.2f} min over 3000 days: real but small.</li>
<li>5 days give ±{R['reps'][0]['hw']:.1f} min; 100 days give ±{R['reps'][-1]['hw']:.1f} min.</li>
<li>IV: +{R['cost']['IV']['teller_h'] - R['cost']['Current']['teller_h']:.1f} staff hours, −{R['cost']['Current']['wait_h'] - R['cost']['IV']['wait_h']:.0f} customer hours of waiting per day.</li></ul>
<h2>Handovers</h2><ul><li>Farah ends slide 10: “Now Abdallah shows our simulator.”</li>
<li>Abdallah ends slide 15, after the live app: “Now Moaaz shows how we checked it.”</li>
<li>Moaaz ends slide 22: “Now Ahmed compares the designs.”</li>
<li>Slides 36–50 are backup, with all the code: show them only if asked.</li></ul>
<h2>The live page, on slide 15 (about two minutes)</h2><ul>
<li>Before the talk: open <b>ahmedislamfarouk.github.io/bank-queue-simulation</b>, scroll once to the end so the app loads, and scroll back up.</li>
<li>Press the <b>→</b> key (or the clicker) once per step: tickets, the table, the line, the breakdown, 12:15, the growing line, the third counter, why it helps, closing time, the 100 days, the test. ← goes back.</li>
<li>Stop at <b>Now change the bank</b>. Set Counters to 2 and Clock to about 16:00 and the line fills the hall. Set Counters back to 3 and it is almost gone. The simulator with every input is one step further.</li>
<li>No internet in the room? Run <b>streamlit run app.py</b> in the project folder. It is the same simulator, without the 3D story.</li>
<li>Watch one day: press <b>Play the day</b>. The line grows on the left and stays short on the right. Any click stops the clock.</li>
<li>Run many days: press <b>Run 100 days</b>. The table gives every metric with its 95% interval, the difference and the test. Scroll down for the box plots and pick another metric.</li>
<li>If there is time, set Counter 1 to work until 13:00 and run again: the wait goes up.</li>
<li>If it does not start, stay on the slides: the video on slide 14 shows the same day.</li></ul></div>""")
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
