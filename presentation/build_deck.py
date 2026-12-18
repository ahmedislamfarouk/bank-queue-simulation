"""Bank Queuing Simulation: the mini-project talk on the AIU template, every figure native and animated, every number
from ../results.json.

    python3 build_deck.py        -> Bank_Simulation.pptx and Bank_Simulation.pdf (the PDF shows each slide's last frame)

Story: the paper -> the bank and its data -> what the paper leaves open (our goal) -> how our simulation works -> how we
checked it -> the results -> conclusion.  Farah 1-7, Abdallah 8-15, Ahmed 16-25.
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRES = HERE.parents[1] / "7_Presentation"
sys.path.insert(0, "/home/ahmed/MASTERS/AIU_MASTERS/ADS/kvcache/presentation")
sys.path.insert(0, str(PRES))
sys.path.insert(0, str(HERE))
import aiu_style  # noqa: E402

aiu_style.set_theme("paper")
from aiu_style import *  # noqa: E402,F403
from lxml import etree  # noqa: E402
from pptx.oxml.ns import qn  # noqa: E402

import deck_figs as G  # noqa: E402
P, N = G.P, G.N
P.theme("paper")
G.palette()
import talk_figs as F  # noqa: E402  (table and text-fitting helpers of our earlier talk)

TEMPLATE = str(PRES / "AIU-Template.pptx")
OUT = os.environ.get("DECK_OUT", str(HERE / "Bank_Simulation.pptx"))
R, SC = G.R, G.SC
INK2 = "222222"


def _bullet(p, size):
    """Plain round dark bullets with a hanging indent."""
    pPr = p._p.get_or_add_pPr()
    ind = int(Pt(size * 1.1))
    pPr.set("marL", str(ind))
    pPr.set("indent", str(-ind))
    etree.SubElement(etree.SubElement(pPr, qn("a:buClr")), qn("a:srgbClr"), val="222222")
    etree.SubElement(pPr, qn("a:buSzPct"), val="100000")
    etree.SubElement(pPr, qn("a:buFont"), typeface="Arial")
    etree.SubElement(pPr, qn("a:buChar"), char="•")


aiu_style._bullet = _bullet

d = Deck(TEMPLATE)
d.fade_all = True
CUR = {}
GAP = 0.6
RW = 9.3                                   # the text column on the left
FW = XW - RW - GAP                         # the figure on the right
RX = X0 + RW + GAP
CARD_H = 8.75


def page(title, note, src=None):
    s = d.content(title, "", note=note, src=src)
    size = 60
    while size > 44 and N.text_w(title, size, bold=True) > XW - 0.2:
        size -= 2
    for r in s.shapes.title.text_frame.paragraphs[0].runs:
        r.font.size = Pt(size)
    CUR["A"] = A = N.Anim(s).start()
    d.timing[s.slide_id] = A.write
    return s


def fx(sh, kind="fade", t=0.0, dur=0.45):
    return CUR["A"].fx(sh, kind, t, dur)


def chart(box, fn, *a, **k):
    return fn(CUR["A"], *box, *a, **k)


def bullets(s, items, x=X0, w=RW, y=Y0 + 0.2, size=36, t=0.2):
    fx(text(s, x, y, w, Y1 - y, items, size=size, gap=24, bullets=True), t=t)


def work(s, question, steps, eqs=(), x=X0, w=RW, y=Y0 - 0.15, t=0.2, size=36, head2="How it works"):
    """Question, numbered steps, then the equations (Office Math in the pptx, the LaTeX picture in the PDF)."""
    E = P.E

    def hgt(items, pt, gap=14):
        return sum(len(F.fit(r, pt, w - 0.6)) for r in items) * pt * 1.22 / 72 + gap * (len(items) - 1) / 72

    def head(yy, label, tt):
        fx(text(s, x, yy, w, 0.7, label, size=34, color=NAVY, bold=True), t=tt)
        return yy + 0.75
    yy = head(y, "Question", t)
    fx(text(s, x, yy, w, hgt([question], size) + 0.15, question, size=size, color=INK), t=t)
    yy += hgt([question], size) + 0.45
    yy = head(yy, head2, t + 0.4)
    tb = text(s, x, yy, w, hgt(steps, size) + 0.2, steps, size=size, gap=14, bullets=True)
    for par in tb.text_frame.paragraphs:
        pPr = par._p.get_or_add_pPr()
        for tag in ("a:buChar", "a:buSzPct"):
            el = pPr.find(qn(tag))
            if el is not None:
                pPr.remove(el)
        pPr.find(qn("a:buClr")).find(qn("a:srgbClr")).set("val", NAVY)
        etree.SubElement(pPr, qn("a:buFont"), typeface="+mj-lt")
        etree.SubElement(pPr, qn("a:buAutoNum"), type="arabicPeriod")
    fx(tb, t=t + 0.4)
    yy += hgt(steps, size) + 0.5
    for latex in eqs:
        png, ew, eh = E.eq_image(latex, "2B2B2B")
        k = min(2.7, (w - 0.2) / ew)
        if N.STATIC:
            s.shapes.add_picture(str(png), I(x), I(yy), I(ew * k), I(eh * k))
        else:
            E.eq_shape(s, latex, x, yy, ew * k, eh * k, 10 * k, "2B2B2B", png)
        yy += eh * k + 0.25
    if yy > Y1 + 0.1:
        print(f"WARNING: {s.shapes.title.text_frame.text}: left column runs to {yy:.2f} in (limit {Y1})")
    return yy


def figure(fn, *a, x=RX, w=FW, y=Y0 - 0.2, h=CARD_H + 0.2):
    chart((x, y, w, h), fn, *a)


cur, pap = SC["Current"], R["paper"]
wcur, hcur = cur["wait_Q2"]
rho2 = R["formula"][0]["rho"]
lam = R["formula"][0]["lam"]
co = R["cost"]
SRC_PAPER = "Madadi et al. 2013, IEEE CIMSim, doi 10.1109/CIMSim.2013.41"

# ==== Farah: the paper and its data =====================================================================================
d.cover("Bank Queuing\nSimulation",
        [("Replicating a 2013 IEEE Paper in Python", 28, NAVY, True),
         ("Performance Evaluation  ·  Postgraduate Studies", 24, INK),
         ("Alamein International University", 22, INK),
         ("Farah  ·  Abdallah  ·  Ahmed  ·  December 2026", 22, INK, True)],
        note="Good morning. Our mini-project is about a paper that simulates the queue in a bank. We rebuilt the paper's "
             "simulation ourselves in Python, we checked it, and then we used it to test the paper's suggestions with "
             "proper statistics. I am Farah and I will present the paper and its data. Abdallah will show how our "
             "simulation works and how we checked it, and Ahmed will present the results.")

s = page("Outline", "We have six parts. The paper. The bank and the data the authors collected. How our simulation "
                    "works. How we checked it. The results. And a short conclusion.")
for k, (head, sub) in enumerate([("The Paper", "a bank queue in Malaysia"), ("The Bank and Its Data", "customers, servers, a chi-squared test"),
                                 ("Our Simulation", "the event loop in Python"), ("Checking It", "formula and paper"),
                                 ("Results", "four alternatives, 100 days each"), ("Conclusion", "")]):
    yy = Y0 + 0.2 + 1.4 * k
    fx(text(s, X0, yy, 1.2, 1.1, f"{k + 1}", size=52, color=NAVY, bold=True), t=0.2 + 0.2 * k)
    fx(text(s, X0 + 1.3, yy + 0.05, 9.5, 0.8, head, size=38, color=INK, bold=True), t=0.2 + 0.2 * k)
    if sub:
        fx(text(s, X0 + 11.0, yy + 0.18, XW - 11.0, 0.7, sub, size=28, color=GREY), t=0.3 + 0.2 * k)

s = page("The Paper", "The paper is from the 2013 IEEE conference on computational intelligence, modelling and simulation. "
                      "The authors studied one bank branch in Johor Bahru, Malaysia. Customers waited about forty minutes "
                      "for a counter, and the manager wanted that reduced. The authors observed the bank for one day, built "
                      "a model in the WITNESS simulation package, checked that it gives about the same number of customers "
                      "as the real bank, and then tested four changes with five runs each. They chose the fourth change.",
         src=SRC_PAPER)
rows = [["Data", "one working day observed", "arrival and service times"],
        ["Model", "WITNESS simulation package", "3 customer types, 2 counters, 1 table"],
        ["Check", "customers per day", "129 simulated, 134 real"],
        ["Result", "current mean wait", "39.47 min"],
        ["Experiments", "4 alternatives", "5 runs each, no intervals"],
        ["Decision", "alternative IV", "new counter, no table, one shift"]]
F.table(CUR["A"], X0, Y0 + 0.2, [5.0, 8.5, 9.5], ["Step", "What the authors did", "Detail"], rows, pt=28, rh=1.12,
        hot=(3,), t0=0.2, align=["left", "left", "left"])

s = page("The Bank", ["This is the bank. Customers take a ticket at the machine, which stops at half past four. Deposits, "
                      "Western Union and account openings are type one. Prime-account customers are type two, and they are "
                      "called before everyone else. Both wait in Q2 for one of the two counters.",
                      "Type three customers want information. They go to the service table, which only works until 12:15. "
                      "After that they join the counter line. Counter 2 closes at five and breaks down for twelve minutes "
                      "about every three hours. Counter 3 stays open until the last customer leaves."], src=SRC_PAPER)
chart((X0, Y0 - 0.2, XW, 8.4), G.bank)

s = page("Input Data", "These are the inputs the authors measured in one day. Types one and three arrive at random, with "
                       "exponential gaps of 3.89 and 29.62 minutes. Type two arrives every 34 minutes, plus or minus five. "
                       "The counters take 6.7 and 7.14 minutes per customer on average, exponential again. The table takes "
                       "ten minutes, almost fixed.", src=SRC_PAPER + ", sections IV to VI")
rows = [["Type 1  deposit, transfer, new account", "every 3.89 min", "exponential"],
        ["Type 2  prime account, served first", "every 34 ± 5 min", "uniform"],
        ["Type 3  information", "every 29.62 min", "exponential"],
        ["Counter 2  open to 17:00", "6.7 min", "exponential"],
        ["Counter 3  open to the end", "7.14 min", "exponential"],
        ["Service table  open to 12:15", "10 ± 0.5 min", "uniform"]]
F.table(CUR["A"], X0, Y0 + 0.2, [11.0, 6.0, 6.0], ["", "Mean time", "Distribution"], rows, pt=28, rh=1.12, t0=0.2)

s = page("Chi-Squared Test", "How do we know the arrivals are exponential? The authors used a chi-squared goodness-of-fit "
                             "test, and they printed the observed counts, so we could redo it. We split the 110 gaps into "
                             f"eight classes. The expected count of each class is n times its probability under an "
                             f"exponential with mean 3.89. Summing the squared differences gives {R['chi2']['total']:.3f}, "
                             f"the same as the paper's 10.958. That is below the critical value {R['chi2']['critical']} for "
                             f"six degrees of freedom, so the exponential model is accepted.", src=SRC_PAPER + ", Table I")
work(s, "Are the gaps between customers exponential", ["Group 110 gaps into 8 classes", "Expected count = n × P(class)",
                                                       "Add up (O − E)² ∕ E"],
     [r"\chi^2 = \sum \frac{(O-E)^2}{E}", r"\text{d.f.} = 8 - 1 - 1 = 6"])
figure(G.chi2)

s = page("Our Goal", "The paper leaves some things open. Every alternative was run only five times, and no confidence "
                     "intervals are given. The speed of the new counter is not stated. Cost is a criterion, but no numbers "
                     "are given. So our goal was to rebuild the model ourselves, check it, run every alternative for a "
                     "hundred days with intervals, and test what the paper did not. Now Abdallah will show how our "
                     "simulation works.")
fx(text(s, X0, Y0 - 0.1, 10.8, 0.7, "What the paper leaves open", size=32, color=NAVY, bold=True), t=0.1)
bullets(s, ["Only **5 runs** per alternative", "**No confidence** intervals", "New counter speed **not given**",
            "Cost named but **not measured**"], x=X0, w=10.8, y=Y0 + 0.8, t=0.3)
fx(text(s, X0 + 11.8, Y0 - 0.1, XW - 11.8, 0.7, "Our goal", size=32, color=NAVY, bold=True), t=0.8)
bullets(s, ["**Rebuild** the model in Python", "**Verify** it against a formula", "**Validate** it against the paper",
            "**100 days** per alternative", "**Test** what the paper leaves open"], x=X0 + 11.8, w=XW - 11.8, y=Y0 + 0.8, t=1.0)

# ==== Abdallah: our simulation and how we checked it ====================================================================
s = page("Tools", "Thank you Farah. We wrote the simulation in Python 3 with only the standard library: random for the "
                  "random numbers, heapq for the event list, and statistics for the intervals. It runs in a Jupyter "
                  "notebook, matplotlib draws the plots, and the report is written in LaTeX. A hundred days of all six "
                  "systems take about ten seconds.")
bullets(s, ["Python 3 standard library", "random · heapq · statistics", "Jupyter notebook", "matplotlib for plots",
            "LaTeX for the report"])
from icons import logo  # noqa: E402
for k, (lg, name) in enumerate([("python-original", "Python 3"), ("jupyter-original", "Jupyter"),
                                ("matplotlib-original", "matplotlib")]):
    cx = RX + 0.6 + k * 4.6
    with N._group(s.shapes, f"logo {name}") as g:
        logo(g.shapes, lg, cx, Y0 + 1.6, 3.2)
        P.mt(g.shapes, cx + 1.6, Y0 + 5.3, name, "center", "center", 30, True)
    fx(g, "zoom", t=0.8 + 0.3 * k)

s = page("Simulation Loop", ["Our simulation is a discrete-event loop. All future events sit in a list sorted by time. "
                             "We take the next one, and the clock jumps straight to it.",
                             "There are four kinds of event. An arrival joins Q2 or Q3 and books the next arrival of its "
                             "type. A departure frees a server. A breakdown or repair switches counter 2 off or on. And a "
                             "closing time shuts the ticket machine, the table or counter 2.",
                             "After every event, each free counter calls the next customer, type two first, and the table "
                             "calls the next one in Q3. Then we repeat until the bank is empty."])
chart((X0, Y0 - 0.1, XW, 8.6), G.loop)

s = page("Rules We Added", "The paper does not say everything, so we had to choose a few rules. The new counter serves at "
                           "6.92 minutes, the mean of the two existing counters. Breakdowns come on average every 180 "
                           "minutes. A busy counter finishes its customer before it breaks, because the paper says service "
                           "is never interrupted. At 12:15 the table's line moves to the counters. And every alternative "
                           "sees exactly the same customers, by using separate random streams for arrivals and services. "
                           "This is called common random numbers, so differences between alternatives are real and not luck.")
bullets(s, ["New counter **6.92 min** per customer", "Breakdowns about every **180 min**, repair **12 min**",
            "A busy counter **finishes** before it breaks", "At 12:15 the table line **moves to Q2**",
            "**Same customers** in every alternative"], w=XW, size=36)

s = page("Many Simulated Days", f"One simulated day gives one number, and days are very different. Each dot here is one "
                                f"day of the current bank. Some days customers wait {min(R['days_current']):.0f} minutes on "
                                f"average, others {max(R['days_current']):.0f}. So we run 100 days with different seeds and "
                                f"report the mean with a 95 percent interval: {wcur:.1f} plus or minus {hcur:.1f} minutes. "
                                f"The bank starts and ends every day empty, so there is no warm-up to delete.")
work(s, "How sure is one number", ["One day = one observation", "Run 100 days, seeds 1 to 100", "Mean and 95% interval"],
     [r"\bar{x} \pm t_{R-1}\,\frac{s}{\sqrt{R}}"])
figure(G.days)

s = page("Verification", "First we check the code. If we switch off the shifts, the priority, the breakdowns and the table, "
                         "the bank is a plain M/M/m queue, and the Erlang-C formula gives its mean wait exactly. We ran five "
                         "cases, with one, two and three servers. All five formula values are inside our 95 percent "
                         "intervals, so the event loop is correct.")
work(s, "Does the code do what the model says", ["Switch off shifts, priority, breakdowns", "The bank becomes M/M/m",
                                                 "Compare with Erlang-C, 30 runs"],
     [r"T_w = \frac{E_C(m,\hat\rho)\,T_s}{m\,(1-\rho)}"])
figure(G.parity)

XC = __import__("json").loads((HERE.parent / "crosscheck.json").read_text())["scenarios"]
s = page("Second Implementation", "A formula can only check the plain queue. To check the full bank, with shifts, "
                                  "priority, breakdowns and the table, we built the same bank a second time, with the "
                                  "SimPy library. There, every teller and every customer stream is its own process, and "
                                  "the line is a priority store. It shares no code with our simulator and uses other "
                                  "random numbers. For all six setups the two give the same mean wait within the 95 percent "
                                  "intervals, here over 100 days. Over 3000 days the gap stays under half a minute, "
                                  f"for example {XC['Current']['diff_long'][0]:+.1f} plus or minus "
                                  f"{XC['Current']['diff_long'][1]:.1f} minutes for the current bank. A mistake would have "
                                  "to be made twice, in two different styles, to survive this.")
work(s, "Could the full model have a bug", ["Rebuild the bank with SimPy", "Tellers as processes, no shared code",
                                            "Same six setups, 100 days each"])
figure(G.crosscheck)

s = page("Validation", f"Second, we compare the current bank with the paper. Our mean wait is {wcur:.1f} plus or minus "
                       f"{hcur:.1f} minutes, and the paper's 39.47 is inside that interval. The queue length matches too. "
                       f"We get {cur['customers'][0]:.0f} customers a day, which is exactly what the paper's arrival rates "
                       f"give. The real bank had 134. Our counters are busier than the paper reports, because we have more "
                       f"customers.", src=SRC_PAPER + ", Table II")
bullets(s, ["Wait and length **match**", f"**{cur['customers'][0]:.0f}** customers a day", "Real bank had **134**",
            "Our counters are **busier**"], w=8.6)
rows = [["Mean wait in Q2", f"{wcur:.1f} ± {hcur:.1f} min", "39.47 min"],
        ["Mean length of Q2", f"{cur['len_Q2'][0]:.1f} ± {cur['len_Q2'][1]:.1f}", "8.75"],
        ["Customers per day", f"{cur['customers'][0]:.0f} ± {cur['customers'][1]:.0f}", "129"],
        ["Counter 2 busy", f"{100 * cur['busy Counter 2'][0]:.0f}%", "77%"],
        ["Counter 3 busy", f"{100 * cur['busy Counter 3'][0]:.0f}%", "84%"]]
F.table(CUR["A"], RX, Y0 + 0.4, [5.4, 4.6, 3.6], ["Current bank", "ours, 100 days", "paper"], rows, pt=26, rh=1.0,
        hot=(0,), t0=0.6)

s = page("Why the Line Grows", f"Why is the wait so long? Types one and two alone bring {lam:.3f} customers a minute, "
                                  f"and each takes about seven minutes. So two counters are {100 * rho2:.0f} percent busy "
                                  f"before any type three customer or breakdown. The line grows all day, to about twenty "
                                  f"people when the ticket machine stops, and only then does it shrink. Now Ahmed will "
                                  f"show why a formula is not enough, and then the results.")
work(s, "Why do customers wait 40 min", ["Average the line over 100 days", "Every 15 minutes of the day"],
     [r"\rho = \frac{\lambda\,T_s}{m} = \frac{0.286 \times 6.92}{2} \approx 0.99"])
figure(G.profile, ("Current",))

s = page("Formula or Simulation", f"Thank you Abdallah. Could we skip the simulation and use the M/M/m formula? With two counters at rho "
                                   f"{rho2:.2f}, the steady-state formula says {R['formula'][0]['Tw']:.0f} minutes. The "
                                   f"simulation says {wcur:.0f}. The formula assumes the bank runs forever, but the real "
                                   f"bank closes every evening, long before it could reach steady state. With three "
                                   f"counters the two agree much better. That is why a one-day simulation is needed.")
work(s, "Why not just use the formula", ["Counters as M/M/2 and M/M/3", "Formula assumes it runs forever",
                                         "The bank closes every evening"])
figure(G.formula)

# ==== Ahmed: results ====================================================================================================
s = page("Four Alternatives", "These are the four changes from the paper. One, train the tellers so "
                              "they serve faster. Two, open a third counter. Three, open a third counter and remove the "
                              "information table, with the new counter open all day or only to one o'clock. Four, the same "
                              "but every counter on one shift to five o'clock. We ran each one for the same 100 days.",
         src=SRC_PAPER + ", section X")
rows = [["Current", "two counters and the table", "2", "yes"],
        ["I", "training, 6.2 and 6.5 min", "2", "yes"],
        ["II", "add counter 1", "3", "yes"],
        ["III.a", "add counter 1, remove the table", "3", "no"],
        ["III.b", "same, counter 1 only to 13:00", "3", "no"],
        ["IV", "III.a with every counter to 17:00", "3", "no"]]
F.table(CUR["A"], X0, Y0 + 0.2, [3.6, 12.4, 3.4, 3.4], ["", "Change", "Counters", "Table"], rows, pt=28, rh=1.12,
        hot=(5,), t0=0.2, align=["left", "left", "right", "right"])

s = page("Mean Wait", f"These are the mean waits, grey for the paper and blue for us with the 95 percent interval. For the "
                      f"current bank and for training we match the paper. With a third counter our waits are about five "
                      f"minutes, half of the paper's. If the new teller needed about twelve minutes per customer, we would "
                      f"get the paper's 9.07, so the paper probably used a slower new teller. We also found that III.a and "
                      f"IV give exactly the same waits: the bank is empty by five anyway, so the shift change only changes "
                      f"the paid hours.", src=SRC_PAPER + ", Tables II to VII")
work(s, "Which change cuts the wait most", ["Same 100 days for each", "Mean and 95% interval"])
fx(text(s, X0, Y0 + 4.6, RW, 0.7, "What we found", size=34, color=NAVY, bold=True), t=1.0)
bullets(s, ["Current and I **match**", "3 counters about **half**", "III.a and IV are the **same**"],
        y=Y0 + 5.4, size=36, t=1.2)
figure(G.waits)

s = page("The Line Over the Day", "Here is the line over the day for four of the systems. Training slows the growth but "
                                  "does not stop it. Alternative III.b helps in the morning, but the line grows again "
                                  "once counter one leaves at one o'clock. With three counters all day, alternative IV, "
                                  "the line stays near two people.")
work(s, "When does the line build up", ["Average the line over 100 days", "Every 15 minutes of the day"])
figure(G.profile)

s = page("Long Waits", f"The mean hides the long waits that customers remember. Today {100 * cur['over15'][0]:.0f} percent "
                       f"of customers wait more than fifteen minutes and {100 * cur['over30'][0]:.0f} percent more than "
                       f"thirty. With alternative IV only {100 * SC['IV']['over15'][0]:.0f} percent wait more than fifteen "
                       f"minutes.")
work(s, "How many customers wait long", ["Keep every customer's wait", "Count waits over 15 and 30 min"])
figure(G.tail)

rr = R["reps"]
s = page("How Many Days", f"The paper used five runs. How precise is that? We took the first R of our days for the current "
                          f"bank. With five days the 95 percent interval is plus or minus {rr[0]['hw']:.0f} minutes, so two "
                          f"alternatives one minute apart cannot be ranked. With a hundred days it is plus or minus "
                          f"{rr[-1]['hw']:.0f}. The interval shrinks like one over root R.")
work(s, "Are 5 runs enough", ["Take the first R days", "Mean and 95% interval for each R"],
     [r"\text{half-width} = t_{R-1}\,\frac{s}{\sqrt{R}}"])
figure(G.reps)

g = R["growth"]
s = page("More Customers", f"The paper does not ask what happens if the bank gets busier. We raised every arrival rate by "
                           f"ten and twenty percent. The current bank goes from {wcur:.0f} to {g['Current']['1.2'][0]:.0f} "
                           f"minutes. Alternative IV only goes to {g['IV']['1.2'][0]:.0f}, so the recommendation holds.")
work(s, "Does IV hold if the bank grows", ["All arrival rates × 1.1 and × 1.2", "Same 100 days"])
figure(G.growth)

s = page("Staff Time and Waiting", f"Finally cost. The paper gives no prices, but we can count hours. Today the bank pays "
                              f"{co['Current']['teller_h']:.0f} staff hours a day, and its customers wait "
                              f"{co['Current']['wait_h']:.0f} hours in total. Alternative IV adds about "
                              f"{co['IV']['teller_h'] - co['Current']['teller_h']:.0f} staff hours and removes about "
                              f"{co['Current']['wait_h'] - co['IV']['wait_h']:.0f} customer hours of waiting. Alternative II "
                              f"pays more for almost no further gain, because it keeps the table.")
work(s, "What does each change cost", ["Staff hours paid per day", "Customer hours waited per day"])
figure(G.cost)

s = page("Conclusion", f"To conclude. Our Python simulation matches the exact formula, agrees with a second model built in "
                       f"SimPy, and reproduces the paper's current "
                       f"bank. Two counters run at 99 percent, which is why the line grows all day. A third counter cuts "
                       f"the wait to about five minutes. Five runs are too few to rank close alternatives. And we agree "
                       f"with the paper: alternative IV is the best choice. Thank you, we are happy to take questions.")
bullets(s, ["Code **matches** formula, SimPy and paper", f"Two counters run at **ρ ≈ {rho2:.2f}**",
            f"Third counter **{wcur:.0f} → {SC['IV']['wait_Q2'][0]:.0f} min**", "**5 runs** are too few",
            "We agree with **alternative IV**", "Only **one day** of input data"], w=XW, size=36)

s = page("References", "These are our sources.")
fx(text(s, X0, Y0 + 0.2, XW, 8.5,
        ["N. Madadi, A. H. Roudsari, K. Y. Wong, M. R. Galankashi, “Modeling and Simulation of a Bank Queuing System,” "
         "Proc. 5th Int. Conf. CIMSim, IEEE, 2013, pp. 209–215.",
         "Performance Evaluation lecture notes, Lectures 4, 5, 7 and 9, Alamein International University, 2026.",
         "A. M. Law, Simulation Modeling and Analysis, 5th ed., McGraw-Hill, 2015.",
         "SimPy 4, process-based discrete-event simulation for Python, simpy.readthedocs.io.",
         "Our code, report and interactive version: github.com/ahmedislamfarouk/bank-queue-simulation."],
        size=28, gap=24, bullets=True), t=0.2)

print("saved", OUT, d.finish(OUT), "slides")
if not N.STATIC:
    with tempfile.TemporaryDirectory() as tmp:
        sub = Path(tmp) / Path(OUT).name
        subprocess.run([sys.executable, __file__], env={**os.environ, "STATIC": "1", "DECK_OUT": str(sub)}, check=True)
        subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", tmp, str(sub)], check=True,
                       capture_output=True)
        Path(tmp, sub.with_suffix(".pdf").name).replace(Path(OUT).with_suffix(".pdf"))
    print("saved", Path(OUT).with_suffix(".pdf"))
