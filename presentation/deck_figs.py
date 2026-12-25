"""Figures of the bank mini-project talk as native PowerPoint shapes with their own animation, drawn from
../results.json through the chart engine of our earlier talk (7_Presentation/perf_native.py on the K8s native.py).

Palette (ahmed-deck rule): greys for everything else, ONE steel-blue accent for our own simulation.
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT.parent / "7_Presentation"))
sys.path.insert(0, str(ROOT))
import bank_sim as B  # noqa: E402
import perf_native as P  # noqa: E402
from perf_native import C, N, arrow, box, line, mt, token, travel  # noqa: E402
from native import oval, poly, rect  # noqa: E402

R = json.loads((ROOT / "results.json").read_text())
SC = R["scenarios"]
ORDER = ["Current", "I", "II", "IIIa", "IIIb", "IV"]
LABEL = {"Current": "Current", "I": "I", "II": "II", "IIIa": "III.a", "IIIb": "III.b", "IV": "IV"}


class Ax(N.Ax):
    """The axes of every chart in the talk: both axis lines drawn, ticks outside, both axes named with their unit.
    Data helpers (px, py, box, seg, mark, text ...) come from the chart engine."""
    TITLE = 28

    def __init__(self, A, box, xlim, ylim, xticks, yticks, xlabel, ylabel, ylog=False, grid="y", tfs=13, pad_r=0.25):
        self.A, self.sp = A, A.s.shapes
        self.xlim, self.ylim, self.xlog, self.ylog = xlim, ylim, False, ylog
        x, y, w, h = box
        pt, tick = 2 * tfs, 0.13
        lines = max(s.count("\n") + 1 for _, s in xticks)
        left = max(N.text_w(s, pt) for _, s in yticks) + tick + 0.95
        bottom = lines * pt * 1.2 / 72 + tick + 0.85
        self.r = rx, ry, rw, rh = (x + left, y + 0.15, w - left - pad_r, h - 0.15 - bottom)
        with N._group(self.sp, "axes") as g:
            sp = g.shapes
            for v, _ in yticks if grid in ("y", "both") else ():
                line(sp, [(rx, self.py(v)), (rx + rw, self.py(v))], "D3D3D3", 1.0)
            for v, _ in xticks if grid in ("x", "both") else ():
                line(sp, [(self.px(v), ry), (self.px(v), ry + rh)], "D3D3D3", 1.0)
            line(sp, [(rx, ry), (rx, ry + rh)], C["INK"], 2.0)
            line(sp, [(rx, ry + rh), (rx + rw, ry + rh)], C["INK"], 2.0)
            for v, s in xticks:
                line(sp, [(self.px(v), ry + rh), (self.px(v), ry + rh + tick)], C["INK"], 2.0)
                N.txt(sp, self.px(v), ry + rh + tick + 0.06, s, "center", "top", pt, color=C["INK"], ls=1.15)
            for v, s in yticks:
                line(sp, [(rx - tick, self.py(v)), (rx, self.py(v))], C["INK"], 2.0)
                N.txt(sp, rx - tick - 0.08, self.py(v), s, "right", "center", pt, color=C["INK"])
            N.txt(sp, rx + rw / 2, y + h, xlabel, "center", "bottom", self.TITLE, color=C["INK"])
            N.txt(sp, x + 0.25, ry + rh / 2, ylabel, "center", "center", self.TITLE, color=C["INK"], rot=270)
        self.frame = A.fx(g, "fade", 0, 0.3)


SETUP = "Bank setup"
WAIT = "Mean wait in Q2 (min)"
# diagrams have no fill, the slide shows through; what matters gets the heavier outline
P.STY.update(plain=(None, "LINE", 2.0), soft=(None, "LINE", 2.0), key=(None, "INK", 3.6))


def palette():
    """Grey and steel blue only (virtualization-survey style)."""
    C.update(INK="222222", NOTE="5E5E5E", LINE="555555", GRID="EDEDED", ZONE="F7F7F7", WIRE="555555", DARK="555555",
             OURS="4A6380", OURS_T="DCE4EE", BASE="8C8C8C", ALT="BDBDBD", ALT_T="EDEDED", HOT="4A6380", HOT_T="DCE4EE",
             MID="4A6380", ORC="8C8C8C", RL="8C8C8C")
    N.BAR.update({"base": C["BASE"], "alt": C["ALT"], "ours": C["OURS"], "hot": C["HOT"]})


ACC, GREY, DARK, LIGHT, RED = "4A6380", "BDBDBD", "8C8C8C", "D6D6D6", "C92025"


# ==== the bank ==========================================================================================================
def bank(A, x, y, w, h):
    """The conceptual model: customers -> ticket -> Q2 / Q3 -> counters / table -> leave, then customers walk through."""
    sp = A.s.shapes
    cy2, cy3 = y + 2.4, y + h - 1.2                     # the counter line and the table line
    mid = (cy2 + cy3) / 2
    bw, bh = 3.8, 2.0
    xa, xt = x, x + 5.0
    xf = xt + bw + 0.7                                  # where the two lines fork
    xq = x + 10.5
    xs, sw = x + 15.7, 4.9
    xo, wo = x + w - 2.0, 2.0
    A.fx(box(sp, xa, mid - bh / 2, bw, bh, ["Customers", "types 1 2 3"], "plain", 28), "fade", 0.1, 0.4)
    A.fx(box(sp, xt, mid - bh / 2, bw, bh, ["Ticket machine", "until 16:30"], "plain", 28), "fade", 0.4, 0.4)
    A.fx(arrow(sp, [(xa + bw, mid), (xt, mid)]), "fade", 0.3, 0.3)
    for cy, lab, sub, t in ((cy2, "Q2", "type 2 first", 0.8), (cy3, "Q3", "", 1.2)):
        for j in range(5):
            A.fx(rect(sp, xq + j * 0.7, cy - 0.5, 0.7, 1.0, None, C["LINE"], 1.8), "fade", t, 0.3)
        A.fx(mt(sp, xq + 1.75, cy - 0.65, lab, "center", "bottom", 28, True), "fade", t, 0.3)
        if sub:
            A.fx(mt(sp, xq + 1.75, cy + 0.65, sub, "center", "top", 24, color=C["NOTE"]), "fade", t, 0.3)
        A.fx(arrow(sp, [(xt + bw, mid), (xf, mid), (xf, cy), (xq, cy)]), "fade", t, 0.3)
    A.fx(mt(sp, xf - 0.2, (mid + cy2) / 2 - 0.35, "types 1 2", "right", "center", 24, italic=True, color=C["NOTE"]), "fade", 0.8, 0.3)
    A.fx(mt(sp, xf - 0.2, (mid + cy3) / 2 + 0.35, "type 3", "right", "center", 24, italic=True, color=C["NOTE"]), "fade", 1.2, 0.3)
    A.fx(arrow(sp, [(xq + 1.75, cy3 - 0.5), (xq + 1.75, cy2 + 1.2)], C["NOTE"], 2.0, "--"), "fade", 1.5, 0.3)
    A.fx(mt(sp, xq + 1.95, mid + 0.1, ["table closed", "after 12:15"], "left", "center", 22, italic=True, color=C["NOTE"]),
         "fade", 1.5, 0.3)
    servers = [(cy2 - 1.15, ["**Counter 2**  6.7 min", "to 17:00, breaks every 3 h"]),
               (cy2 + 1.15, ["**Counter 3**  7.14 min", "open to the end"]),
               (cy3, ["**Service table**  10 min", "open to 12:15"])]
    for i, (sy, lines) in enumerate(servers):
        A.fx(box(sp, xs, sy - 0.95, sw, 1.9, lines, "key", 24), "fade", 1.8 + 0.25 * i, 0.4)
        src = cy2 if i < 2 else cy3
        A.fx(arrow(sp, [(xq + 3.5, src), (xq + 4.1, src), (xq + 4.1, sy), (xs, sy)]), "fade", 1.8 + 0.25 * i, 0.3)
        A.fx(arrow(sp, [(xs + sw, sy), (xo, sy)]), "fade", 2.6, 0.3)
    A.fx(box(sp, xo, cy2 - 2.1, wo, cy3 + 0.95 - (cy2 - 2.1), ["Leave"], "plain", 28), "fade", 2.6, 0.4)
    t = 3.2
    for cy, sy in ((cy2, cy2 - 1.15), (cy2, cy2 + 1.15), (cy3, cy3)):
        c = token(sp, xa + bw / 2, mid, 0.46, DARK)
        A.fx(c, "appear", t, 0.01)
        travel(A, c, [(xa + bw / 2, mid), (xt + bw / 2, mid), (xf, mid), (xf, cy), (xq + 3.2, cy), (xq + 4.1, cy),
                      (xq + 4.1, sy), (xs + 0.5, sy)], t, 2.2, smooth=False)
        A.fx(c, "out", t + 2.3, 0.3)
        t += 0.8


# ==== what we did, next to the paper ====================================================================================
def steps(A, x, y, w, h):
    """Two lanes with the same six steps: the paper's study on top, ours below it."""
    sp = A.s.shapes
    gain = SC["Current"]["wait_Q2"][0] - SC["IV"]["wait_Q2"][0]
    cols = [("Data", ["one day", "observed"], ["their inputs", "χ² test redone"]),
            ("Model", ["WITNESS", "package"], ["our own", "Python program"]),
            ("Check", ["129 vs 134", "customers"], ["Erlang-C, SimPy", "and the paper"]),
            ("Runs", ["5 per", "alternative"], ["100 days each", "3000 to confirm"]),
            ("Analysis", ["mean wait", "% busy"], ["graphs, intervals", "and t-tests"]),
            ("Result", ["choose IV", "third counter"], ["same choice", f"{gain:.0f} min less"])]
    lab, gap, bh = 2.7, 0.42, 2.5
    bw = (w - lab - gap * 5) / 6
    y1, y2 = y + 1.3, y + 1.3 + bh + 1.0
    A.fx(mt(sp, x, y1 + bh / 2, ["**The paper**", "2013"], "left", "center", 30), "fade", 0.1, 0.4)
    A.fx(mt(sp, x, y2 + bh / 2, ["**Our work**", "2026"], "left", "center", 30, color=RED), "fade", 0.1, 0.4)
    for k, (name, a, b) in enumerate(cols):
        X, t = x + lab + k * (bw + gap), 0.4 + 0.5 * k
        A.fx(mt(sp, X + bw / 2, y + 0.75, name, "center", "center", 30, True), "fade", t, 0.3)
        A.fx(box(sp, X, y1, bw, bh, a, "plain", 26), "fade", t, 0.3)
        A.fx(box(sp, X, y2, bw, bh, b, "key", 26, bold=True), "fade", t + 0.2, 0.3)
        if k:
            for yy in (y1, y2):
                A.fx(arrow(sp, [(X - gap, yy + bh / 2), (X, yy + bh / 2)]), "fade", t, 0.3)


