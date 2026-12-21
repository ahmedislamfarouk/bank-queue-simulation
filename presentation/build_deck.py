"""Bank Queuing Simulation: the mini-project talk, built as a lecture in the style of our C8 talk (AIU template,
numbered sections, red bold key terms, the paper's own figures, typeset equations, black line art).

The professor asked for "a presentation demonstrating your work on the paper" that uses "studied statistical tools
(graphical displays and statistical hypothesis testing) in the analysis of your simulation results". Sections 5 and 6
do that with the tools of lecture 9; every number comes from ../results.json, ../stats.json and ../crosscheck.json.
The code slides show short excerpts read from ../bank_sim.py and ../bank_simpy.py at build time, with their real line
numbers, and one click per step.

    python3 figs/make_figs.py    # once: crops the paper's figures (needs the paper PDF)
    python3 build_deck.py        # -> Bank_Simulation.pptx and Bank_Simulation.pdf (final click state)

Farah 1-8 (the paper and its data), Abdallah 9-18 (our simulator, its code and how we checked it), Ahmed 19-31 (the
results in graphs and hypothesis tests). Slides 32-38 are backup. Code slides use an IDE-style dark panel; each click
adds a red curly bracket and an arrow to its explanation.
"""
import json
import math
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PRES = HERE.parents[1] / "7_Presentation"
sys.path.insert(0, "/home/ahmed/MASTERS/AIU_MASTERS/ADS/kvcache/presentation")
sys.path.insert(0, str(PRES))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT))
import aiu_style  # noqa: E402

aiu_style.set_theme("paper")
from aiu_style import Deck, X0, X1, XW, Y0, Y1, text  # noqa: E402
from pptx.dml.color import RGBColor  # noqa: E402
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN  # noqa: E402
from pptx.oxml.ns import qn  # noqa: E402
from pptx.util import Inches as I, Pt  # noqa: E402
from PIL import Image  # noqa: E402

import deck_figs as G  # noqa: E402
P, N = G.P, G.N
P.theme("paper")
G.palette()
# line art like the C8 talk: greys and ink for every chart, no blue; our own results are the dark ink series
G.ACC, G.OURS_T = "2B2B2B", "E4E4E4"
G.C.update(OURS="2B2B2B", OURS_T="FFFFFF", HOT="2B2B2B", HOT_T="E4E4E4", MID="2B2B2B")
G.N.BAR.update({"ours": "2B2B2B", "hot": "2B2B2B"})
import talk_figs as F  # noqa: E402
import bank_sim as B  # noqa: E402
from native import poly, rect  # noqa: E402

TEMPLATE = str(Path.home() / "Downloads" / "AIU-Template-1 (1).pptx")
OUT = Path(os.environ.get("DECK_OUT", str(HERE / "Bank_Simulation.pptx")))
R, SC, ST = G.R, G.SC, G.ST
XC = json.loads((ROOT / "crosscheck.json").read_text())["scenarios"]
INK, GREY, WIRE, RED = "2B2B2B", "66707B", "3A3F45", "C92025"
LAB = G.LABEL
SRC_PAPER = "Madadi et al. 2013, IEEE CIMSim, doi 10.1109/CIMSim.2013.41"
L9 = "Performance Evaluation, lecture 9: Statistical Tools in Performance Evaluation"

d = Deck(TEMPLATE)
CUR = {}
BACKUP = []


# ---- text with markup: **bold**, !!red bold!!, ~italic~, _{sub}, ^{sup} (as in the C8 talk) --------------------------
MATH = re.compile(r"(\*\*.+?\*\*|!!.+?!!|~.+?~|_\{.+?\}|\^\{.+?\})")


def _runs(p, line, pt, color, bold, italic, font="Calibri"):
    for part in MATH.split(line):
        if not part:
            continue
        b, base, it, col = bold, 0, italic, color
        if part.startswith("**"):
            part, b = part[2:-2], True
        elif part.startswith("!!") and part.endswith("!!") and len(part) > 4:
            part, b, col = part[2:-2], True, RED
        elif part.startswith("~") and part.endswith("~") and len(part) > 2:
            part, it = part[1:-1], True
        elif part.startswith("_{"):
            part, base = part[2:-1], -25000
        elif part.startswith("^{"):
            part, base = part[2:-1], 30000
        r = p.add_run()
        r.text = part
        f = r.font
        f.size, f.bold, f.italic, f.name = Pt(pt), b, it, font
        f.color.rgb = RGBColor.from_string(col)
        if base:
            r.font._element.set("baseline", str(base))


