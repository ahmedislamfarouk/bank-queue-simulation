"""Bank Queuing Simulation: the mini-project talk, built as a lecture in the style of our C8 talk (AIU template,
numbered sections, red bold key terms, the paper's own figures, typeset equations, black line art).

The professor asked for "a presentation demonstrating your work on the paper" that uses "studied statistical tools
(graphical displays and statistical hypothesis testing) in the analysis of your simulation results". Sections 5 and 6
do that with the tools of lecture 9; every number comes from ../results.json, ../stats.json and ../crosscheck.json.
The code slides show short excerpts read from ../bank_sim.py and ../bank_simpy.py at build time, with their real line
numbers, and one click per step.

    python3 figs/make_figs.py    # once: crops the paper's figures (needs the paper PDF)
    python3 build_deck.py        # -> Bank_Simulation.pptx and Bank_Simulation.pdf (final click state)

Farah 1-10 (the paper, what we did, the model and its data), Abdallah 11-15 (the simulator and the app), Moaaz 16-22 (how
we checked it, today's bank), Ahmed 23-35 (the designs compared in graphs and hypothesis tests). Slides after 35 are backup, code included. The clip on the demo slide is
figs/demo_deck.mp4, made by ../demo.py --deck. Code slides use an IDE-style dark panel; each click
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
from lxml import etree  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

import deck_figs as G  # noqa: E402
P, N = G.P, G.N
P.theme("paper")
G.palette()
# line art like the C8 talk: greys and ink for every chart, no blue; our own results are the dark ink series
G.ACC, G.OURS_T = "2B2B2B", "E4E4E4"
G.C.update(OURS="2B2B2B", OURS_T="E4E4E4", HOT="2B2B2B", HOT_T="E4E4E4", MID="2B2B2B")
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


# ---- text with markup: **bold**, !!bold!!, ~italic~, _{sub}, ^{sup} (as in the C8 talk) --------------------------
MATH = re.compile(r"(\*\*.+?\*\*|!!.+?!!|~.+?~|_\{.+?\}|\^\{.+?\})")


def _runs(p, line, pt, color, bold, italic, font="Calibri"):
    for part in MATH.split(line):
        if not part:
            continue
        b, base, it, col = bold, 0, italic, color
        if part.startswith("**"):
            part, b = part[2:-2], True
        elif part.startswith("!!") and part.endswith("!!") and len(part) > 4:
            part, b = part[2:-2], True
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


def bullets(s, items, w=10.4, x=X0, y=4.1, pt=46, gap=40):
    """Bullet points in dark ink, one line each: the build stops if a line would wrap."""
    ind = 0.55
    tb = s.shapes.add_textbox(I(x), I(y), I(w), I(len(items) * (pt * 1.2 + gap) / 72))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for k, line in enumerate(items):
        plain = re.sub(r"[*~]{1,2}|!!|_\{|\^\{|\}", "", line)
        assert ind + N.text_w(plain, pt, bold="**" in line) <= w - 0.05, f"wraps at {pt} pt in {w} in: {plain}"
        para = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        para.space_after = Pt(gap)
        _runs(para, line, pt, INK, False, False)
        pr = para._p.get_or_add_pPr()
        pr.set("marL", str(int(I(ind))))
        pr.set("indent", str(-int(I(ind))))
        font, char = etree.SubElement(pr, qn("a:buFont")), etree.SubElement(pr, qn("a:buChar"))
        font.set("typeface", "Arial")
        char.set("char", "•")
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


def see_through(name):
    """The picture with its white turned transparent: a pixel keeps its look on white and lets the slide show through."""
    a = np.asarray(Image.open(HERE / "figs" / f"{name}.png").convert("RGB"), float) / 255
    al = 1 - a.min(axis=2, keepdims=True)
    rgb = np.where(al > 0, (a - (1 - al)) / np.maximum(al, 1e-6), 0)
    out = f"{name}_clear"
    Image.fromarray((np.dstack([rgb, al]).clip(0, 1) * 255).round().astype("uint8"), "RGBA").save(HERE / "figs" / f"{out}.png")
    return out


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
    x = X0 + 10.6 if x is None else x
    w = X1 - x if w is None else w
    fn(CUR["A"], x, y, w, h, *a)


def table(s, x, y, colw, head, rows, pt=26, rh=0.72, align=None, clicks=None, hpt=None):
    """A line-art table of text boxes (editable): bold header, a rule under it, hairlines between rows. Cells take
    the text markup (!!bold!!). clicks = list of row counts that appear on successive clicks after the static rows."""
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
FR, LG, LT = ST["five_runs"], ST["long"], ST["little"]
w4 = SC["IV"]["wait_Q2"][0]
rho2, lam = R["formula"][0]["rho"], R["formula"][0]["lam"]
rho3 = (lam + 1 / 29.62) * R["formula"][0]["Ts"] / 2             # after 12:15 the information customers join Q2 too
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
# Farah: the paper, what we did, the model and its data (1-10)
# ======================================================================================================================
d.cover("Modeling and Simulation\nof a Bank Queuing\nSystem",
        [("Replicating Madadi et al. 2013 and analysing it statistically", 28, INK, True),
         ("Performance Evaluation  ·  Mini-project  ·  AIU", 24, GREY),
         ("Farah  ·  Abdallah  ·  Moaaz  ·  Ahmed  ·  December 2026", 24, INK, True)],
        note="Good morning. Our mini-project is the paper Modeling and Simulation of a Bank Queuing System. We rebuilt "
             "its simulation in Python, checked it, and analysed the results with graphs and hypothesis tests. I am "
             "Farah and I present the paper. Abdallah explains our simulator, Moaaz shows how we checked it, and Ahmed "
             "presents the results.")

s, A = page("Outline of the talk", "We have six parts: the paper's problem, the model and its data, our simulator, how "
                                   "we checked it, and then the results, first as graphs and then as hypothesis tests.")
bullets(s, ["Motivation", "The model and its data", "Our simulator running", "Checking the simulator",
            "Results in graphs", "Results in hypothesis tests"], w=11.4)
T(s, X0 + 12.0, 4.0, 11.0, 0.9, "Main sources", 46, INK, bold=True)
bullets(s, ["Madadi et al., CIMSim 2013", "Lecture 9, statistical tools", "Law 2015, chapters 9 and 10"], x=X0 + 12.0, y=5.4, w=11.0)

s, A = page("1  Motivation: customers wait forty minutes",
            "The paper studies one bank branch in Malaysia. This is its Table 2: customers wait 39.47 minutes on "
            "average for a counter, and both counters are busy about eighty percent of the time. The manager wanted a "
            "shorter wait at a low cost. So which change helps most?", src=SRC_PAPER + ", Table II")
bullets(s, ["One branch in Johor Bahru, Malaysia", "Customers wait 39.47 min on average", "The manager wants a cheap change", "Our question is which one helps most"])
bx = img(s, "paper_tab2", X0 + 10.8, 4.2, X1 - X0 - 10.8, 7.2, cred="Madadi et al. 2013, Table II: outputs of the "
                                                                   "current configuration")
ring(s, bx[0] + 0.005 * bx[2], bx[1] + 0.732 * bx[3], 0.99 * bx[2], 0.092 * bx[3])

s, A = page("1  Motivation: what the authors did",
            "The authors observed the bank for one day, fitted distributions, and built the model in the commercial "
            "package WITNESS, shown here. It gave 129 customers against 134 real ones. Then they tested four changes "
            "with five runs each and chose alternative four.", src=SRC_PAPER + ", Figure 3")
bullets(s, ["Observed one working day", "Fitted distributions with χ² tests", "Built the model in WITNESS", "Checked it, 129 vs 134 customers",
            "Tried 4 changes with 5 runs each", "Chose alternative IV"])
img(s, "paper_fig3", X0 + 10.8, 4.2, X1 - X0 - 10.8, 7.6, cred="Madadi et al. 2013, Figure 3: their model in WITNESS")

s, A = page("1  Motivation: what the paper leaves open",
            "This is the paper's result, the mean wait after each change. Each value comes from only five runs, with "
            "no interval and no test, so we cannot tell if 9.07 and 9.89 minutes really differ. The new counter's speed "
            "and the cost are not given either.", src=SRC_PAPER + ", Figure 5")
bullets(s, ["Only 5 runs per alternative", "No interval and no hypothesis test", "New counter's speed is not given", "We rebuild it and run 100 days",
            "Then we test the alternatives"])
bx = img(s, "paper_fig5", X0 + 10.8, 4.2, X1 - X0 - 10.8, 7.3)
N.txt(s.shapes, bx[0] - 0.3, bx[1] + bx[3] / 2, "Mean wait in Q2 (min)", "center", "center", 28, color=INK, rot=270)
N.txt(s.shapes, bx[0] + bx[2] / 2, bx[1] + bx[3] + 0.1, "Alternative", "center", "top", 28, color=INK)
credit(s, bx[0], bx[1] + bx[3] + 0.75, bx[2], "Madadi et al. 2013, Figure 5: mean wait in Q2 per alternative, 5 runs each")

s, A = page("1  What we did: the paper's study, step by step",
            "So this is our project. The top row is the paper, the bottom row is us, with the same six steps. We took their "
            "measured inputs and repeated the chi-squared test. Instead of WITNESS we wrote our own program in Python. We "
            "checked it with a formula, with a second program and against the paper. We ran a hundred days instead of five, "
            "and used graphs and t-tests. The result agrees with the paper: add a third counter and remove the table.",
            src=SRC_PAPER + "; results.json; stats.json")
chart(G.steps, x=X0, y=3.9, w=XW, h=8.4)

s, A = page("2  The model: customers, lines and counters",
            ["This is the bank. Customers take a ticket until half past four. Type one is deposits and transfers, type "
             "two is prime-account customers, who are called first. Both wait in Q2 for counter 2 or counter 3.",
             "Type three customers want information and go to the table until 12:15, then join Q2. Counter 2 closes at "
             "five and breaks down about every three hours; counter 3 stays until the bank is empty."],
            src=SRC_PAPER + ", Figure 1")
chart(G.bank, x=X0, y=3.85, w=XW, h=8.4)

s, A = page("2  The four changes the paper tests",
            "These are the setups you will see in every result. A bar shows how long a counter is open, and red is what "
            "changes. One trains the tellers, so they are faster. Two opens a new counter, counter 1. Three also removes the "
            "service table: in III.a the new counter stays until five, in III.b only until one o'clock. Four has "
            "three counters, no table, and everybody stops at five.",
            src=SRC_PAPER + ", section X; bank_sim.SCENARIOS")
chart(G.setups, x=X0, y=3.75, w=XW, h=8.9)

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
            f"paper's, and below the critical value 12.59 for six degrees of freedom. The p-value is {ST['chi2_p']:.2f}. So we "
            f"keep the null hypothesis: the data do not contradict exponential arrivals. Now Abdallah shows our simulator.",
            src=SRC_PAPER + ", Table I; bank_sim.chi_squared")
bullets(s, ["H₀ says the gaps follow Exp(3.89)", f"χ²₀ = {ch['total']:.2f}, below the critical 12.59", f"p = {ST['chi2_p']:.2f}, so we keep H₀",
            "We can use exponential arrivals"])
chart(G.chi2)

# ======================================================================================================================
# our simulator (Abdallah 11-15) and how we checked it (Moaaz 16-21)
# ======================================================================================================================
s, A = page("3  Our simulator: the event loop",
            ["Thank you Farah. Our simulator is a discrete-event simulation in plain Python. Future events wait in a "
             "list sorted by time; we take the earliest and the clock jumps to it.",
             "An arrival joins a line, a departure frees a counter, a breakdown or repair switches counter 2, and a "
             "closing time shuts something. After each event every free counter calls the next customer, type two "
             "first. We repeat until the bank is empty."])
chart(G.loop, x=X0, y=3.85, w=XW, h=8.6)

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

s, A = page("3  The system: what goes in",
            "We put the simulator behind a small app, so you can use it without seeing any code. On the left are the inputs, "
            "and they start with the paper's numbers. You pick today's bank or an alternative, set how fast each counter is "
            "and when it closes, open or close the table, and change the number of customers and the breakdowns.",
            src="app.py, streamlit run app.py")
bullets(s, ["Start from any of the six setups", "Choose how many counters work", "Set their speed and closing time", "Open or close the table",
            "Add or remove customers", "Change breakdowns and repairs"])
img(s, see_through("app_input"), X0 + 10.4, 4.0, X1 - X0 - 10.4, 8.8)

VIDEO, POSTER = HERE / "figs" / "demo_deck.mp4", HERE / "figs" / "demo_deck.png"


def play_on_click(spid, ms):
    """Timing of a slide with one movie: the next click plays it; clicking the movie pauses it."""
    ns = 'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"'
    tgt = f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'
    zero = '<p:stCondLst><p:cond delay="0"/></p:stCondLst>'
    wait = '<p:stCondLst><p:cond delay="indefinite"/></p:stCondLst>'
    return etree.fromstring(
        f'<p:timing {ns}><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
        f'<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>'
        f'<p:par><p:cTn id="3" fill="hold">{wait}<p:childTnLst><p:par><p:cTn id="4" fill="hold">{zero}<p:childTnLst>'
        f'<p:par><p:cTn id="5" presetID="1" presetClass="mediacall" presetSubtype="0" fill="hold" nodeType="clickEffect">'
        f'{zero}<p:childTnLst><p:cmd type="call" cmd="playFrom(0.0)"><p:cBhvr><p:cTn id="6" dur="{ms}" fill="hold"/>{tgt}'
        f'</p:cBhvr></p:cmd></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>'
        f'</p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond>'
        f'</p:prevCondLst><p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond>'
        f'</p:nextCondLst></p:seq><p:video><p:cMediaNode vol="80000"><p:cTn id="7" fill="hold" display="0">{wait}</p:cTn>'
        f'{tgt}</p:cMediaNode></p:video></p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>')


DAY = {k: B.simulate(B.SCENARIOS[k], 59) for k in ("Current", "IV")}
s, A = page("3  The system running: the same day in two banks",
            ["We press play. This is one day: today's bank on the "
             "left, alternative four on the right, and the same customers walk into both.",
             "Each dot is a person waiting. Counter 2 breaks down before eleven and a line starts. At 12:15 the table closes "
             "and its customers join the line. Around four o'clock 32 people wait on the left and 6 on the right. At half "
             "past four the tickets stop and the lines empty. "
             f"The last customer leaves today's bank at {clock(DAY['Current']['end'])}, and with three counters at "
             f"{clock(DAY['IV']['end'])}. The mean wait is {DAY['Current']['wait_Q2']:.0f} minutes against "
             f"{DAY['IV']['wait_Q2']:.1f}. That is one day."],
            src="demo.py --deck, seed 59, the same engine as every result")
vw = XW - 0.6
vh = vw * Image.open(POSTER).height / Image.open(POSTER).width
if N.STATIC:
    s.shapes.add_picture(str(POSTER), I(X0), I(3.8), I(vw), I(vh))
else:
    mov = s.shapes.add_movie(str(VIDEO), I(X0), I(3.8), I(vw), I(vh), poster_frame_image=str(POSTER), mime_type="video/mp4")
    ms = int(1000 * float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                          str(VIDEO)], capture_output=True, text=True, check=True).stdout))

    def movie_timing(sl, A=A, spid=mov.shape_id, ms=ms):
        A.write(sl)
        no_transition(sl)
        sl._element.find(qn("p:clrMapOvr")).addnext(play_on_click(spid, ms))
    d.timing[s.slide_id] = movie_timing

s, A = page("3  The system: what comes out",
            "Then we run a hundred days. The app gives every output as a mean with its 95 percent interval, next to today's "
            "bank with the same customers: the wait falls from 41 to 5 minutes. It also runs the paired t-test and gives "
            "the decision. Let me show it live. [live app] Now Moaaz shows how we checked it.",
            src="app.py, alternative IV, 100 days")
bullets(s, ["Runs 100 days, same customers", "Mean ± 95% interval, six metrics", "Paired t-test for every metric", "Box plots of the 100 days"])
bullets(s, ["Try it at ahmedislamfarouk.github.io/bank-queue-simulation"], y=12.05, w=XW, pt=38)
img(s, see_through("app_output"), X0 + 10.4, 4.0, X1 - X0 - 10.4, 7.9)

s, A = page("4  Verification: the M/M/m special case",
            "Thank you Abdallah. Does the code do what the model says? We switch off shifts, priority, breakdowns and the table, and our "
            "own simulator becomes a plain M/M/m queue with an exact formula, Erlang-C. In all five test cases the formula falls "
            "inside our 95 percent interval, on the dashed line.", src="results.json, verification")
bullets(s, ["Turn off closing, breaks and table", "What is left is an M/M/m queue", "Compare it with Erlang-C, 5 cases", "All 5 lie on the line"])
chart(G.parity)

XC = json.loads((ROOT / "crosscheck.json").read_text())["scenarios"]
XM = max(abs(v["diff_long"][0]) for v in XC.values())
s, A = page("4  SimPy check: a second program agrees",
            f"The formula only checks the plain queue. To check the full bank we built it a second time with the SimPy "
            f"library, where every teller is a process. The two programs use different random numbers, so the samples are "
            f"independent and we use the two-sample t-test. The null hypothesis is equal means. We keep it for all six "
            f"setups; the smallest p is {min(VS[k]['p'] for k in G.ORDER):.2f}. A test that keeps H zero can simply lack data, so "
            f"we also ran three thousand days: the largest gap is {XM:.1f} minutes, inside its interval.",
            src="stats.json, vs_simpy; crosscheck.json")
bullets(s, ["H₀ says both have the same mean", "Two-sample t-test keeps H₀, 6 of 6", f"The smallest p is {min(VS[k]['p'] for k in G.ORDER):.2f}",
            f"3000 days, largest gap only {XM:.1f} min"])
chart(G.vs_simpy)

s, A = page("4  Little's law finds 141 customers in the paper",
            [f"Now the paper. It says its model had 129 customers a day; ours has {cur['customers'][0]:.0f}. Who is right? "
             f"Little's law can tell us. L equals lambda W, so the number of customers is L times the run length over W, "
             f"and the paper prints L and W for every alternative. We add the eight customers of the table where it is open.",
             "Five of the six tables give 141, the same as our simulation. For alternative four that works only if the run "
             "ended at 17:00. Alternative one is the odd one out, probably a misprint. So our customers match the paper's "
             "own results."],
            src="stats.json, little; paper Tables II to VII")
bullets(s, ["Little's law says L = λ W", "So the customers are N = L T ∕ W", "The paper's tables give 141", "The paper's text says 129",
            f"Our bank serves {cur['customers'][0]:.0f} a day"])
chart(G.little)

s, A = page("4  Validation: today's wait matches the paper",
            f"Do the waits match? The paper's value is a mean of only five runs, so it is uncertain too, and the grey "
            f"intervals show that. The t-test uses both uncertainties. The current bank agrees, p {VP['Current']['p']:.2f}, "
            f"and so does training. With a third counter our waits are about half of the paper's, and three of those four "
            f"differ significantly. Next we look for the reason.",
            src="stats.json, vs_paper; paper Tables II to VII")
bullets(s, ["H₀ says our mean equals the paper's", f"Today {wcur:.1f} vs 39.47, p = {VP['Current']['p']:.2f}", "3 counters, ours is about half",
            "Next we look for the reason"])
chart(G.vs_paper)

ST_ = R["slow_teller"]
fit = {k: G.meets(ST_["II" if k == "II" else "IV"], pap[k]["wait"]) for k in ("II", "IIIa", "IV")}
s, A = page("4  Is it a slow new teller?",
            f"The paper never gives the new teller's speed; we assume 6.92 minutes. So we tried slower tellers. At eleven or twelve "
            f"minutes our waits reach the paper's in two, three a and four. But three b only reaches "
            f"{ST_['IIIb']['12.0'][0]:.0f} minutes against 32. So a slow teller can explain part of the gap, not all of it, and "
            f"without the authors' model file we cannot prove it. Even with that teller, alternative four waits "
            f"{ST_['IV']['12.0'][0]:.0f} minutes and not {wcur:.0f}, so the advice stays.",
            src="results.json, slow_teller, 1000 days each; paper Tables IV to VII")
bullets(s, ["The paper gives no teller speed", f"At {min(fit.values()):.0f} to {max(fit.values()):.0f} min II, III.a and IV fit",
            f"III.b does not, {ST_['IIIb']['12.0'][0]:.0f} vs 32 min", "It explains part of the gap only"])
chart(G.speed)

# ======================================================================================================================
# the results (Moaaz to 22, Ahmed 23-35)
# ======================================================================================================================
s, A = page("5  Scatter diagrams: one day is one observation",
            [f"Before the results: what counts as one observation? A scatter diagram plots each value against "
             f"the next. Customers one after another lie on a line: r one is {IND['r1_cust_day']:.2f}. They wait "
             f"together, so they are not independent.",
             f"Days one after another are scattered: r one is {IND['r1_days']:.2f}, inside the bound "
             f"{IND['bound']:.2f}. Each day has its own random numbers, so days are independent, and every interval and test from here uses the hundred daily "
             f"means."], src=L9 + ", scatter diagrams; stats.json, independence")
bullets(s, [f"Customers r₁ = {IND['r1_cust_day']:.2f}, linked", f"Days r₁ = {IND['r1_days']:.2f}, not linked", "One day is one observation"], w=8.7)
chart(G.scatter2, x=X0 + 8.8, y=4.2, h=8.4)

s, A = page("5  Histogram: today's bank is slow and unpredictable",
            f"The hundred daily means of the current bank, in ten bins. Days range from "
            f"{ST['days']['Current']['min']:.0f} to {ST['days']['Current']['max']:.0f} minutes and are skewed. By the "
            f"central limit theorem their mean is still close to normal, so the interval holds: {CLT['mean']:.1f} plus "
            f"or minus {CLT['hw']:.1f} minutes, the bracket at the top. Now Ahmed compares the designs.",
            src=L9 + ", histograms; stats.json, clt")
bullets(s, [f"Days range from {ST['days']['Current']['min']:.0f} to {ST['days']['Current']['max']:.0f} min", "The shape is skewed right",
            f"The mean is {CLT['mean']:.1f} ± {CLT['hw']:.1f} min", "The paper's 39.47 is inside"])
chart(G.clt)

s, A = page("5  Time series: with two counters the line grows all day",
            f"The length of Q2 through the day, averaged over a hundred days. Today the line grows all day, because the "
            f"customers bring {100 * rho2:.0f} percent of the work two counters can do, and {100 * rho3:.0f} percent once the table closes. It only shrinks after the tickets stop at 16:30. Training "
            f"slows it, III.b helps only until one o'clock, and with three counters all day the line stays near two "
            f"people.", src=L9 + ", time series plots; results.json, profile")
bullets(s, ["Today the line grows until 16:30", f"The load is {100 * rho2:.0f}% of capacity", f"It is {100 * rho3:.0f}% after 12:15", "With IV the line stays near 2"])
chart(G.profile)

c0, c4 = CU["Current"], CU["IV"]
s, A = page("5  Histograms: with IV most customers hardly wait",
            f"Every customer's wait, {c0['n']:,} customers of all days together for the current bank. Both histograms are skewed: today the "
            f"mean is {c0['mean']:.0f} minutes but the median only {c0['median']:.0f}, and {100 * c0['over15']:.0f} "
            f"percent wait over fifteen minutes. With alternative four, {100 * c4['hist']['rel'][0]:.0f} percent wait "
            f"under ten minutes and only {100 * c4['over15']:.0f} percent over fifteen.",
            src=L9 + ", numerical summaries and histograms; stats.json, customers")
table(s, X0, 3.9, [4.4, 2.9, 2.9], ["per customer", "Current", "IV"],
      [["mean", f"{c0['mean']:.1f}", f"{c4['mean']:.1f}"], ["median", f"{c0['median']:.1f}", f"{c4['median']:.1f}"],
       ["s", f"{c0['s']:.1f}", f"{c4['s']:.1f}"], ["IQR", f"{c0['iqr']:.1f}", f"{c4['iqr']:.1f}"],
       ["skewness", f"{c0['skew']:.2f}", f"{c4['skew']:.2f}"],
       ["over 15 min", f"!!{100 * c0['over15']:.0f}%!!", f"!!{100 * c4['over15']:.0f}%!!"]], pt=32, rh=0.9)
bullets(s, ["Mean ≫ median, skewed right"], y=3.9 + 0.9 * 7 + 0.45)
chart(G.wait_hist)

MT, NAMES = ST["metrics"], {m: n for m, n, _ in B.METRICS}
MD = {(r["a"], r["b"], r["metric"]): r for r in ST["metric_tests"]}
val = lambda m, v: G.clock(v) if m == "end" else f"{v:.1f}"
pm = lambda m, v, h: f"{val(m, v)} ± {h:.0f} min" if m == "end" else f"{v:.1f} ± {h:.1f}"
s, A = page("5  Statistics: six metrics for today's bank and IV",
            f"The wait is not the only output. Here are six performance metrics, one value per day, a hundred days each: the mean with "
            f"its 95 percent confidence interval, the standard deviation and the median. Today there are {MT['Current']['line']['mean']:.0f} people in line on "
            f"average, the longest wait of the day is over two hours, and the last customer leaves at {G.clock(MT['Current']['end']['mean'])}. With alternative four there is "
            f"about one person in line and the bank is empty at {G.clock(MT['IV']['end']['mean'])}. The standard deviations fall too, except for how busy the counters are.",
            src=L9 + ", numerical summaries; stats.json, metrics")
T(s, X0 + 6.9, 3.75, 7.8, 0.7, "Current", 30, INK, bold=True, align="c")
T(s, X0 + 15.1, 3.75, 7.8, 0.7, "IV", 30, INK, bold=True, align="c")
table(s, X0, 4.4, [6.9, 3.8, 2.1, 1.9, 0.4, 3.8, 2.1, 1.9], ["100 days", "mean ± 95% CI", "s", "median", "", "mean ± 95% CI", "s", "median"],
      [[NAMES[m]] + [c for k in ("Current", "IV") for c in ([""] if k == "IV" else []) +
                     [pm(m, MT[k][m]["mean"], MT[k][m]["hw"]), f"{MT[k][m]['s']:.1f}" + (" min" if m == "end" else ""), val(m, MT[k][m]["median"])]]
       for m in NAMES], pt=28, rh=1.02)
T(s, X0, 11.75, XW, 0.7, "Counters busy: share of the shift. It can pass 100% on a day when a teller stays late to finish a customer", 24, GREY)

s, A = page("5  Box plots: a third counter tames the bad days",
            "Each box is the hundred daily means of one alternative: lowest, quartiles, median and highest. The grey "
            "diamond is the paper's five-run mean. The current bank and III.b vary a lot. The three setups with a third "
            "counter all day are low and stable: the worst day with four is "
            f"{ST['days']['IV']['max']:.0f} minutes, against {ST['days']['Current']['max']:.0f} today. Their boxes overlap, so we need a test to rank them.",
            src=L9 + ", box plots; stats.json, days")
bullets(s, ["Today and III.b vary a lot", f"Worst day {ST['days']['Current']['max']:.0f} min, with IV {ST['days']['IV']['max']:.0f} min", "II, III.a and IV overlap",
            "So we need a test to rank them"])
chart(G.boxes)

s, A = page("5  Box plots: the other metrics tell the same story",
            f"The same box plots for four more metrics. The line, the share of customers who wait over fifteen minutes and the closing time all "
            f"look like the wait: high and spread out today and with three b, low with a third counter all day. On its worst day today's bank "
            f"empties at {G.clock(MT['Current']['end']['max'])}. The third counter also brings the counters down from {MT['Current']['busy']['mean']:.0f} to about {MT['IV']['busy']['mean']:.0f} percent busy, "
            f"and that free time is what absorbs a rush.", src=L9 + ", box plots; stats.json, metrics")
bullets(s, ["The line looks like the wait", "So do waits over 15 min", f"Today can end at {G.clock(MT['Current']['end']['max'])}",
            f"Busy {MT['Current']['busy']['mean']:.0f}% today, {MT['IV']['busy']['mean']:.0f}% in IV"], w=8.7)
chart(G.metric_boxes, x=X0 + 8.8, y=3.75, h=9.1)

s, A = page("5  Confidence intervals: every metric, every setup",
            f"The mean of each metric with its 95 percent confidence interval. The black intervals are today's bank and alternative four, and they are far apart "
            f"in all six panels. The three setups with a third counter all day, two, three a and four, lie close together, so there we need the paired test.",
            src="stats.json, metrics")
chart(G.metric_cis, x=X0 - 0.1, y=3.75, w=XW + 0.2, h=9.1)

pc, p2, p3, p4 = PR[("Current", "I")], PR[("II", "IIIa")], PR[("I", "II")], PR[("IIIa", "IIIb")]
s, A = page("6  Paired t-test: the third counter saves the most",
            [f"The headline first: today's bank against alternative four, {PR[('Current', 'IV')]['dbar']:.0f} minutes less, p below "
             f"0.001. Day i has the same customers in every alternative, so we test the daily differences with the paired t-test. An "
             f"interval that crosses zero means no significant difference. Training saves {pc['dbar']:.0f} minutes, and a "
             f"third counter saves {p3['dbar']:.0f} more than training. Sending counter one home at 13:00 costs "
             f"{-p4['dbar']:.0f}.",
             f"Removing the table is the close call: {-p2['dbar']:.1f} minutes, p {p2['p']:.3f}. With several tests that is "
             f"not convincing, so we ran three thousand days: {-LG['dbar']:.2f} plus or minus {LG['hw']:.2f}. It is real, but "
             f"less than a minute. III.a and IV serve customers in the same way, so only the paid hours differ."],
            src="stats.json, paired and long")
bullets(s, ["H₀ same mean wait, α = 0.05", f"IV saves {PR[('Current', 'IV')]['dbar']:.0f} min", f"Training saves {pc['dbar']:.0f} min",
            f"A third counter saves {p3['dbar']:.0f} more", f"Closing the table costs {-p2['dbar']:.1f} min", f"Over 3000 days, {-LG['dbar']:.2f} ± {LG['hw']:.2f}"])
chart(G.diffs)

def drow(m):
    out = [NAMES[m] + (" (min)" if m == "end" else "")]
    for a in ("Current", "II"):
        r = MD[(a, "IV", m)]
        out += [f"{r['dbar']:+.1f} ± {r['hw']:.1f}".replace("-", "−"), pv(r["p"]), "!!reject!!" if r["reject"] else "keep H₀"] + ([""] if a == "Current" else [])
    return out


keeps = [m for m in NAMES if not MD[("II", "IV", m)]["reject"]]
assert keeps == ["longest", "end"] and all(MD[("Current", "IV", m)]["reject"] for m in NAMES)
s, A = page("6  Paired t-tests: IV beats today on every metric",
            f"The same paired t-test for all six metrics. The null hypothesis is always that both designs have the same mean. Against today's bank we reject it "
            f"six times, with p below 0.001. Against alternative two, which keeps the table, alternative four is slightly worse, but for the longest wait and the closing time the "
            f"test finds no difference, and the others differ by about {abs(MD[('II', 'IV', 'wait')]['dbar']):.1f} minutes or {abs(MD[('II', 'IV', 'over15')]['dbar']):.0f} percentage points. That is the price of closing the table.",
            src=L9 + ", hypothesis testing; stats.json, metric_tests")
T(s, X0 + 7.0, 3.75, 7.6, 0.7, "Current − IV", 30, INK, bold=True, align="c")
T(s, X0 + 15.0, 3.75, 7.6, 0.7, "II − IV", 30, INK, bold=True, align="c")
table(s, X0, 4.4, [7.0, 3.4, 2.1, 2.1, 0.4, 3.4, 2.1, 2.1], ["H₀: same mean, α = 0.05", "d̄ ± 95% CI", "p", "test", "", "d̄ ± 95% CI", "p", "test"],
      [drow(m) for m in NAMES], pt=28, rh=1.02)
bullets(s, ["IV beats today on all six and is close to II without paying for the table"], y=11.8, w=XW, pt=40)

s, A = page("6  Sample size: five days are not enough",
            f"The paper used five runs. With five of our days the interval is plus or minus {rr[0]['hw']:.0f} minutes; with a "
            f"hundred it is plus or minus {rr[-1]['hw']:.0f}. In our six hundred five-day experiments, alternative two beat "
            f"III.a only {100 * LG['right_order_5']:.0f} percent of the time, although it is truly better. So five runs cannot "
            f"rank close alternatives.", src="results.json, reps; stats.json, long")
bullets(s, [f"5 days give ± {rr[0]['hw']:.0f} min", f"100 days give ± {rr[-1]['hw']:.0f} min", "II is truly better than III.a", f"5 days show it only {100 * LG['right_order_5']:.0f}% of times"])
chart(G.reps)

dh = co["IV"]["teller_h"] - co["Current"]["teller_h"]
dw_ = co["Current"]["wait_h"] - co["IV"]["wait_h"]
s, A = page(f"6  Cost: {dh:.0f} staff hours save {dw_:.0f} customer hours",
            [f"The paper names cost but gives no numbers, so we count hours. Today the bank pays "
             f"{co['Current']['teller_h']:.0f} staff hours a day and customers wait {co['Current']['wait_h']:.0f} hours. "
             f"Alternative four adds {dh:.0f} staff hours and removes {dw_:.0f} hours of waiting.",
             f"II is less than a minute faster but needs {co['II']['teller_h'] - co['IV']['teller_h']:.1f} more staff hours "
             f"for the table. III.a and IV are practically tied. And if the bank cannot pay any more hours, III.b halves the "
             f"waiting with the staff hours of today. So we support the paper: a third counter and no table."],
            src="results.json, cost")
bullets(s, [f"IV adds {dh:.0f} staff hours a day", f"It removes {dw_:.0f} hours of waiting", "II pays for a table, gains < 1 min", "III.b halves it with no extra hours"])
chart(G.cost)

s, A = page("Summary: a third counter and no table",
            f"To conclude, here are all six setups. A third counter all day cuts the wait from about {wcur:.0f} to "
            f"{w4:.0f} minutes, and the paired tests confirm it. Keeping the table saves less than a minute more, so we "
            f"support the paper's choice. Today's bank matches the paper; the three-counter waits are lower than the paper's, "
            f"and a slow new teller explains only part of that. Two limits: all the data come from one observed day, and the new counter's speed is our "
            f"assumption. Thank you.",
            src="results.json; stats.json")
table(s, X0, 4.0, [2.4, 3.6, 2.2, 2.7, 2.3], ["", "Wait, ours", "Paper", "Over 15 min", "Staff h"],
      [[("!!%s!!" if k in ("IIIa", "IV") else "%s") % LAB[k], f"{SC[k]['wait_Q2'][0]:.1f} ± {SC[k]['wait_Q2'][1]:.1f}",
        f"{pap[k]['wait']:.1f}", f"{100 * SC[k]['over15'][0]:.0f}%", f"{co[k]['teller_h']:.1f}"] for k in G.ORDER],
      pt=28, rh=1.0)
bullets(s, ["Third counter, no table", f"Saves {wcur - w4:.0f} min, p < 0.001", "Checked in three ways", "Data from one day only", "New teller's speed assumed"], x=X0 + 14.0, w=XW - 14.0)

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
      "Our code, app and report: github.com/ahmedislamfarouk/bank-queue-simulation."],
     size=28, gap=22, bullets=True)

d.cover("Thank you\nQuestions", [("Modeling and Simulation of a Bank Queuing System", 26, INK, True),
                                 ("Farah  ·  Abdallah  ·  Moaaz  ·  Ahmed", 22, GREY)],
        note="Thank you. We are happy to take questions.")

# ======================================================================================================================
# backup
# ======================================================================================================================
s, A = page("Backup: rules the paper leaves open",
            "Rules we had to choose: the new counter at 6.92 minutes, breakdowns every 180 minutes on average for twelve "
            "minutes, no interrupted service, the table line joins Q2 at 12:15, and common random numbers.")
bullets(s, ["New counter takes 6.92 min, the mean of the two measured counters", "Breakdowns every 180 min on average, repair 12 min",
            "A busy counter finishes its customer, then goes down", "At 12:15 the table's line joins Q2", "Every alternative gets the same customers"], w=XW)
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

trs = [[LAB[k], f"{VP[k]['paper']:.2f}", f"{VP[k]['mean']:.2f}", f"{VP[k]['t']:+.2f}", pv(VP[k]["p"]),
        f"{VS[k]['simpy']:.2f}", f"{VS[k]['t']:+.2f}", pv(VS[k]["p"])] for k in G.ORDER]
s, A = page("Backup: the t-tests in numbers",
            "The tests against the paper, with the noise of its five runs included, and the two-sample tests against "
            "SimPy, a hundred days each, alpha five percent, critical t 1.98.", src="stats.json")
table(s, X0, 4.0, [2.6, 3.0, 3.0, 2.6, 2.8, 3.0, 2.6, 2.8],
      ["setup", "paper", "ours", "t vs paper", "p", "SimPy", "t vs SimPy", "p"], trs, pt=28, rh=0.9)
eq(s, r"t_0=\frac{\bar{x}_1-\bar{x}_2}{s_p\sqrt{1/n_1+1/n_2}}", X0, 10.9, 2.2, 10.0)
BACKUP.append(s.slide_id)

prow = [[f"{LAB[p['a']]} − {LAB[p['b']]}", f"{p['dbar']:+.2f}", f"{p['sd']:.2f}",
         "—" if p["identical"] else f"{p['t']:+.2f}", "—" if p["identical"] else pv(p["p"]),
         "identical" if p["identical"] else ("!!reject!!" if p["reject"] else "keep H₀")] for p in ST["paired"]]
s, A = page("Backup: the paired t-tests in numbers",
            "The numbers behind the paired-difference chart, a hundred days each, alpha five percent.",
            src="stats.json, paired")
table(s, X0, 4.0, [5.0, 3.4, 3.4, 3.4, 3.4, 3.4], ["pair A − B", "d̄ (min)", "s_{d}", "t_{0}", "p", "decision"],
      prow, pt=30, rh=1.0)
eq(s, r"t_0=\frac{\bar{d}}{s_d/\sqrt{n}}\,,\qquad n=100,\quad t_{0.025,\,99}=1.98", X0, 11.25, 2.1, 14.0)
BACKUP.append(s.slide_id)

cell = lambda k, c: f"{100 * SC[k]['busy ' + c][0]:.0f} / {pap[k]['busy'][c]:.0f}" if "busy " + c in SC[k] else "—"
s, A = page("Backup: how busy the counters are",
            "Busy time as a share of the shift, ours and the paper's, in percent. The paper chooses alternative four partly for this: "
            "its counters are used evenly. We see that too, 71, 66 and 72 percent. Our shares for today's bank are higher than the paper's; its "
            "shares do not say over which hours they are measured, so we compare the waits, not these.", src="results.json; paper Tables II to VII")
table(s, X0, 4.0, [3.4, 4.6, 4.6, 4.6, 4.6], ["ours / paper, %", "Counter 1", "Counter 2", "Counter 3", "Table"],
      [[LAB[k]] + [cell(k, c) for c in ("Counter 1", "Counter 2", "Counter 3", "Table")] for k in G.ORDER], pt=30, rh=1.0)
BACKUP.append(s.slide_id)

s, A = page("Backup: is it bad luck in five runs?",
            f"Maybe the paper just had five unlucky days. So we repeated its five-day experiment six hundred times. For the "
            f"current bank 39.47 is an ordinary result: {100 * FR['Current']['share_ge']:.0f} percent are at least that high. "
            f"For alternative two only {100 * FR['II']['share_ge']:.1f} percent reach 9.07. So it is not luck.",
            src="stats.json, five_runs")
bullets(s, ["5 days, repeated 600 times", "39.47 is an ordinary result", f"In II only {100 * FR['II']['share_ge']:.1f}% reach 9.07", "So it is not bad luck"], w=8.7)
chart(G.five_runs, x=X0 + 8.8, y=4.0, h=8.6)
BACKUP.append(s.slide_id)

g_ = R["growth"]
s, A = page("Backup: more customers, the third counter still holds",
            f"What if the bank gets busier? With ten and twenty percent more customers the current bank goes from "
            f"{wcur:.0f} to {g_['Current']['1.2'][0]:.0f} minutes, while alternative four only goes to "
            f"{g_['IV']['1.2'][0]:.0f}. So the third counter is still enough.", src="results.json, growth")
bullets(s, ["10% and 20% more customers", f"Today goes from {wcur:.0f} to {g_['Current']['1.2'][0]:.0f} min", f"IV goes from {SC['IV']['wait_Q2'][0]:.0f} to {g_['IV']['1.2'][0]:.0f} min"])
chart(G.growth)
BACKUP.append(s.slide_id)

s, A = page("Backup: formula or simulation",
            f"The steady-state M/M/2 formula says {R['formula'][0]['Tw']:.0f} minutes for the current bank; the "
            f"simulation says {wcur:.0f}. The bank closes every evening, long before steady state.")
bullets(s, ["The formula never closes the bank", "The real bank closes every day", f"2 counters, {R['formula'][0]['Tw']:.0f} vs {wcur:.0f} min"])
chart(G.formula)
BACKUP.append(s.slide_id)

s = code_slide("Backup: from the paper to the code", "bank_sim.py",
           [(46, 48), "...", (50, 51), (54, 55), "...", 90, "...", (95, 98)],
           [((46, 48), "!!Counter:!!  minutes\nclosing, breakdowns"),
            ((50, 55), "!!Alternative:!!  counters\nand table or not"),
            ((90,), "!!Arrivals:!!  every 3.89\nand 29.62 min"),
            ((95, 98), "!!Gaps:!!  prime 34 ± 5\nothers exponential")],
           ["How does the paper become a program? Its numbers go in as data.",
            "One. Each counter is one line: its mean service time, when it closes, and if it breaks down.",
            "Two. An alternative is a list of counters, with or without the table. So trying a new idea means editing one line.",
            "Three. These are the measured gaps between customers, 3.89 and 29.62 minutes.",
            "Four. Prime customers come every 34 plus or minus 5 minutes, the others at exponential times."])
BACKUP.append(s.slide_id)

s = code_slide("Backup: code of the event list and the clock", "bank_sim.py",
           [(85, 88), "...", (161, 162), "...", (167, 169), "...", (171, 179), "...", 205],
           [((85, 88), "!!Book!!  an event\nin a heap sorted by time"), ((162, 167), "!!Pop!!  the earliest\nthe clock jumps to it"),
            ((171, 176), "!!Arrival!!  joins\nQ3, prime line or Q2"), ((177, 179), "!!Next arrival!!\nonly before 16:30"),
            ((205,), "!!Dispatch:!!  free\ncounters call")],
           ["This is the heart of the code, shortened, with its real line numbers.",
            "One. push books an event on a heap, so the earliest is always on top.",
            "Two. The loop pops the earliest event and the clock jumps to its time.",
            "Three. An arrival joins its line: the table line, the priority line, or Q2.",
            "Four. It books the next arrival of its type, but only before 16:30.",
            "Five. Then every free counter calls the next customer."])
BACKUP.append(s.slide_id)

s = code_slide("Backup: code of who is called next", "bank_sim.py",
           [(124, 139), "...", (154, 158)],
           [((128, 132), "!!Broken!!  while busy\ngoes down when free"),
            ((135, 136), "!!Type 2 first!!\nthe wait is recorded"),
            ((137, 139), "!!Service!!  drawn\ndeparture booked"),
            ((155, 158), "!!Free counters!!\nin random order")],
           ["This function decides who is served next.",
            "One. A counter that broke down during a service goes down now that it is free, for twelve minutes.",
            "Two. Prime-account customers are taken first, otherwise the first in Q2, and the wait from the ticket to "
            "this call is recorded. It is the number the whole study is about.",
            "Three. The service time is drawn and the departure is booked.",
            "Four. Free counters call in random order, as in a real branch."])
BACKUP.append(s.slide_id)

s = code_slide("Backup: code of the 100 days", "bank_sim.py",
           [76, "...", 238, (240, 243), "...", 246, 248, "...", 250],
           [((76,), "!!Two streams!!\narrivals and services"), ((240, 243), "!!Interval!!\nmean ± t s ∕ √n"),
            ((248, 250), "!!100 days!!\nseeds 1 to 100")],
           ["Two more pieces turn one day into a statistical study.",
            "One. Each day has one random stream for arrivals and one for services, so every alternative sees the same "
            "customers. These are common random numbers.",
            "Two. ci gives the mean and the half-width of its 95 percent interval with Student's t.",
            "Three. replicate runs a hundred days and reports every output this way."], pt=20)
BACKUP.append(s.slide_id)

s = code_slide("Backup: code of the SimPy model", "bank_simpy.py",
           [(85, 89), "...", (93, 98)],
           [((85, 89), "!!Wait!!  for a customer\nan alarm, or closing"), ((93, 94), "!!Record!!  the wait"),
            ((95, 98), "!!Serve!!  then loop")],
           ["To check the full bank, we built it a second time with the SimPy library, where every teller is a "
            "process. It shares no code with our simulator and uses other random numbers.",
            "One. A teller waits for a customer, a breakdown alarm, or its closing time, whichever comes first.",
            "Two. It records the customer's wait.",
            "Three. It serves and loops back."], pt=26)
BACKUP.append(s.slide_id)

s = code_slide("Backup: code of the breakdowns", "bank_sim.py", [(185, 198)],
               [((185, 193), "!!Fails:!!  down now\nor after the customer"), ((194, 198), "!!Repair:!!  book\nthe next failure")],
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