# ==== the six setups ====================================================================================================
def setups(A, x, y, w, h):
    """Who is open when: one row per setup, one bar per counter from 9:15 to its closing time. Red = what the
    alternative changes compared with the current bank. Read from bank_sim.SCENARIOS."""
    sp = A.s.shapes
    what = {"Current": "today", "I": "training", "II": "new counter", "IIIa": "and no table",
            "IIIb": "new one to 13:00", "IV": "all close at 17:00"}
    lab, head = 6.0, 0.95
    cw, rh, full = (w - lab) / 4, (h - head) / 6, 520.0
    bw, bh = cw - 0.45, rh * 0.56
    for j, name in enumerate(("Counter 1", "Counter 2", "Counter 3", "Service table")):
        A.fx(mt(sp, x + lab + j * cw, y + head / 2, name, "left", "center", 28, True), "fade", 0.1, 0.3)
    base = {c[0]: c for c in B.SCENARIOS["Current"]["counters"]}
    for i, k in enumerate(ORDER):
        sc, yc, t = B.SCENARIOS[k], y + head + (i + 0.5) * rh, 0.3 + 0.45 * i
        A.fx(line(sp, [(x, yc - rh / 2), (x + w, yc - rh / 2)], GREY, 1.2), "fade", t, 0.3)
        A.fx(mt(sp, x, yc, f"**{LABEL[k]}**  {what[k]}", "left", "center", 28), "fade", t, 0.3)
        now = {c[0]: c for c in sc["counters"]}
        for j in range(4):
            X = x + lab + j * cw
            if j == 3:
                close, new, txt = sc["table"], False, "to 12:15"
                if close is None:
                    A.fx(mt(sp, X, yc, "removed", "left", "center", 26, True, color=RED), "fade", t, 0.3)
                    continue
            else:
                c = now.get(f"Counter {j + 1}")
                if c is None:
                    A.fx(mt(sp, X, yc, "—", "left", "center", 26, color=C["NOTE"]), "fade", t, 0.3)
                    continue
                close, new = c[2], c != base.get(c[0])
                txt = f"to {clock(close)}" if close else "to the end"
                if k in ("Current", "I"):
                    txt = f"{c[1]:g} min, {txt}"
            A.fx(rect(sp, X, yc - bh / 2, bw * (close or full) / full, bh, RED if new else "DDDDDD", None, 0, 0.0),
                 "wipe-l", t, 0.4)
            A.fx(mt(sp, X + 0.15, yc, txt, "left", "center", 24, new, color="FFFFFF" if new else C["INK"]), "fade",
                 t + 0.2, 0.3)


# ==== input data ========================================================================================================
def chi2(A, x, y, w, h):
    rows = R["chi2"]["rows"]
    n = len(rows)
    ax = Ax(A, (x, y + 0.7, w, h - 0.7), (-0.6, n - 0.4), (0, 28), [(i, r["cls"]) for i, r in enumerate(rows)],
            [(v, f"{v}") for v in (0, 5, 10, 15, 20, 25)], xlabel="Time between two type 1 customers (min)",
            ylabel="Number of customers")
    legend(A, x + 2.0, y + 0.2, [("observed (paper)", DARK), ("expected if exponential, mean 3.89", ACC)])
    for i, r in enumerate(rows):
        t = 0.4 + 0.2 * i
        A.fx(ax.box(i - 0.38, i - 0.02, 0, r["observed"], DARK, C["LINE"], 0.6), "wipe-u", t, 0.45)
        A.fx(ax.box(i + 0.02, i + 0.38, 0, r["expected"], ACC, C["LINE"], 0.6), "wipe-u", t + 0.1, 0.45)
    A.fx(ax.text(n - 0.5, 26.5, f"χ²  =  {R['chi2']['total']:.2f}   <   {R['chi2']['critical']:.2f}", 17, "right", "center",
                 True, color=ACC), "fade", 2.4, 0.4)