def T(s, x, y, w, h, msg, pt=26, color=INK, bold=False, italic=False, align="l", anchor="t"):
    tb = s.shapes.add_textbox(I(x), I(y), I(w), I(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = I(0.08)
    tf.margin_top = tf.margin_bottom = I(0.03)
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    for k, line in enumerate(msg.split("\n")):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
        _runs(p, line, pt, color, bold, italic)
    return tb


PT = 36             # body text (the template is 26.67 in wide, so 36 pt reads like 18 pt)


def say(s, items, x=X0, y=3.95, w=XW, h=8.9, pt=PT, gap=26, color=INK):
    """Lecture text: one item per idea, key terms in red bold; a newline inside an item is a line of the same item."""
    tb = s.shapes.add_textbox(I(x), I(y), I(w), I(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = I(0.08)
    tf.margin_top = tf.margin_bottom = I(0.03)
    first = True
    for item in items:
        parts = item.split("\n")
        for k, line in enumerate(parts):
            para = tf.paragraphs[0] if first else tf.add_paragraph()
            first = False
            para.space_after = Pt(gap if k == len(parts) - 1 else 2)
            _runs(para, line, pt, color, False, False)
    return tb


def credit(s, x, y, w, msg):
    T(s, x, y, w, 0.55, msg, 20, GREY, italic=True)


def img(s, name, x, y, w, h, align="c", valign="t", cred=None):
    path = HERE / "figs" / f"{name}.png"
    pw, ph = Image.open(path).size
    k = min(w / pw, h / ph)
    wi, hi = pw * k, ph * k
    xi = x + {"l": 0, "c": (w - wi) / 2, "r": w - wi}[align]
    yi = y + {"t": 0, "m": (h - hi) / 2, "b": h - hi}[valign]
    s.shapes.add_picture(str(path), I(xi), I(yi), I(wi), I(hi))
    if cred:
        credit(s, xi, yi + hi + 0.05, max(wi, 8.0), cred)
    return xi, yi, wi, hi


def ring(s, x, y, w, h, lw=3.5):
    return rect(s.shapes, x - 0.08, y - 0.08, w + 0.16, h + 0.16, None, RED, lw, 0.0)


def eq(s, latex, x, y, k=2.7, maxw=None, color=INK):
    """A typeset equation: Office Math in the pptx (editable), its LaTeX picture in the PDF. Returns its height."""
    E = P.E
    png, ew, eh = E.eq_image(latex, color)
    k *= 2.3
    if maxw:
        k = min(k, maxw / ew)
    if N.STATIC:
        s.shapes.add_picture(str(png), I(x), I(y), I(ew * k), I(eh * k))
    else:
        E.eq_shape(s, latex, x, y, ew * k, eh * k, 10 * k, color, png)
    return eh * k


def page(title, note, src=None):
    s = d.content(title, "", note=note, src=src)
    size = 54
    while size > 40 and N.text_w(title, size, bold=True) > XW - 0.2:
        size -= 2
    for r in s.shapes.title.text_frame.paragraphs[0].runs:
        r.font.size = Pt(size)
    A = N.Anim(s).start()
    d.timing[s.slide_id] = lambda sl, w=A.write: no_transition(w(sl) or sl)
    CUR["A"] = A
    return s, A


def no_transition(sl):
    for el in sl._element.findall(qn("p:transition")):
        el.getparent().remove(el)


def fx(sh, kind="fade", t=0.0, dur=0.4):
    return CUR["A"].fx(sh, kind, t, dur)


def chart(fn, *a, x=None, y=3.85, w=None, h=8.75):
    x = X0 + 9.4 if x is None else x
    w = X1 - x if w is None else w
    fn(CUR["A"], x, y, w, h, *a)


def table(s, x, y, colw, head, rows, pt=26, rh=0.72, align=None, clicks=None, hpt=None):
    """A line-art table of text boxes (editable): bold header, a rule under it, hairlines between rows. Cells take
    the text markup (!!red!!). clicks = list of row counts that appear on successive clicks after the static rows."""
    align = align or ["l"] + ["r"] * (len(head) - 1)
    xs = [x]
    for c in colw[:-1]:
        xs.append(xs[-1] + c)
    W = sum(colw)
    for j, hd in enumerate(head):
        T(s, xs[j], y, colw[j], rh, hd, hpt or pt - 2, GREY, bold=True, align=align[j], anchor="m")
    poly(s.shapes, [(x, y + rh), (x + W, y + rh)], ec=INK, lw=2.0, closed=False)
    groups, k = [], 0
    if clicks:
        static = len(rows) - sum(clicks)
        bounds = [static] + [static + sum(clicks[:i + 1]) for i in range(len(clicks))]
    for i, row in enumerate(rows):
        yy = y + rh * (i + 1)
        tgt = s
        if clicks and i >= bounds[0]:
            gi = next(g for g in range(len(clicks)) if i < bounds[g + 1])
            if gi == len(groups):
                CUR["A"].click()
                groups.append(G.N._group(s.shapes, f"rows {gi + 1}"))
                CUR["g"] = groups[-1].__enter__()
            tgt = CUR["g"]
        for j, cell in enumerate(row):
            T(tgt, xs[j], yy, colw[j], rh, cell, pt, INK, bold=(j == 0), align=align[j], anchor="m")
        poly(tgt.shapes, [(x, yy + rh), (x + W, yy + rh)], ec="BDBDBD", lw=1.2, closed=False)
        if clicks and i >= bounds[0] and (i + 1 in bounds[1:]):
            groups[-1].__exit__(None, None, None)
            fx(CUR["g"])
    return rh * (len(rows) + 1)


# ---- code excerpts in a dark IDE panel (VS Code Dark+ colours), read from the source files ----------------------------
from pptx.enum.shapes import MSO_SHAPE  # noqa: E402

MONO = "Consolas"
CODE_BG, BAR_BG, GUTTER, FG = "1E1E1E", "2D2D2D", "858585", "D4D4D4"
CTRL = set("if elif else for while return yield break continue in not and or is".split())
DECL = set("def class lambda nonlocal import from with as".split())
CONST = {"True", "False", "None"}
TOK = re.compile(r'("[^"]*"|\'[^\']*\'|#.*$|\d[\d_.]*|[A-Za-z_][A-Za-z_0-9]*|\s+|.)')
CW = 0.602 / 72                     # advance of a monospace character per point (DejaVu Sans Mono in the PDF)


def tok_colour(tok, nxt):
    if tok[:1] in "\"'":
        return "CE9178"
    if tok.startswith("#"):
        return "6A9955"
    if tok[:1].isdigit():
        return "B5CEA8"
    if tok in CTRL:
        return "C586C0"
    if tok in DECL or tok in CONST:
        return "569CD6"
    if re.match(r"[A-Za-z_]", tok):
        return "DCDCAA" if nxt == "(" else "9CDCFE"
    return FG


def excerpt(fname, spec):
    src = (ROOT / fname).read_text().split("\n")
    rows = []
    for item in spec:
        if item == "...":
            rows.append((None, "⋮"))
            continue
        a, b = item if isinstance(item, tuple) else (item, item)
        for n in range(a, b + 1):
            rows.append((n, re.sub(r"\s{2,}#\s.*$", "", src[n - 1]).rstrip()))
    ind = min(len(l) - len(l.lstrip()) for n, l in rows if n and l.strip())
    return [(n, l[ind:] if n else "    ⋮") for n, l in rows]


def code(s, x, y, rows, pt, fname):
    """An editor panel: a tab bar with the file name, line numbers, Dark+ syntax colours. Returns the line positions."""
    lh = pt * 1.18 / 72
    w = 1.2 + max(len(l) for _, l in rows) * pt * CW + 0.4
    bar = 0.55
    h = bar + len(rows) * lh + 0.3
    rect(s.shapes, x, y, w, h, CODE_BG, None, 0, 0.0)
    rect(s.shapes, x, y, w, bar, BAR_BG, None, 0, 0.0)
    tw = N.text_w(fname, 20) + 0.7
    rect(s.shapes, x, y, tw, bar, CODE_BG, None, 0, 0.0)
    T(s, x + 0.1, y, tw - 0.1, bar, fname, 20, FG, anchor="m")
    T(s, x + tw, y, w - tw - 0.15, bar, "excerpt, real line numbers", 18, GUTTER, italic=True, align="r", anchor="m")
    pos, allrows = {}, []
    for i, (n, line) in enumerate(rows):
        yy = y + bar + 0.15 + i * lh
        allrows.append((n, yy, yy + lh))
        if n:
            T(s, x + 0.05, yy, 0.9, lh, str(n), max(18, pt - 4), GUTTER, align="r", anchor="m")
            pos[n] = (yy, yy + lh)
        tb = s.shapes.add_textbox(I(x + 1.15), I(yy), I(w - 1.2), I(lh))
        tf = tb.text_frame
        tf.word_wrap = True                       # a non-wrapping box grows from its centre in LibreOffice
        tf.auto_size = MSO_AUTO_SIZE.NONE
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        toks = TOK.findall(line)
        for j, tok in enumerate(toks):
            nxt = next((t_ for t_ in toks[j + 1:] if not t_.isspace()), "")
            r = p.add_run()
            r.text = tok
            f = r.font
            f.size, f.name = Pt(pt), MONO
            f.italic = tok.startswith("#")
            f.color.rgb = RGBColor.from_string(GUTTER if not n else tok_colour(tok, nxt))
    return pos, allrows, (x, y, w, h)


LBL_H = 1.0
DIM = 0.72                          # how much the lines outside the current step are greyed out


def dim_rest(s, x, w, allrows, keep, k):
    """Dark see-through bars over every code line outside this step, so the eye goes to the bracketed lines."""
    runs, cur = [], None
    for n, a, b in allrows:
        if n in keep:
            cur = None
        elif cur:
            cur[1] = b
        else:
            cur = [a, b]
            runs.append(cur)
    with G.N._group(s.shapes, f"dim {k}") as g:
        for a, b in runs:
            rect(g.shapes, x + 0.02, a, w - 0.04, b - a, CODE_BG, None, 0, 0.0, alpha=DIM)
    return g


def code_slide(title, fname, spec, steps, note, pt=22):
    """Code on the left; each click adds a red curly bracket beside some lines and an arrow to its explanation.
    steps = [(lines, label)], label with markup, two short lines."""
    s, A = page(title, note)
    rows = excerpt(fname, spec)
    pos, allrows, (x, y, w, h) = code(s, X0, 3.75, rows, pt, fname)
    prev = None
    bx = x + w + 0.12
    lx = bx + 1.2
    spans = [(min(pos[n][0] for n in ln), max(pos[n][1] for n in ln)) for ln, _ in steps]
    want = [(a + b) / 2 for a, b in spans]
    ys = []
    for m in want:                                  # labels keep their line height where they can, never overlap
        ys.append(max(m, ys[-1] + LBL_H + 0.12) if ys else m)
    lim = Y1 - LBL_H / 2
    for i in range(len(ys) - 1, -1, -1):
        cap = lim if i == len(ys) - 1 else ys[i + 1] - LBL_H - 0.12
        ys[i] = min(ys[i], cap)
    for k, ((ln, lab), (a, b), m, ly) in enumerate(zip(steps, spans, want, ys), 1):
        A.click()
        if not N.STATIC:            # the greying only lives between clicks; the PDF shows the code in full
            if prev is not None:
                fx(prev, "out", 0, 0.3)
            keep = {n for n in pos if ln[0] <= n <= ln[-1]}
            prev = dim_rest(s, x, w, allrows, keep, k)
            fx(prev, "fade", 0, 0.3)
        with G.N._group(s.shapes, f"step {k}") as g:
            br = g.shapes.add_shape(MSO_SHAPE.RIGHT_BRACE, I(bx), I(a + 0.02), I(0.36), I(max(b - a - 0.04, 0.25)))
            br.fill.background()
            br.line.color.rgb = RGBColor.from_string(RED)
            br.line.width = Pt(3)
            br.shadow.inherit = False
            xm = bx + 0.75
            pts = [(bx + 0.4, m), (lx - 0.05, m)] if abs(ly - m) < 0.03 else \
                [(bx + 0.4, m), (xm, m), (xm, ly), (lx - 0.05, ly)]
            poly(g.shapes, pts, ec=RED, lw=2.5, closed=False, head=True)
            T(g, lx, ly - LBL_H / 2, X1 - lx + 0.6, LBL_H, f"!!{k}  !!" + lab, 28, INK, anchor="m")
        fx(g)
    return s


def clock(m):
    return G.clock(m)


cur, pap = SC["Current"], R["paper"]
wcur, hcur = cur["wait_Q2"]
rho2, lam = R["formula"][0]["rho"], R["formula"][0]["lam"]
co = R["cost"]
ch = R["chi2"]
VP, VS, PR = ST["vs_paper"], ST["vs_simpy"], {(p["a"], p["b"]): p for p in ST["paired"]}
IND, CLT, CU = ST["independence"], ST["clt"], ST["customers"]
rr = R["reps"]


def pv(p):
    return "< 0.001" if p < 0.001 else f"{p:.3f}"


def pt_(p):
    return "p < 0.001" if p < 0.001 else f"p = {p:.2f}"


# ======================================================================================================================
# Farah: the paper and its data (1-8)
# ======================================================================================================================
d.cover("Modeling and Simulation\nof a Bank Queuing\nSystem",
        [("Replicating Madadi et al. 2013 and analysing it statistically", 28, INK, True),
         ("Performance Evaluation  ·  Mini-project  ·  AIU", 24, GREY),
         ("Farah  ·  Abdallah  ·  Ahmed  ·  December 2026", 24, INK, True)],
        note="Good morning. Our mini-project is the paper Modeling and Simulation of a Bank Queuing System. We rebuilt "
             "its simulation in Python, checked it, and analysed the results with graphs and hypothesis tests. I am "
             "Farah and I present the paper. Abdallah shows our simulator, and Ahmed presents the results.")

s, A = page("Outline of the talk", "We have six parts: the paper's problem, the model and its data, our simulator, how "
                                   "we checked it, and then the results, first as graphs and then as hypothesis tests.")
say(s, ["!!Outline!!", "1   Motivation", "2   The model and its data", "3   Our simulator", "4   Checking the simulator",
        "5   Results in graphs", "6   Results in hypothesis tests"], y=4.0, w=12.2, pt=40, gap=22)
say(s, ["!!Main sources!!", "Madadi et al., IEEE CIMSim 2013\n~the paper~", "Lecture 9\n~statistical tools~",
        "Law 2015, Ch. 9 and 10\n~output analysis~"], x=X0 + 12.6, y=4.0, w=XW - 12.6, pt=40, gap=26)

s, A = page("1  Motivation: customers wait forty minutes",
            "The paper studies one bank branch in Malaysia. This is its Table 2: customers wait 39.47 minutes on "
            "average for a counter, and both counters are busy about eighty percent of the time. The manager wanted a "
            "shorter wait at a low cost. So which change helps most?", src=SRC_PAPER + ", Table II")
say(s, ["!!Bank:!!  one branch\nJohor Bahru, Malaysia", "!!Problem:!!  mean wait\n39.47 min in Q2",
        "!!Manager:!!  shorter wait\nat a low cost", "!!Question:!!  which change\nhelps most"], w=8.6, pt=PT, gap=30)
bx = img(s, "paper_tab2", X0 + 9.4, 4.2, X1 - X0 - 9.4, 7.2, cred="Madadi et al. 2013, Table II: outputs of the "
                                                                   "current configuration")
ring(s, bx[0] + 0.005 * bx[2], bx[1] + 0.705 * bx[3], 0.99 * bx[2], 0.095 * bx[3])

s, A = page("1  Motivation: what the authors did",
            "The authors observed the bank for one day, fitted distributions, and built the model in the commercial "
            "package WITNESS, shown here. It gave 129 customers against 134 real ones. Then they tested four changes "
            "with five runs each and chose alternative four.", src=SRC_PAPER + ", Figure 3")
say(s, ["!!Observe:!!  one working day", "!!Fit:!!  distributions, χ² test", "!!Model:!!  WITNESS package",
        "!!Validate:!!  129 vs 134 customers", "!!Experiment:!!  4 changes\n5 runs each", "!!Decide:!!  alternative IV"],
    w=8.9, pt=PT, gap=24)
img(s, "paper_fig3", X0 + 9.6, 4.3, X1 - X0 - 9.6, 7.6, cred="Madadi et al. 2013, Figure 3: their model in WITNESS")

s, A = page("1  Motivation: what the paper leaves open",
            "This is the paper's result, the mean wait of each alternative. Each value comes from only five runs, with "
            "no interval and no test, so we cannot tell if 9.07 and 9.89 minutes really differ. The new counter's speed "
            "and the cost are not given either. So we rebuilt the model, ran a hundred days per alternative, and "
            "tested the results.", src=SRC_PAPER + ", Figure 5")
say(s, ["!!5 runs:!!  no interval\nno hypothesis test", "!!New counter:!!\nspeed not given",
        "!!Cost:!!  named, not measured", "!!Our goal:!!  rebuild, check\n100 days, then test"], w=8.6, pt=PT, gap=30)
img(s, "paper_fig5", X0 + 9.4, 4.2, X1 - X0 - 9.4, 7.6,
    cred="Madadi et al. 2013, Figure 5: mean wait in Q2 per alternative, 5 runs each")

s, A = page("2  The model: customers, lines and counters",
            ["This is the bank. Customers take a ticket until half past four. Type one is deposits and transfers, type "
             "two is prime-account customers, who are called first. Both wait in Q2 for counter 2 or counter 3.",
             "Type three customers want information and go to the table until 12:15, then join Q2. Counter 2 closes at "
             "five and breaks down about every three hours; counter 3 stays until the bank is empty."],
            src=SRC_PAPER + ", Figure 1")
chart(G.bank, x=X0, y=3.85, w=XW, h=8.4)

s, A = page("2  The model: input data",
            "These are the inputs measured in that one day: exponential gaps for types one and three, a uniform gap "
            "for type two, exponential service at the counters, and about ten minutes at the table.",
            src=SRC_PAPER + ", sections IV to VI")
table(s, X0, 4.0, [11.5, 5.5, 6.0], ["", "Mean time", "Distribution"],
      [["Type 1  deposit, transfer, new account", "every 3.89 min", "Exp(3.89)"],
       ["Type 2  prime account, served first", "every 34 ± 5 min", "U(29, 39)"],
       ["Type 3  information", "every 29.62 min", "Exp(29.62)"],
       ["Counter 2  open to 17:00", "6.7 min", "Exp(6.7)"],
       ["Counter 3  open to the end", "7.14 min", "Exp(7.14)"],
       ["Service table  open to 12:15", "10 ± 0.5 min", "U(9.5, 10.5)"]], pt=30, rh=1.05)

s, A = page("2  Input data: the chi-squared test",
            f"Are the arrivals really exponential? The bars compare the paper's observed counts with the counts an "
            f"exponential distribution expects. The chi-squared statistic is {ch['total']:.2f}, the same as the "
            f"paper's, and below the critical value 12.59 for six degrees of freedom. So we keep the null hypothesis: "
            f"the arrivals are exponential. Now Abdallah will show our simulator.",
            src=SRC_PAPER + ", Table I; bank_sim.chi_squared")
say(s, ["!!H₀:!!  gaps ~ Exp(3.89)", f"!!χ²₀ = {ch['total']:.2f}!!\ncritical 12.59, 6 d.f.",
        "!!Result:!!  keep H₀\narrivals are exponential"], w=8.6, pt=PT, gap=30)
chart(G.chi2)

# ======================================================================================================================
# Abdallah: our simulator and how we checked it (9-18)
# ======================================================================================================================
s, A = page("3  Our simulator: the event loop",
            ["Thank you Farah. Our simulator is a discrete-event simulation in plain Python. Future events wait in a "
             "list sorted by time; we take the earliest and the clock jumps to it.",
             "An arrival joins a line, a departure frees a counter, a breakdown or repair switches counter 2, and a "
             "closing time shuts something. After each event every free counter calls the next customer, type two "
             "first. We repeat until the bank is empty."])
chart(G.loop, x=X0, y=3.85, w=XW, h=8.6)

code_slide("3  Code: the event list and the clock", "bank_sim.py",
           [(83, 86), "...", (149, 150), "...", (155, 157), "...", (159, 167), "...", 193],
           [((83, 86), "!!Book!!  an event\nin a heap sorted by time"), ((150, 155), "!!Pop!!  the earliest\nthe clock jumps to it"),
            ((159, 164), "!!Arrival!!  joins\nQ3, prime line or Q2"), ((165, 167), "!!Next arrival!!\nonly before 16:30"),
            ((193,), "!!Dispatch:!!  free\ncounters call")],
           ["This is the heart of the code, shortened, with its real line numbers.",
            "One. push books an event on a heap, so the earliest is always on top.",
            "Two. The loop pops the earliest event and the clock jumps to its time.",
            "Three. An arrival joins its line: the table line, the priority line, or Q2.",
            "Four. It books the next arrival of its type, but only before 16:30.",
            "Five. Then every free counter calls the next customer."])

code_slide("3  Code: who is called next", "bank_sim.py",
           [(118, 131), "...", (142, 146)],
           [((122, 126), "!!Broken!!  while busy\ngoes down when free"),
            ((127, 128), "!!Type 2 first!!\nthe wait is recorded"),
            ((129, 131), "!!Service!!  drawn\ndeparture booked"),
            ((143, 146), "!!Free counters!!\nin random order")],
           ["This function decides who is served next.",
            "One. A counter that broke down during a service goes down now that it is free, for twelve minutes.",
            "Two. Prime-account customers are taken first, otherwise the first in Q2, and the wait from the ticket to "
            "this call is recorded. It is the number the whole study is about.",
            "Three. The service time is drawn and the departure is booked.",
            "Four. Free counters call in random order, as in a real branch."])


def event_log(key, seed):
    """Run one day and record the kind of every event the loop takes (bank_sim itself is not changed)."""
    log, real = [], B.heapq

    class H:
        heappush = staticmethod(real.heappush)

        @staticmethod
        def heappop(h):
            e = real.heappop(h)
            log.append(e)
            return e
    B.heapq, tr = H, []
    try:
        B.simulate(B.SCENARIOS[key], seed, trace=tr)
    finally:
        B.heapq = real
    return list(zip(log, tr))


names = [c[0] for c in B.SCENARIOS["Current"]["counters"]]
EV = event_log("Current", 59)
W0, W1 = 30, 44
STATE = {"busy": "serving", "idle": "free", "down": "!!down!!", "closed": "closed"}


def ev_name(kind, data):
    return {"arr": lambda: f"arrival, type {data}", "dep": lambda: f"{names[data]} finishes",
            "fail": lambda: f"!!{names[data]} breaks down!!", "repair": lambda: f"{names[data]} repaired",
            "tdep": lambda: "table finishes", "close": lambda: "closing"}[kind]()


trows = [[clock(t), ev_name(kind, data), str(sn[1]), STATE[sn[3][0]], STATE[sn[3][1]], STATE.get(sn[4], "")]
         for (t, _, kind, data), sn in EV[W0:W1 + 1]]
assert "breaks down" in trows[0][1] and any("repaired" in r[1] for r in trows[5:10])
s, A = page("3  Example: one morning, event by event",
            [f"Here is the loop on one real day, day 59, from {trows[0][0]} to {trows[-1][0]}. Each row is one event "
             f"and the bank right after it.",
             f"At {trows[0][0]} counter 2 breaks down and goes down at once; counter 3 serves alone, including a "
             f"prime-account customer.",
             "Twelve minutes after the breakdown counter 2 is repaired and both counters serve again.",
             "A type three customer goes to the table, counter 2 breaks down again, and the line Q2 starts to form."],
            src="bank_sim.py, current bank, seed 59, computed at build time")
table(s, X0, 3.75, [2.6, 8.6, 2.4, 3.6, 3.6, 2.2], ["clock", "event", "Q2", "Counter 2", "Counter 3", "table"],
      trows, pt=24, rh=0.535, align=["l", "l", "r", "r", "r", "r"], clicks=[5, 5, 5])

code_slide("3  Code: same customers, many days", "bank_sim.py",
           [74, "...", 226, (228, 231), "...", 234, 236, "...", 238],
           [((74,), "!!Two streams!!\narrivals and services"), ((228, 231), "!!Interval!!\nmean ± t s ∕ √n"),
            ((236, 238), "!!100 days!!\nseeds 1 to 100")],
           ["Two more pieces turn one day into a statistical study.",
            "One. Each day has one random stream for arrivals and one for services, so every alternative sees the same "
            "customers. These are common random numbers.",
            "Two. ci gives the mean and the half-width of its 95 percent interval with Student's t.",
            "Three. replicate runs a hundred days and reports every output this way."], pt=20)

s, A = page("4  Verification: the M/M/m special case",
            "Does the code do what the model says? With shifts, priority, breakdowns and the table switched off, the "
            "bank is a plain M/M/m queue with an exact formula, Erlang-C. In all five test cases the formula falls "
            "inside our 95 percent interval, on the dashed line.", src="results.json, verification")
say(s, ["!!Switch off:!!  shifts, priority\nbreakdowns, table", "!!Compare:!!  Erlang-C\n5 cases, 30 runs each",
        "!!Result:!!  5 of 5 on\nthe line"], w=8.8, pt=PT, gap=30)
chart(G.parity)

code_slide("4  Code: the same bank again in SimPy", "bank_simpy.py",
           [(85, 89), "...", (93, 98)],
           [((85, 89), "!!Wait!!  for a customer\nan alarm, or closing"), ((93, 94), "!!Record!!  the wait"),
            ((95, 98), "!!Serve!!  then loop")],
           ["To check the full bank, we built it a second time with the SimPy library, where every teller is a "
            "process. It shares no code with our simulator and uses other random numbers.",
            "One. A teller waits for a customer, a breakdown alarm, or its closing time, whichever comes first.",
            "Two. It records the customer's wait.",
            "Three. It serves and loops back."], pt=26)

s, A = page("4  Our model against SimPy: two-sample t-test",
            f"Do the two implementations agree? Each bar is a mean with its 95 percent interval, a hundred days each. "
            f"The samples are independent, so we use the two-sample t-test with the null hypothesis that the means are "
            f"equal. Every p-value is above five percent, the smallest {min(VS[k]['p'] for k in G.ORDER):.2f}, so we "
            f"keep it for all six setups. A coding mistake would have to be made twice to survive this.",
            src="stats.json, vs_simpy")
say(s, ["!!H₀:!!  same mean wait", "!!Result:!!  keep H₀\nfor all 6 setups",
        f"!!Smallest p:!!  {min(VS[k]['p'] for k in G.ORDER):.2f}"], w=8.6, pt=PT, gap=30)
chart(G.vs_simpy)

s, A = page("4  Validation: one-sample t-test against the paper",
            f"Does our model reproduce the paper? The dots are our means with 95 percent intervals, the diamonds the "
            f"paper's values. The null hypothesis is that our true mean equals the paper's. The current bank matches, "
            f"p {VP['Current']['p']:.2f}, and so does training. Every setup with a third counter is rejected: our waits "
            f"are about half of the paper's.", src="stats.json, vs_paper; paper Tables II to VII")
say(s, [f"!!Current:!!  match\np = {VP['Current']['p']:.2f}", f"!!Training:!!  match\np = {VP['I']['p']:.2f}",
        "!!3 counters:!!  rejected\nours about half"], w=8.6, pt=PT, gap=30)
chart(G.vs_paper)

nc = R["new_counter_speed"]
s, A = page("4  Why the three-counter results differ",
            f"Why half? The paper never gives the new counter's speed; we assumed 6.92 minutes, the mean of the other "
            f"two. With a slower new teller the wait grows, and at twelve minutes per customer we get "
            f"{nc['12.0'][0]:.1f} minutes, right at the paper's 9.07. The ranking does not change. Now Ahmed presents "
            f"the results.", src="results.json, new_counter_speed")
say(s, ["!!Unknown:!!  new counter\nspeed", "!!We assumed:!!  6.92 min", f"!!At 12 min:!!  {nc['12.0'][0]:.1f} min"
        "\nthe paper's 9.07", "!!Ranking:!!  unchanged"], w=8.8, pt=PT, gap=30)
chart(G.speed)

# ======================================================================================================================
# Ahmed: the results (19-31)
# ======================================================================================================================
s, A = page("5  Scatter diagrams: what is one observation",
            [f"Thank you Abdallah. First, what counts as one observation? A scatter diagram plots each value against "
             f"the next. Customers one after another lie on a line: r one is {IND['r1_cust_day']:.2f}. They wait "
             f"together, so they are not independent.",
             f"Days one after another are scattered: r one is {IND['r1_days']:.2f}, inside the bound "
             f"{IND['bound']:.2f}. Days are independent, so every interval and test from here uses the hundred daily "
             f"means."], src=L9 + ", scatter diagrams; stats.json, independence")
say(s, [f"!!Customers:!!\nr₁ = {IND['r1_cust_day']:.2f}, linked", f"!!Days:!!\nr₁ = {IND['r1_days']:.2f}, independent",
        "!!So:!!  one day =\none observation"], w=6.9, pt=PT, gap=34)
chart(G.scatter2, x=X0 + 7.2, y=4.2, h=8.4)

s, A = page("5  Histogram of 100 days and the mean",
            f"The hundred daily means of the current bank, in ten bins. Days range from "
            f"{ST['days']['Current']['min']:.0f} to {ST['days']['Current']['max']:.0f} minutes and are skewed. By the "
            f"central limit theorem their mean is still close to normal, so the interval holds: {CLT['mean']:.1f} plus "
            f"or minus {CLT['hw']:.1f} minutes, the bracket at the top.",
            src=L9 + ", histograms; stats.json, clt")
say(s, [f"!!Days:!!  {ST['days']['Current']['min']:.0f} to {ST['days']['Current']['max']:.0f} min\nskewed right",
        f"!!Mean:!!  {CLT['mean']:.1f} ± {CLT['hw']:.1f} min", "!!Paper:!!  39.47, inside"], w=8.8, pt=PT, gap=30)
chart(G.clt)

s, A = page("5  Time series plot: the line over the day",
            f"The length of Q2 through the day, averaged over a hundred days. Today the line grows all day, because two "
            f"counters are {100 * rho2:.0f} percent busy, and only shrinks after the tickets stop at 16:30. Training "
            f"slows it, III.b helps only until one o'clock, and with three counters all day the line stays near two "
            f"people.", src=L9 + ", time series plots; results.json, profile")
say(s, ["!!Today:!!  grows until 16:30", f"!!Two counters:!!\n{100 * rho2:.0f}% busy",
        "!!IV:!!  stays near 2"], w=8.6, pt=PT, gap=30)
chart(G.profile)

c0, c4 = CU["Current"], CU["IV"]
s, A = page("5  Histograms of every wait",
            f"Every customer's wait, {c0['n']:,} customers for the current bank. Both histograms are skewed: today the "
            f"mean is {c0['mean']:.0f} minutes but the median only {c0['median']:.0f}, and {100 * c0['over15']:.0f} "
            f"percent wait over fifteen minutes. With alternative four, {100 * c4['hist']['rel'][0]:.0f} percent wait "
            f"under ten minutes and only {100 * c4['over15']:.0f} percent over fifteen.",
            src=L9 + ", numerical summaries and histograms; stats.json, customers")
table(s, X0, 3.9, [3.4, 2.7, 2.6], ["", "Current", "IV"],
      [["mean", f"{c0['mean']:.1f}", f"{c4['mean']:.1f}"], ["median", f"{c0['median']:.1f}", f"{c4['median']:.1f}"],
       ["s", f"{c0['s']:.1f}", f"{c4['s']:.1f}"], ["IQR", f"{c0['iqr']:.1f}", f"{c4['iqr']:.1f}"],
       ["skewness", f"{c0['skew']:.2f}", f"{c4['skew']:.2f}"],
       ["over 15 min", f"!!{100 * c0['over15']:.0f}%!!", f"!!{100 * c4['over15']:.0f}%!!"]], pt=28, rh=0.82)
say(s, ["!!Mean ≫ median:!!\nskewed right"], y=3.9 + 0.82 * 7 + 0.35, w=8.8, pt=PT)
chart(G.wait_hist)

s, A = page("5  Box plots: six alternatives, 100 days each",
            "Each box is the hundred daily means of one alternative: lowest, quartiles, median and highest. The grey "
            "diamond is the paper's five-run mean. The current bank and III.b vary a lot. The three setups with a third "
            "counter all day are low and stable, and their boxes overlap, so we need a test to rank them.",
            src=L9 + ", box plots; stats.json, days")
say(s, ["!!Current, III.b:!!\nhigh and unstable", "!!II, III.a, IV:!!\nlow and stable", "!!Overlap:!!  needs a test"],
    w=8.8, pt=PT, gap=30)
chart(G.boxes)

pc, p2, p3, p4 = PR[("Current", "I")], PR[("II", "IIIa")], PR[("I", "II")], PR[("IIIa", "IIIb")]
s, A = page("6  Paired t-test: which changes matter",
            f"Which changes really matter? Day i has the same customers in every alternative, so we test the daily "
            f"differences with the paired t-test. An interval that crosses zero means no significant difference. "
            f"Training saves {pc['dbar']:.0f} minutes and the third counter another {p3['dbar']:.0f}, both p below "
            f"0.001. Keeping counter one all afternoon saves {-p4['dbar']:.0f} more. But removing the table changes "
            f"nothing, p {p2['p']:.3f}, and III.a and IV are identical every day. So II and IV wait the same, and cost "
            f"decides.", src="stats.json, paired")
say(s, [f"!!Training:!!  −{pc['dbar']:.0f} min\np < 0.001", f"!!3rd counter:!!  −{p3['dbar']:.0f} min\np < 0.001",
        f"!!No table:!!  −{-p2['dbar']:.1f} min\np = {p2['p']:.3f}, no difference", "!!III.a = IV:!!  every day"],
    w=8.8, pt=PT, gap=24)
chart(G.diffs)

f5 = ST["five_days"]
s, A = page("6  How many days are enough",
            f"The paper used five runs. With five of our days the interval is plus or minus {rr[0]['hw']:.0f} minutes; "
            f"with a hundred it is plus or minus {rr[-1]['hw']:.0f}. With five days even the paired test cannot tell II "
            f"from III.a, p {f5['p']:.2f}. So the paper could not rank its close alternatives.",
            src="results.json, reps; stats.json, five_days")
say(s, ["!!Paper:!!  5 runs", f"!!5 days:!!  ± {rr[0]['hw']:.0f} min", f"!!100 days:!!  ± {rr[-1]['hw']:.0f} min",
        "!!Too few:!!  to rank\nclose alternatives"], w=8.8, pt=PT, gap=30)
chart(G.reps)

g_ = R["growth"]
s, A = page("6  More customers",
            f"What if the bank gets busier? With ten and twenty percent more customers the current bank goes from "
            f"{wcur:.0f} to {g_['Current']['1.2'][0]:.0f} minutes, while alternative four only goes to "
            f"{g_['IV']['1.2'][0]:.0f}. The recommendation holds.", src="results.json, growth")
say(s, ["!!Arrivals:!!  + 10% and + 20%", f"!!Current:!!  {wcur:.0f} → {g_['Current']['1.2'][0]:.0f} min",
        f"!!IV:!!  {SC['IV']['wait_Q2'][0]:.0f} → {g_['IV']['1.2'][0]:.0f} min"], w=8.6, pt=PT, gap=30)
chart(G.growth)

s, A = page("6  Staff time and waiting",
            f"Since II and IV wait the same, cost decides. Today the bank pays {co['Current']['teller_h']:.0f} staff "
            f"hours a day and customers wait {co['Current']['wait_h']:.0f} hours. Alternative four adds "
            f"{co['IV']['teller_h'] - co['Current']['teller_h']:.0f} staff hours and removes "
            f"{co['Current']['wait_h'] - co['IV']['wait_h']:.0f} hours of waiting. II waits the same but pays more for "
            f"the table. So we agree with the paper: alternative four.", src="results.json, cost")
say(s, ["!!Same wait:!!  II and IV", "!!Fewer hours:!!  IV\nno table", "!!Choice:!!  IV, as the paper"],
    w=8.6, pt=PT, gap=30)
chart(G.cost)

s, A = page("Live demo: try it yourself",
            "We also built a version that runs in any browser. You pick an alternative, change the tellers, the table "
            "or the number of customers, play one day, or run a hundred days. Let me show it. If the network fails, "
            "the same demo is in the repository as a video.", src="github.com/ahmedislamfarouk/bank-queue-simulation")
say(s, ["!!Open:!!  ahmedislamfarouk.github.io\n/bank-queue-simulation", "!!Play one day:!!  watch the line",
        "!!Run 100 days:!!  mean ± interval", "!!Change:!!  tellers, table\ncustomers, breakdowns"],
    w=8.8, pt=34, gap=28)
img(s, "web", X0 + 9.3, 3.95, X1 - X0 - 9.3, 8.4, cred="The browser version, current bank, day 59")

s, A = page("Summary", "To conclude. The input data pass the chi-squared test, our simulator matches the exact formula, "
                       "SimPy and the paper's current bank. One day is one observation. A third counter cuts the wait "
                       "from about forty to five minutes, II and IV cannot be told apart, so the cheaper IV wins. And "
                       "five runs are too few to rank close alternatives. Thank you.")
say(s, [f"!!Input:!!  χ² = {ch['total']:.2f} < 12.59, exponential arrivals",
        "!!Checked:!!  Erlang-C 5 of 5, SimPy agrees for all 6",
        f"!!Validated:!!  current bank, p = {VP['Current']['p']:.2f}",
        f"!!Observation:!!  one day, r₁ = {IND['r1_days']:.2f}",
        f"!!Third counter:!!  {wcur:.0f} → {SC['IV']['wait_Q2'][0]:.0f} min, p < 0.001",
        "!!II vs IV:!!  same wait, so cost picks IV",
        f"!!5 runs:!!  ± {rr[0]['hw']:.0f} min, too few"], y=4.0, pt=42, gap=24)

s, A = page("References", "These are our sources.")
text(s, X0, Y0 - 0.2, XW, 8.6,
     ["N. Madadi, A. H. Roudsari, K. Y. Wong, M. R. Galankashi, “Modeling and Simulation of a Bank Queuing System,” "
      "Proc. 5th Int. Conf. CIMSim, IEEE, 2013, pp. 209–215.",
      "Performance Evaluation lecture notes, lecture 9 “Statistical Tools in Performance Evaluation” and lectures 4, 5 "
      "and 7, Alamein International University, 2026.",
      "A. M. Law, Simulation Modeling and Analysis, 5th ed., McGraw-Hill, 2015, Ch. 9 and 10.",
      "D. C. Montgomery, G. C. Runger, Applied Statistics and Probability for Engineers, 7th ed., Wiley, 2018, Ch. 9 "
      "and 10.",
      "SimPy 4, process-based discrete-event simulation for Python, simpy.readthedocs.io.",
      "Our code, report and interactive version: github.com/ahmedislamfarouk/bank-queue-simulation."],
     size=28, gap=22, bullets=True)

d.cover("Thank you\nQuestions", [("Modeling and Simulation of a Bank Queuing System", 26, INK, True),
                                 ("Farah  ·  Abdallah  ·  Ahmed", 22, GREY)],
        note="Thank you. We are happy to take questions.")

# ======================================================================================================================
# backup
# ======================================================================================================================
s, A = page("Backup: rules the paper leaves open",
            "Rules we had to choose: the new counter at 6.92 minutes, breakdowns every 180 minutes on average for twelve "
            "minutes, no interrupted service, the table line joins Q2 at 12:15, and common random numbers.")
say(s, ["!!New counter:!!  6.92 min, the mean\nof the two measured counters", "!!Breakdowns:!!  Exp, mean 180 min\nrepair 12 min",
        "!!No interruption:!!  a busy counter\nfinishes, then goes down", "!!At 12:15:!!  the table line joins Q2",
        "!!Common random numbers:!!\nsame customers in every alternative"], w=XW, pt=40, gap=30)
BACKUP.append(s.slide_id)

s, A = page("Backup: the queue measures we use",
            "Utilisation is the share of time a counter is busy; Little's law links queue length and wait; Erlang-C "
            "gives the exact mean wait of M/M/m, which we use to verify the code.")
yy = 4.0
for lab, ltx in (("!!Utilisation!!", r"\rho=\frac{\lambda\,T_s}{m}"), ("!!Little's law!!", r"L_q=\lambda\,T_w"),
                 ("!!M/M/m, Erlang-C!!", r"T_w=\frac{E_C(m,\lambda T_s)\,T_s}{m\,(1-\rho)}")):
    say(s, [lab], y=yy, w=10.5, pt=PT)
    yy += 0.75
    yy += eq(s, ltx, X0 + 0.4, yy, 2.8, 10.0) + 0.55
BACKUP.append(s.slide_id)

rows = [[r["cls"].replace("-", "–"), f"{r['p']:.3f}", f"{r['expected']:.2f}", f"{r['observed']}", f"{r['chi']:.3f}"]
        for r in ch["rows"]]
s, A = page("Backup: the chi-squared test worked out",
            f"The {ch['n']} gaps in eight classes: probability, expected count n p, observed count and each class's "
            f"share of the statistic. The sum is {ch['total']:.3f}, the paper's 10.958.", src=SRC_PAPER + ", Table I")
table(s, X0, 3.9, [3.4, 4.4, 4.4, 4.0, 4.6], ["class (min)", "p_{i}", "E_{i} = n p_{i}", "O_{i}", "(O − E)² / E"],
      rows + [["total", "", "", f"{ch['n']}", f"!!{ch['total']:.2f}!!"]], pt=26, rh=0.74,
      align=["l", "r", "r", "r", "r"])
BACKUP.append(s.slide_id)

trs = [[LAB[k], f"{VP[k]['mu0']:.2f}", f"{VP[k]['mean']:.2f}", f"{VP[k]['t']:+.2f}", pv(VP[k]["p"]),
        f"{VS[k]['simpy']:.2f}", f"{VS[k]['t']:+.2f}", pv(VS[k]["p"])] for k in G.ORDER]
s, A = page("Backup: the t-tests in numbers",
            "The one-sample tests against the paper and the two-sample tests against SimPy, a hundred days each, "
            "alpha five percent, critical t 1.98.", src="stats.json")
table(s, X0, 4.0, [2.6, 3.0, 3.0, 2.6, 2.8, 3.0, 2.6, 2.8],
      ["setup", "paper", "ours", "t vs paper", "p", "SimPy", "t vs SimPy", "p"], trs, pt=28, rh=1.0)
BACKUP.append(s.slide_id)

prow = [[f"{LAB[p['a']]} − {LAB[p['b']]}", f"{p['dbar']:+.2f}", f"{p['sd']:.2f}",
         "—" if p["identical"] else f"{p['t']:+.2f}", "—" if p["identical"] else pv(p["p"]),
         "identical" if p["identical"] else ("!!reject!!" if p["reject"] else "keep H₀")] for p in ST["paired"]]
s, A = page("Backup: the paired t-tests in numbers",
            "The numbers behind the paired-difference chart, a hundred days each, alpha five percent.",
            src="stats.json, paired")
table(s, X0, 4.0, [5.0, 3.4, 3.4, 3.4, 3.4, 3.4], ["pair A − B", "d̄ (min)", "s_{d}", "t_{0}", "p", "decision"],
      prow, pt=30, rh=1.0)
BACKUP.append(s.slide_id)

s, A = page("Backup: formula or simulation",
            f"The steady-state M/M/2 formula says {R['formula'][0]['Tw']:.0f} minutes for the current bank; the "
            f"simulation says {wcur:.0f}. The bank closes every evening, long before steady state.")
say(s, ["!!Formula:!!  runs forever", "!!The bank:!!  closes daily", f"!!Two counters:!!\n"
        f"{R['formula'][0]['Tw']:.0f} vs {wcur:.0f} min"], w=8.6, pt=PT, gap=28)
chart(G.formula)
BACKUP.append(s.slide_id)

s = code_slide("Backup: code of the breakdowns", "bank_sim.py", [(173, 186)],
               [((173, 181), "!!Fails:!!  down now\nor after the customer"), ((182, 186), "!!Repair:!!  book\nthe next failure")],
               ["The breakdown events.", "A free counter goes down at once; a busy one is marked and goes down when its "
                "customer leaves.", "After a repair the next failure is booked, on average 180 minutes later."], pt=24)
BACKUP.append(s.slide_id)

lst = d.prs.slides._sldIdLst
for e in [e for e in lst if int(e.get("id")) in BACKUP]:
    lst.remove(e)
    lst.append(e)
print("saved", OUT, d.finish(str(OUT)), "slides")
if not N.STATIC:
    with tempfile.TemporaryDirectory() as tmp:
        sub = Path(tmp) / OUT.name
        subprocess.run([sys.executable, __file__], env={**os.environ, "STATIC": "1", "DECK_OUT": str(sub)}, check=True)
        subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", tmp, str(sub)], check=True,
                       capture_output=True)
        Path(tmp, sub.with_suffix(".pdf").name).replace(OUT.with_suffix(".pdf"))
    print("saved", OUT.with_suffix(".pdf"))