def legend(A, x, y, items, pt=24):
    with N._group(A.s.shapes, "legend") as g:
        lx = x
        for name, col in items:
            N.rect(g.shapes, lx, y - 0.14, 0.3, 0.3, col)
            N.txt(g.shapes, lx + 0.42, y, name, "left", "center", pt, False, color=C["INK"])
            lx += 0.42 + N.text_w(name, pt) + 0.7
    A.fx(g, "fade", 0.05, 0.3)


# ==== method ============================================================================================================
def loop(A, x, y, w, h):
    """The event loop: the event list hands out the next event, it is handled, free servers call the next customer, and
    the loop starts again."""
    sp = A.s.shapes
    bh = 1.6
    xl, wl = x, 4.6
    xm, wm = x + 5.6, 4.6
    xe, we = x + 11.2, 6.2
    xd, wd = x + w - 4.8, 4.8
    ys = [y + 0.1 + k * (bh + 0.35) for k in range(4)]
    my = (ys[0] + ys[-1] + bh) / 2
    A.fx(box(sp, xl, my - 1.2, wl, 2.4, ["**Event list**", "sorted by time"], "plain", 30), "fade", 0.1, 0.4)
    A.fx(box(sp, xm, my - 1.2, wm, 2.4, ["**Next event**", "the clock jumps"], "plain", 30), "fade", 0.5, 0.4)
    A.fx(arrow(sp, [(xl + wl, my), (xm, my)]), "wipe-r", 0.4, 0.3)
    ev = [("Arrival", "join Q2 or Q3, book the next one"), ("Departure", "the server is free"),
          ("Breakdown / repair", "counter 2 down 12 min"), ("Closing", "16:30, 17:00, 12:15")]
    for k, ((name, sub), yy) in enumerate(zip(ev, ys)):
        A.fx(arrow(sp, [(xm + wm, my), (xm + wm + 0.6, my), (xm + wm + 0.6, yy + bh / 2), (xe, yy + bh / 2)]),
             "fade", 0.9 + 0.2 * k, 0.3)
        A.fx(box(sp, xe, yy, we, bh, [f"**{name}**", sub], "soft", 25), "fade", 0.9 + 0.2 * k, 0.4)
        A.fx(line(sp, [(xe + we, yy + bh / 2), (xe + we + 0.55, yy + bh / 2), (xe + we + 0.55, my)]), "fade", 1.8, 0.3)
    A.fx(arrow(sp, [(xe + we + 0.55, my), (xd, my)]), "fade", 1.8, 0.3)
    A.fx(box(sp, xd, my - 1.6, wd, 3.2, ["**Dispatch**", "every free counter", "calls the next customer", "type 2 first"],
             "key", 26), "fade", 2.0, 0.4)
    yb = ys[-1] + bh + 0.45
    A.fx(arrow(sp, [(xd + wd / 2, my + 1.6), (xd + wd / 2, yb), (xl + wl / 2, yb), (xl + wl / 2, my + 1.2)], C["NOTE"], 2.2),
         "fade", 2.5, 0.4)
    A.fx(mt(sp, (xl + xd + wd) / 2, yb + 0.15, "repeat until the bank is empty", "center", "top", 26, italic=True,
            color=C["NOTE"]), "fade", 2.5, 0.4)


def days(A, x, y, w, h):
    """The 100 simulated days of the current bank: one dot per day, the mean and its 95% interval."""
    dv = R["days_current"]
    m, hw = SC["Current"]["wait_Q2"]
    ax = Ax(A, (x, y, w, h), (0, 101), (0, 160), [(v, f"{v}") for v in (1, 20, 40, 60, 80, 100)],
            [(v, f"{v}") for v in (0, 40, 80, 120, 160)], xlabel="Simulated day", ylabel="Mean wait of the day (min)")
    A.fx(ax.fill([0, 101], m - hw, [m + hw, m + hw], C["HOT_T"]), "fade", 2.6, 0.4)
    for k, v in enumerate(dv):
        A.fx(ax.mark(k + 1, v, DARK, "o", 5, face=DARK), "zoom", 0.2 + 0.022 * k, 0.15)
    A.fx(ax.seg([(0, m), (101, m)], ACC, 2.4), "wipe-r", 2.6, 0.5)
    A.fx(ax.text(100, 118, f"mean {m:.1f}  ±  {hw:.1f} min", 17, "right", "center", True, color=ACC), "fade", 3.0, 0.4)
    A.fx(ax.text(2, 155, f"days range from {min(dv):.0f} to {max(dv):.0f} min", 15, "left", "center", color=C["NOTE"]),
         "fade", 2.3, 0.4)


def parity(A, x, y, w, h):
    v = R["verification"]
    ax = Ax(A, (x, y, w, h), (0, 40), (0, 40), [(t, f"{t}") for t in (0, 10, 20, 30, 40)],
            [(t, f"{t}") for t in (0, 10, 20, 30, 40)], xlabel="Mean wait, Erlang-C formula (min)",
            ylabel="Mean wait, our simulator (min)", grid="both")
    A.fx(ax.seg([(0, 0), (40, 40)], C["NOTE"], 1.3, "--"), "wipe-r", 0.2, 0.8)
    A.fx(ax.text(1, 38, "dashed line  simulation = formula", 15, "left", "center", color=C["NOTE"]), "fade", 0.9, 0.3)
    for k, p in enumerate(v):
        t = 1.1 + 0.4 * k
        mm, hh = p["sim"]
        A.fx(ax.seg([(p["theory"], mm - hh), (p["theory"], mm + hh)], ACC, 1.6), "fade", t, 0.3)
        A.fx(ax.mark(p["theory"], mm, ACC, "o", 9, face=ACC), "zoom", t, 0.3)
        A.fx(ax.text(p["theory"] + (-0.9 if p["m"] == 1 else 0.9), mm + (1.8 if p["m"] == 1 else -1.0 if mm < 5 else -2.0),
                     f"M/M/{p['m']}  ρ = {p['rho']:.2f}", 15, "right" if p["m"] == 1 else "left", "center", color=C["INK"]), "fade", t + 0.1, 0.3)


# ==== results ===========================================================================================================
def clock(m):
    hh, mm = divmod(int(round(9 * 60 + 15 + m)), 60)
    return f"{hh}:{mm:02d}"


def profile(A, x, y, w, h, keys=("Current", "I", "IIIb", "IV")):
    ax = Ax(A, (x, y, w, h), (0, 600), (0, 26), [(m, clock(m)) for m in range(0, 601, 120)],
            [(v, f"{v}") for v in (0, 5, 10, 15, 20, 25)], xlabel="Time of day (h:min)", ylabel="Customers waiting in Q2")
    for m, lab, yy in ((435, "tickets\nstop", 24.6), (465, "counter 2\ncloses", 24.6)):
        A.fx(ax.seg([(m, 0), (m, 26)], C["NOTE"], 1.0, "--"), "fade", 0.1, 0.3)
        A.fx(ax.text(m + (6 if m > 450 else -6), yy, lab, 14, "left" if m > 450 else "right", "center", color=C["NOTE"]), "fade", 0.1, 0.3)
    st = {"Current": (DARK, "-", 2.8), "I": (GREY, "--", 2.4), "IIIb": (GREY, ":", 2.6), "IV": (ACC, "-", 3.2),
          "II": (ACC, "-", 3.2)}
    end = {}
    for i, k in enumerate(keys):
        col, ls, lw = st[k]
        pr = SC[k]["profile"]
        ts = [15 * j for j in range(len(pr))]
        A.fx(ax.line(ts, pr, col, lw, ls), "wipe-r", 0.4 + 0.5 * i, 2.2)
        j = max(range(len(pr)), key=lambda q: pr[q])
        end[k] = (ts[j], pr[j])
    for i, k in enumerate(keys):
        col, ls, lw = st[k]
        yy = 24.8 - 1.9 * i
        A.fx(ax.seg([(12, yy), (52, yy)], col, lw, ls), "fade", 2.4 + 0.3 * i, 0.3)
        A.fx(ax.text(60, yy, f"{LABEL[k]}   mean wait {SC[k]['wait_Q2'][0]:.1f} min", 16, "left", "center", k == "IV",
                     color=col if col != GREY else DARK), "fade", 2.4 + 0.3 * i, 0.3)


def formula(A, x, y, w, h):
    """Steady-state M/M/m against the one-day simulation, log scale."""
    f2, f3 = R["formula"][0]["Tw"], R["formula"][1]["Tw"]
    s2, s3 = SC["Current"]["wait_Q2"], SC["II"]["wait_Q2"]
    TK = [(1, "1"), (10, "10"), (100, "100"), (1000, "1000")]
    ax = Ax(A, (x, y + 0.7, w, h - 0.7), (-0.6, 1.6), (1, 1000), [(0, "2 counters\ncurrent bank"), (1, "3 counters\nalternative II")],
            TK, xlabel=SETUP, ylabel="Mean wait (min, log scale)", ylog=True)
    legend(A, x + 2.4, y + 0.2, [("formula, steady state", DARK), ("our simulation, one day", ACC)])
    for i, (fv, (sv, hw)) in enumerate(((f2, s2), (f3, s3))):
        t = 0.4 + 0.9 * i
        A.fx(ax.box(i - 0.36, i - 0.02, 1, fv, DARK, C["LINE"], 0.6), "wipe-u", t, 0.5)
        A.fx(ax.text(i - 0.19, fv * 1.12, f"{fv:.0f}" if fv > 10 else f"{fv:.1f}", 17, "center", "bottom", True,
                     color=C["INK"]), "fade", t + 0.4, 0.3)
        A.fx(ax.box(i + 0.02, i + 0.36, 1, sv, ACC, C["LINE"], 0.6), "wipe-u", t + 0.2, 0.5)
        A.fx(ax.text(i + 0.19, (sv + hw) * 1.12, f"{sv:.1f}", 17, "center", "bottom", True, color=ACC), "fade", t + 0.6, 0.3)


def waits(A, x, y, w, h):
    n = len(ORDER)
    ax = Ax(A, (x, y + 0.7, w, h - 0.7), (-0.6, n - 0.4), (0, 50), [(i, LABEL[k]) for i, k in enumerate(ORDER)],
            [(v, f"{v}") for v in (0, 10, 20, 30, 40, 50)], xlabel=SETUP, ylabel=WAIT)
    legend(A, x + 2.0, y + 0.2, [("paper, 5 days", GREY), ("our simulation, 100 days, 95% CI", ACC)])
    for i, k in enumerate(ORDER):
        t = 0.4 + 0.35 * i
        p = R["paper"][k]["wait"]
        m, hw = SC[k]["wait_Q2"]
        A.fx(ax.box(i - 0.38, i - 0.02, 0, p, GREY, C["LINE"], 0.6), "wipe-u", t, 0.5)
        A.fx(ax.text(i - 0.2, p + 0.6, f"{p:.1f}", 14, "center", "bottom", color=C["NOTE"]), "fade", t + 0.4, 0.3)
        A.fx(ax.box(i + 0.02, i + 0.38, 0, m, ACC, C["LINE"], 0.6), "wipe-u", t + 0.1, 0.5)
        A.fx(ax.seg([(i + 0.2, m - hw), (i + 0.2, m + hw)], C["INK"], 1.4), "fade", t + 0.5, 0.3)
        A.fx(ax.text(i + 0.2, m + hw + 0.6, f"{m:.1f}", 15, "center", "bottom", True, color=ACC), "fade", t + 0.5, 0.3)


def crosscheck(A, x, y, w, h):
    X = json.loads((ROOT / "crosscheck.json").read_text())["scenarios"]
    n = len(ORDER)
    ax = Ax(A, (x, y + 0.7, w, h - 0.7), (-0.6, n - 0.4), (0, 50), [(i, LABEL[k]) for i, k in enumerate(ORDER)],
            [(v, f"{v}") for v in (0, 10, 20, 30, 40, 50)], xlabel=SETUP, ylabel=WAIT)
    legend(A, x + 2.0, y + 0.2, [("our simulator", ACC), ("SimPy model", GREY)])
    for i, k in enumerate(ORDER):
        t = 0.4 + 0.35 * i
        top_o = sum(X[k]["ours"])
        for dx, key, col, bold in ((-0.2, "ours", ACC, True), (0.2, "simpy", GREY, False)):
            m, hw = X[k][key]
            if not bold and m >= 10 and abs(m + hw - top_o) < 2.5:   # wide labels would touch: lift SimPy
                hw = top_o + 3.2 - m
            A.fx(ax.box(i + dx - 0.18, i + dx + 0.18, 0, m, col, C["LINE"], 0.6), "wipe-u", t + (dx > 0) * 0.1, 0.5)
            A.fx(ax.seg([(i + dx, m - X[k][key][1]), (i + dx, m + X[k][key][1])], C["INK"], 1.4), "fade", t + 0.5, 0.3)
            A.fx(ax.text(i + dx, m + hw + 0.6, f"{m:.1f}", 15 if bold else 14, "center", "bottom", bold,
                         color=ACC if bold else C["NOTE"]), "fade", t + 0.5, 0.3)


def tail(A, x, y, w, h):
    n = len(ORDER)
    ax = Ax(A, (x, y + 0.7, w, h - 0.7), (-0.6, n - 0.4), (0, 70), [(i, LABEL[k]) for i, k in enumerate(ORDER)],
            [(v, f"{v}%") for v in (0, 20, 40, 60)], xlabel=SETUP, ylabel="Share of customers (%)")
    legend(A, x + 2.0, y + 0.2, [("wait over 15 min", GREY), ("wait over 30 min", DARK)])
    for i, k in enumerate(ORDER):
        t = 0.4 + 0.3 * i
        a, b = 100 * SC[k]["over15"][0], 100 * SC[k]["over30"][0]
        A.fx(ax.box(i - 0.38, i - 0.02, 0, a, GREY, C["LINE"], 0.6), "wipe-u", t, 0.5)
        A.fx(ax.box(i + 0.02, i + 0.38, 0, b, DARK, C["LINE"], 0.6), "wipe-u", t + 0.1, 0.5)
        A.fx(ax.text(i - 0.2, a + 1.0, f"{a:.0f}%", 15, "center", "bottom", True), "fade", t + 0.4, 0.3)
        A.fx(ax.text(i + 0.2, b + 1.0, f"{b:.0f}%", 15, "center", "bottom", True), "fade", t + 0.5, 0.3)


def reps(A, x, y, w, h):
    rr = R["reps"]
    n = len(rr)
    ax = Ax(A, (x, y, w, h), (-0.6, n - 0.4), (0, 60), [(i, f"{r['R']}") for i, r in enumerate(rr)],
            [(v, f"{v}") for v in (0, 10, 20, 30, 40, 50, 60)], xlabel="Number of simulated days, R",
            ylabel="Mean wait, current bank (min)")
    pw = R["paper"]["Current"]["wait"]
    A.fx(ax.seg([(-0.6, pw), (n - 0.4, pw)], C["NOTE"], 1.2, "--"), "fade", 0.1, 0.3)
    A.fx(ax.text(3.5, pw + 7.5, f"dashed line  paper {pw}", 16, "left", "bottom", color=C["NOTE"]), "fade", 0.1, 0.3)
    for i, r in enumerate(rr):
        t = 0.4 + 0.4 * i
        col = DARK if r["R"] == 5 else ACC
        A.fx(ax.seg([(i, r["mean"] - r["hw"]), (i, r["mean"] + r["hw"])], col, 2.6), "zoom", t, 0.35)
        A.fx(ax.mark(i, r["mean"], col, "o", 9, face=col), "zoom", t, 0.35)
        A.fx(ax.text(i, r["mean"] - r["hw"] - 1.2, f"± {r['hw']:.1f}", 16, "center", "top", True, color=col), "fade",
             t + 0.2, 0.3)
    A.fx(ax.text(-0.45, 47.5, "paper's size", 16, "left", "center", True, color=DARK), "fade", 0.6, 0.3)


def growth(A, x, y, w, h):
    gs = ["1.0", "1.1", "1.2"]
    ax = Ax(A, (x, y, w, h), (-0.3, 2.9), (0, 100), [(0, "today"), (1, "+10%"), (2, "+20%")],
            [(v, f"{v}") for v in (0, 20, 40, 60, 80, 100)], xlabel="Increase in the number of customers", ylabel=WAIT)
    st = {"Current": (DARK, 2.6), "I": (GREY, 2.2), "IIIb": (GREY, 2.2), "II": (DARK, 1.8), "IV": (ACC, 3.2)}
    off = {"IV": 3.5, "II": -3.5}
    for i, (k, (col, lw)) in enumerate(st.items()):
        ys = [R["growth"][k][g][0] for g in gs]
        es = [R["growth"][k][g][1] for g in gs]
        t = 0.4 + 0.5 * i
        A.fx(ax.line([0, 1, 2], ys, col, lw), "wipe-r", t, 0.8)
        for j, (yv, ev) in enumerate(zip(ys, es)):
            A.fx(ax.seg([(j, yv - ev), (j, yv + ev)], col, 1.4), "fade", t + 0.3, 0.3)
            A.fx(ax.mark(j, yv, col, "o", 7, face=col), "zoom", t + 0.3 * j, 0.3)
        A.fx(ax.text(2.1, ys[-1] + off.get(k, 0), f"{LABEL[k]}  {ys[-1]:.0f}", 16, "left", "center", k == "IV",
                     color=col if col != GREY else DARK), "fade", t + 0.8, 0.3)


def cost(A, x, y, w, h):
    co = R["cost"]
    ax = Ax(A, (x, y, w, h), (18.5, 27), (0, 100), [(v, f"{v}") for v in (19, 21, 23, 25, 27)],
            [(v, f"{v}") for v in (0, 20, 40, 60, 80, 100)], xlabel="Staff time paid per day (h)",
            ylabel="Customer waiting time per day (h)", grid="both")
    pos = {"Current": (0.3, 4, "left"), "I": (0.3, 4, "left"), "IIIb": (0.3, 4, "left"), "IIIa": (-0.3, 6, "right"),
           "IV": (0.3, -6, "left"), "II": (-0.3, 6, "right")}
    for i, k in enumerate(ORDER):
        c = co[k]
        col = ACC if k == "IV" else DARK
        t = 0.3 + 0.3 * i
        A.fx(ax.mark(c["teller_h"], c["wait_h"], col, "o", 13, face=col), "zoom", t, 0.3)
        dx, dy, ha = pos[k]
        A.fx(ax.text(c["teller_h"] + dx, c["wait_h"] + dy, LABEL[k], 17, ha, "center", k == "IV", color=col), "fade", t, 0.3)
    a, b = co["Current"], co["IV"]
    A.fx(ax.seg([(a["teller_h"] + 0.15, a["wait_h"] - 3), (b["teller_h"] - 0.1, b["wait_h"] + 4)], ACC, 1.6, "--"),
         "wipe-d", 2.4, 0.6)
    A.fx(ax.text((a["teller_h"] + b["teller_h"]) / 2 + 0.45, (a["wait_h"] + b["wait_h"]) / 2,
                 f"+{b['teller_h'] - a['teller_h']:.1f} staff h\n−{a['wait_h'] - b['wait_h']:.0f} customer h", 16,
                 "left", "center", True, color=ACC, ls=1.15), "fade", 2.9, 0.4)


def meets(curve, wait):
    """The new teller's mean service time at which our wait reaches the paper's, read off the curve."""
    xs = [float(k) for k in curve]
    ys = [v[0] for v in curve.values()]
    return next(x0 + (x1 - x0) * (wait - y0) / (y1 - y0) for x0, x1, y0, y1 in zip(xs, xs[1:], ys, ys[1:]) if y0 <= wait <= y1)


def speed(A, x, y, w, h):
    """The mean wait with a slower new teller, and where it meets the paper's waits."""
    ax = Ax(A, (x, y, w, h), (6.4, 13.4), (0, 30), [(v, f"{v}") for v in range(7, 14)], [(v, f"{v}") for v in range(0, 31, 5)],
            xlabel="Mean service time of the new teller (min)", ylabel=WAIT)
    for n, (key, name, col) in enumerate((("IIIb", "III.b", DARK), ("IV", "III.a and IV", ACC), ("II", "II", ACC))):
        c = R["slow_teller"][key]
        xs, ys = [float(k) for k in c], [v[0] for v in c.values()]
        A.fx(ax.line(xs, ys, col, 2.6, "--" if key == "II" else "-"), "wipe-r", 0.2 + 0.3 * n, 0.8)
        A.fx(ax.text(7.6 if key == "IV" else 6.95, {"IIIb": ys[0] + 1.0, "IV": 7.6, "II": ys[0] - 0.8}[key], name, 19, "left", "top" if key == "II" else "bottom", True, color=col), "fade", 0.2 + 0.3 * n, 0.3)
    for key, lab, dy in (("II", "II", -1.0), ("IIIa", "III.a", 0.5), ("IV", "IV", 1.2)):
        v = R["paper"][key]["wait"]
        xv = meets(R["slow_teller"]["II" if key == "II" else "IV"], v)
        A.fx(ax.mark(xv, v, DARK, "D", 12, face=DARK), "zoom", 1.4, 0.3)
        A.fx(ax.text(xv - (0.15 if key == "IIIa" else 0), v + dy, f"{lab}  {v:.1f}", 18, "right" if key == "IIIa" else "center", "top" if dy < 0 else "bottom", True, color=C["NOTE"]), "fade", 1.5, 0.3)
    A.fx(ax.text(6.95, 28.6, "◆  the paper's waits, III.b is at 32.1", 18, "left", "center", color=C["NOTE"]), "fade", 1.5, 0.3)


def little(A, x, y, w, h):
    """Customers per day hidden in each of the paper's result tables, N = L T / W."""
    lt = ST["little"]
    ours = SC["Current"]["customers"][0]
    n = len(ORDER)
    ax = Ax(A, (x, y, w, h), (-0.6, n - 0.4), (120, 160), [(i, LABEL[k]) for i, k in enumerate(ORDER)],
            [(v, f"{v}") for v in range(120, 161, 10)], xlabel=SETUP, ylabel="Customers per day, N = L T / W")
    A.fx(ax.seg([(-0.6, ours), (n - 0.4, ours)], ACC, 1.8), "wipe-r", 0.1, 0.4)
    A.fx(ax.text(-0.5, ours - 0.8, f"our simulation  {ours:.0f}", 18, "left", "top", True, color=ACC), "fade", 0.3, 0.3)
    A.fx(ax.seg([(-0.6, 129), (n - 0.4, 129)], C["NOTE"], 1.6, "--"), "wipe-r", 0.5, 0.4)
    A.fx(ax.text(-0.5, 128.2, "paper, in its text  129", 18, "left", "top", color=C["NOTE"]), "fade", 0.7, 0.3)
    for i, k in enumerate(ORDER):
        v = lt[k]["n465" if k == "IV" else "n600"]
        t = 1.0 + 0.25 * i
        A.fx(ax.mark(i, v, DARK, "D", 11, face=DARK), "zoom", t, 0.3)
        A.fx(ax.text(i, v + 1.4, f"{v:.0f}" + ("\nif T = 465" if k == "IV" else ""), 18, "center", "bottom", True,
                     color=C["NOTE"], ls=1.05), "fade", t + 0.1, 0.3)


# ==== statistical analysis (lecture 9), from ../stats.json ===============================================================
ST = json.loads((ROOT / "stats.json").read_text())


def scatter2(A, x, y, w, h):
    """Scatter diagrams (x_i, x_i+1): successive customers of one day, then successive days."""
    ind = ST["independence"]
    gap = 1.2
    pw = (w - gap) / 2
    cp, dp = ind["cust_pairs"], ind["day_pairs"]
    cm = 10 * math.ceil(max(max(p) for p in cp) / 10)
    dm = 20 * math.ceil(max(max(p) for p in dp) / 20)
    for k, (pairs, top, lab, r1, t0, unit) in enumerate(
            ((cp, cm, "customer", ind["r1_cust_day"], 0.2, "Wait of customer"),
             (dp, dm, "day", ind["r1_days"], 1.6, "Mean wait of day"))):
        st = top // 4
        tk = [(v, f"{v}") for v in range(0, top + 1, st)]
        ax = Ax(A, (x + k * (pw + gap), y + 0.9, pw, h - 0.9), (0, top), (0, top), tk, tk,
                xlabel=f"{unit} i (min)", ylabel=f"{unit} i + 1 (min)", grid="both")
        A.fx(mt(A.s.shapes, x + k * (pw + gap) + pw / 2, y + 0.35,
                f"successive {lab}s   r₁ = {r1:.2f}", "center", "center", 30, True,
                color=C["INK"]), "fade", t0, 0.3)
        for j, (a, b) in enumerate(pairs):
            A.fx(ax.mark(a, b, DARK if k == 0 else ACC, "o", 4.5, face=DARK if k == 0 else ACC), "zoom",
                 t0 + 0.2 + 1.0 * j / len(pairs), 0.12)


def clt(A, x, y, w, h):
    """Histogram of the 100 daily means (k = floor(sqrt(n)) bins) and the 95% interval of their mean."""
    c = ST["clt"]
    hs = c["hist"]
    k, lo, bw = hs["k"], hs["lo"], hs["width"]
    top = 5 * math.ceil(max(hs["count"]) / 5) + 5
    edges = [lo + bw * j for j in range(k + 1)]
    ax = Ax(A, (x, y, w, h), (lo, hs["hi"]), (0, top), [(e, f"{e:g}") for e in edges],
            [(v, f"{v}") for v in range(0, top + 1, 5)], xlabel="Mean wait of one day (min)",
            ylabel="Number of days")
    for j, n in enumerate(hs["count"]):
        if n:
            A.fx(ax.box(edges[j], edges[j + 1], 0, n, LIGHT, C["LINE"], 0.6), "wipe-u", 0.3 + 0.12 * j, 0.4)
            A.fx(ax.text(edges[j] + bw / 2, n + 0.4, f"{n}", 16, "center", "bottom", color=C["NOTE"]), "fade",
                 0.4 + 0.12 * j, 0.3)
    m, hw = c["mean"], c["hw"]
    yb = top - 1.5
    with ax.group("interval") as gi:
        ax.seg([(m - hw, yb), (m + hw, yb)], ACC, 3.0)
        for e in (m - hw, m + hw):
            ax.seg([(e, yb - 0.8), (e, yb + 0.8)], ACC, 3.0)
        ax.mark(m, yb, ACC, "o", 7, face=ACC)
    A.fx(gi, "fade", 2.0, 0.4)
    A.fx(ax.seg([(m, 0), (m, yb - 1.0)], ACC, 1.2, "--"), "wipe-u", 2.0, 0.4)
    A.fx(ax.text(m + hw + 2.0, yb, f"mean {m:.1f} ± {hw:.1f}, 95% interval of the mean", 17, "left", "center",
                 True, color=ACC), "fade", 2.3, 0.4)


OURS_T = "E4E4E4"


def wait_hist(A, x, y, w, h):
    """Relative-frequency histograms of every customer's wait, current bank and IV, 10-minute bins."""
    cu = ST["customers"]
    hc, hv = cu["Current"]["hist"], cu["IV"]["hist"]
    k, bw = hc["k"], hc["width"]
    ax = Ax(A, (x, y + 0.7, w, h - 0.7), (0, hc["hi"]), (0, 0.8), [(v, f"{v:g}") for v in range(0, 121, 30)] + [(145, "over 140")],
            [(v, f"{int(100 * v)}") for v in (0, 0.2, 0.4, 0.6, 0.8)], xlabel="Wait in Q2 (min)",
            ylabel="Share of customers (%)")
    legend(A, x + 2.2, y + 0.1, [("current bank", DARK), ("alternative IV", ACC)])
    for j in range(k):
        x0 = j * bw
        t = 0.3 + 0.08 * j
        if hc["rel"][j]:
            A.fx(ax.box(x0 + 0.5, x0 + bw / 2, 0, hc["rel"][j], DARK, C["LINE"], 0.5), "wipe-u", t, 0.35)
        if hv["rel"][j] > 0.002:
            A.fx(ax.box(x0 + bw / 2, x0 + bw - 0.5, 0, hv["rel"][j], ACC, C["LINE"], 0.5), "wipe-u", t + 0.6, 0.35)
    A.fx(ax.seg([(15, 0), (15, 0.7)], C["NOTE"], 1.3, "--"), "fade", 1.9, 0.3)
    A.fx(ax.text(16, 0.45, "15 min", 16, "left", "center", color=C["NOTE"]), "fade", 1.9, 0.3)
    A.fx(ax.text(hv["width"] + 3, hv["rel"][0] - 0.02, f"IV  {100 * hv['rel'][0]:.0f}% under 10 min", 17,
                 "left", "center", True, color=ACC), "fade", 1.7, 0.3)


def boxes(A, x, y, w, h):
    """Box plots of the 100 daily mean waits of every alternative (lowest, Q1, median, Q3, highest)."""
    dd = ST["days"]
    top = 20 * math.ceil(max(dd[k]["max"] for k in ORDER) / 20)
    ax = Ax(A, (x, y + 0.7, w, h - 0.7), (-0.6, len(ORDER) - 0.4), (0, top), [(i, LABEL[k]) for i, k in enumerate(ORDER)],
            [(v, f"{v}") for v in range(0, top + 1, 20)], xlabel=SETUP, ylabel="Mean wait of one day (min)")
    legend(A, x + 2.2, y + 0.1, [("100 simulated days", ACC), ("paper, mean of 5 runs", C["NOTE"])])
    for i, k in enumerate(ORDER):
        s = dd[k]
        t = 0.3 + 0.35 * i
        with ax.group(f"box {k}") as g:
            ax.seg([(i, s["min"]), (i, s["q1"])], C["INK"], 1.3)
            ax.seg([(i, s["q3"]), (i, s["max"])], C["INK"], 1.3)
            ax.seg([(i - 0.12, s["min"]), (i + 0.12, s["min"])], C["INK"], 1.3)
            ax.seg([(i - 0.12, s["max"]), (i + 0.12, s["max"])], C["INK"], 1.3)
            ax.box(i - 0.27, i + 0.27, s["q1"], s["q3"], OURS_T, C["INK"], 0.9)
            ax.seg([(i - 0.27, s["median"]), (i + 0.27, s["median"])], ACC, 2.6)
        A.fx(g, "fade", t, 0.4)
        pw = R["paper"][k]["wait"]
        A.fx(ax.mark(i + 0.42, pw, C["NOTE"], "D", 7, face=C["NOTE"]), "zoom", t + 0.2, 0.3)


class Small(Ax):
    """The same axes for a figure of several panels."""
    TITLE = 23


def _at(*hours):
    return [(60 * v - 555, clock(60 * v - 555)) for v in hours]


# axis name, limits and ticks of each metric: for the box plots, then for the intervals of the means
PANEL = {"wait": ("Mean wait (min)", None, ((0, 50), [0, 15, 30, 45])),
         "longest": ("Longest wait (min)", None, ((0, 160), [0, 50, 100, 150])),
         "over15": ("Over 15 min (%)", ((0, 100), [0, 25, 50, 75, 100]), ((0, 75), [0, 25, 50, 75])),
         "line": ("Customers in line", ((0, 30), [0, 10, 20, 30]), ((0, 12), [0, 4, 8, 12])),
         "busy": ("Counters busy (%)", ((40, 105), [40, 60, 80, 100]), ((60, 100), [60, 70, 80, 90, 100])),
         "end": ("Last one leaves (h:min)", ((400, 860), _at(17, 19, 21, 23)), ((435, 600), _at(17, 18, 19)))}


def _panels(A, x, y, w, h, names, cols, which):
    gx, gy, rows = 0.5, 0.35, math.ceil(len(names) / cols)
    pw, ph = (w - gx * (cols - 1)) / cols, (h - gy * (rows - 1)) / rows
    for j, m in enumerate(names):
        lab, *lim = PANEL[m]
        ylim, tk = lim[which]
        ax = Small(A, (x + j % cols * (pw + gx), y + j // cols * (ph + gy), pw, ph), (-0.6, len(ORDER) - 0.4), ylim,
                   [(i, LABEL[k]) for i, k in enumerate(ORDER)], [v if isinstance(v, tuple) else (v, f"{v}") for v in tk],
                   xlabel=SETUP, ylabel=lab, tfs=10)
        yield j, m, ax


def metric_boxes(A, x, y, w, h):
    """Box plots of four more metrics, one value per simulated day (lowest, quartiles, median, highest)."""
    for j, m, ax in _panels(A, x, y, w, h, ("line", "over15", "busy", "end"), 2, 0):
        for i, k in enumerate(ORDER):
            s = ST["metrics"][k][m]
            with ax.group(f"box {m} {k}") as g:
                for a, b in (("min", "q1"), ("q3", "max")):
                    ax.seg([(i, s[a]), (i, s[b])], C["INK"], 1.3)
                for a in ("min", "max"):
                    ax.seg([(i - 0.12, s[a]), (i + 0.12, s[a])], C["INK"], 1.3)
                ax.box(i - 0.27, i + 0.27, s["q1"], s["q3"], OURS_T, C["INK"], 0.9)
                ax.seg([(i - 0.27, s["median"]), (i + 0.27, s["median"])], ACC, 2.6)
            A.fx(g, "fade", 0.3 + 0.3 * j + 0.1 * i, 0.4)


def metric_cis(A, x, y, w, h):
    """The mean of every metric with its 95% interval from 100 days."""
    for j, m, ax in _panels(A, x, y, w, h, tuple(PANEL), 3, 1):
        for i, k in enumerate(ORDER):
            s, col = ST["metrics"][k][m], ACC if k == "IV" else DARK if k != "Current" else C["INK"]
            with ax.group(f"interval {m} {k}") as g:
                ax.seg([(i, s["mean"] - s["hw"]), (i, s["mean"] + s["hw"])], col, 3.0)
                for e in (-1, 1):
                    ax.seg([(i - 0.13, s["mean"] + e * s["hw"]), (i + 0.13, s["mean"] + e * s["hw"])], col, 2.0)
                ax.mark(i, s["mean"], col, "o", 8, face=col)
            A.fx(g, "fade", 0.3 + 0.2 * j + 0.08 * i, 0.4)


def diffs(A, x, y, w, h):
    """Paired differences d = A - B with their 95% intervals: an interval that holds 0 keeps H0 (equal means)."""
    rows = [p for p in ST["paired"]]
    n = len(rows)
    lo, hi = -20, 80                                  # room for the labels right of the intervals
    ax = Ax(A, (x, y, w, h), (lo, hi), (n - 0.4, -0.6), [(v, f"{v:+d}" if v else "0") for v in range(lo, 41, 10)],
            [(i, f"{LABEL[p['a']]} − {LABEL[p['b']]}") for i, p in enumerate(rows)],
            xlabel="Difference in mean wait, d̄ ± 95% interval (min)", ylabel="Setups compared, A − B", grid="x")
    A.fx(ax.seg([(0, -0.6), (0, n - 0.4)], C["INK"], 1.6, "--"), "fade", 0.2, 0.3)
    for i, p in enumerate(rows):
        t = 0.5 + 0.35 * i
        hw = p["crit"] * p["sd"] / math.sqrt(p["n"])
        col = ACC if p["reject"] else DARK
        if hw:
            A.fx(ax.seg([(p["dbar"] - hw, i), (p["dbar"] + hw, i)], col, 3.0), "wipe-r", t, 0.3)
        A.fx(ax.mark(p["dbar"], i, col, "o", 9, face=col), "zoom", t, 0.3)
        lab = ("identical every day" if p["identical"] else
               ("reject H₀   " if p["reject"] else "keep H₀   ") + _ptxt(p["p"]))
        A.fx(ax.text(max(p["dbar"] + hw, 0.3) + 1.6, i, lab, 17, "left", "center", p["reject"], color=col), "fade",
             t + 0.2, 0.3)


def _ptxt(p):
    return "p < 0.001" if p < 0.001 else f"p = {p:.3f}" if p < 0.0995 else f"p = {p:.2f}"


def vs_paper(A, x, y, w, h):
    """Our mean and the paper's with 95% intervals: ours from 100 days, the paper's from only 5."""
    vp = ST["vs_paper"]
    ax = Ax(A, (x, y + 0.7, w, h - 0.7), (-0.6, len(ORDER) - 0.4), (0, 75), [(i, LABEL[k]) for i, k in enumerate(ORDER)],
            [(v, f"{v}") for v in range(0, 71, 10)], xlabel=SETUP, ylabel=WAIT)
    legend(A, x + 2.2, y + 0.1, [("ours, 100 days", ACC), ("paper, 5 days, interval from our spread", DARK)])
    for i, k in enumerate(ORDER):
        v = vp[k]
        t = 0.3 + 0.4 * i
        A.fx(ax.seg([(i - 0.12, v["mean"] - v["hw"]), (i - 0.12, v["mean"] + v["hw"])], ACC, 3.0), "wipe-u", t, 0.35)
        A.fx(ax.mark(i - 0.12, v["mean"], ACC, "o", 9, face=ACC), "zoom", t, 0.3)
        lo, hi = max(v["paper"] - v["hw_paper"], 0), v["paper"] + v["hw_paper"]
        A.fx(ax.seg([(i + 0.16, lo), (i + 0.16, hi)], DARK, 3.0), "wipe-u", t + 0.15, 0.35)
        A.fx(ax.mark(i + 0.16, v["paper"], DARK, "D", 9, face=DARK), "zoom", t + 0.15, 0.3)
        A.fx(ax.text(i + 0.04, max(v["mean"] + v["hw"], hi) + 1.2, ("differs\n" if v["reject"] else "borderline\n" if v["p"] < 0.1 else "agrees\n") + _ptxt(v["p"]),
                     15, "center", "bottom", v["reject"], color="C92025" if v["reject"] else ACC, ls=1.1), "fade",
             t + 0.3, 0.3)


def five_runs(A, x, y, w, h):
    """The paper's 5-day experiment repeated 600 times with our simulator; the paper's value on top."""
    gap = 1.3
    pw_ = (w - gap) / 2
    for j, (k, lab, step) in enumerate((("Current", "Current bank", 16), ("II", "Alternative II", 2))):
        f = ST["five_runs"][k]
        hs, pv = f["hist"], R["paper"][k]["wait"]
        hi = 96 if k == "Current" else 12
        top = 50 * math.ceil(max(hs["count"]) / 50) + 50
        x0 = x + j * (pw_ + gap)
        t0 = 0.2 + 1.6 * j
        ax = Ax(A, (x0, y + 0.9, pw_, h - 0.9), (0, hi), (0, top), [(v, f"{v}") for v in range(0, hi + 1, step)],
                [(v, f"{v}") for v in range(0, top + 1, 50)], xlabel="Mean wait of 5 days (min)",
                ylabel="Number of experiments")
        A.fx(mt(A.s.shapes, x0 + pw_ / 2, y + 0.35, lab, "center", "center", 30, True, color=C["INK"]), "fade", t0, 0.3)
        for b, n in enumerate(hs["count"]):
            if n and hs["width"] * b < hi:
                A.fx(ax.box(hs["width"] * b, hs["width"] * (b + 1), 0, n, LIGHT, C["LINE"], 0.6), "wipe-u", t0 + 0.05 * b, 0.4)
        A.fx(ax.seg([(pv, 0), (pv, top * 0.86)], RED, 2.6), "wipe-u", t0 + 0.8, 0.4)
        A.fx(ax.text(pv, top * 0.87, f"paper {pv}\n{100 * f['share_ge']:.0f}% as high" if f["share_ge"] > 0.05 else
                     f"paper {pv}\n{100 * f['share_ge']:.1f}% as high", 18, "center", "bottom", True, color=RED, ls=1.1), "fade",
             t0 + 1.0, 0.3)


def vs_simpy(A, x, y, w, h):
    """Two-sample t-test as a picture: the 95% intervals of both implementations per setup, and p."""
    vs = ST["vs_simpy"]
    ax = Ax(A, (x, y + 0.7, w, h - 0.7), (-0.6, len(ORDER) - 0.4), (0, 60), [(i, LABEL[k]) for i, k in enumerate(ORDER)],
            [(v, f"{v}") for v in range(0, 61, 10)], xlabel=SETUP, ylabel=WAIT)
    legend(A, x + 2.2, y + 0.1, [("our simulator, 95% interval", ACC), ("SimPy model, 95% interval", DARK)])
    for i, k in enumerate(ORDER):
        v = vs[k]
        t = 0.3 + 0.4 * i
        top = 0
        for dx, m, se, col in ((-0.13, v["ours"], v["se_ours"], ACC), (0.13, v["simpy"], v["se_simpy"], DARK)):
            hw = 1.984 * se                       # 95% interval of each mean, t with 99 d.f.
            A.fx(ax.seg([(i + dx, m - hw), (i + dx, m + hw)], col, 3.0), "wipe-u", t, 0.35)
            A.fx(ax.mark(i + dx, m, col, "o", 8, face=col), "zoom", t, 0.3)
            top = max(top, m + hw)
        A.fx(ax.text(i, top + 1.5, f"keep H₀\n{_ptxt(v['p'])}", 16, "center", "bottom", False, color=ACC, ls=1.1), "fade",
             t + 0.3, 0.3)
