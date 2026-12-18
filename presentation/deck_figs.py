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
import perf_native as P  # noqa: E402
from perf_native import C, N, Ax, arrow, box, line, mt, token, travel  # noqa: E402
from native import oval, poly, rect  # noqa: E402

R = json.loads((ROOT / "results.json").read_text())
SC = R["scenarios"]
ORDER = ["Current", "I", "II", "IIIa", "IIIb", "IV"]
LABEL = {"Current": "Current", "I": "I", "II": "II", "IIIa": "III.a", "IIIb": "III.b", "IV": "IV"}


def palette():
    """Grey and steel blue only (virtualization-survey style)."""
    C.update(INK="222222", NOTE="5E5E5E", LINE="555555", GRID="EDEDED", ZONE="F7F7F7", WIRE="555555", DARK="555555",
             OURS="4A6380", OURS_T="DCE4EE", BASE="8C8C8C", ALT="BDBDBD", ALT_T="EDEDED", HOT="4A6380", HOT_T="DCE4EE",
             MID="4A6380", ORC="8C8C8C", RL="8C8C8C")
    N.BAR.update({"base": C["BASE"], "alt": C["ALT"], "ours": C["OURS"], "hot": C["HOT"]})


ACC, GREY, DARK, LIGHT = "4A6380", "BDBDBD", "8C8C8C", "D6D6D6"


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
            A.fx(rect(sp, xq + j * 0.7, cy - 0.5, 0.7, 1.0, "FFFFFF", C["LINE"], 1.8), "fade", t, 0.3)
        A.fx(mt(sp, xq + 1.75, cy - 0.65, lab, "center", "bottom", 28, True), "fade", t, 0.3)
        if sub:
            A.fx(mt(sp, xq + 1.75, cy + 0.65, sub, "center", "top", 24, color=C["NOTE"]), "fade", t, 0.3)
        A.fx(arrow(sp, [(xt + bw, mid), (xf, mid), (xf, cy), (xq, cy)]), "fade", t, 0.3)
    A.fx(mt(sp, xf - 0.2, (mid + cy2) / 2, "types 1 2", "right", "center", 24, italic=True, color=C["NOTE"]), "fade", 0.8, 0.3)
    A.fx(mt(sp, xf - 0.2, (mid + cy3) / 2, "type 3", "right", "center", 24, italic=True, color=C["NOTE"]), "fade", 1.2, 0.3)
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


# ==== input data ========================================================================================================
def chi2(A, x, y, w, h):
    rows = R["chi2"]["rows"]
    n = len(rows)
    ax = Ax(A, (x, y + 0.7, w, h - 0.7), (-0.6, n - 0.4), (0, 28), [(i, r["cls"]) for i, r in enumerate(rows)],
            [(v, f"{v}") for v in (0, 5, 10, 15, 20, 25)], xlabel="minutes between two type 1 customers",
            ylabel="customers", tfs=13)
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
            [(v, f"{v}") for v in (0, 40, 80, 120, 160)], xlabel="simulated day", ylabel="mean wait that day (min)")
    A.fx(ax.fill([0, 101], m - hw, [m + hw, m + hw], C["HOT_T"]), "fade", 2.6, 0.4)
    for k, v in enumerate(dv):
        A.fx(ax.mark(k + 1, v, DARK, "o", 5, face=DARK), "zoom", 0.2 + 0.022 * k, 0.15)
    A.fx(ax.seg([(0, m), (101, m)], ACC, 2.4), "wipe-r", 2.6, 0.5)
    A.fx(ax.text(100, 118, f"blue line  mean {m:.1f}  ±  {hw:.1f} min", 17, "right", "center", True, color=ACC), "fade", 3.0, 0.4)
    A.fx(ax.text(2, 155, f"days range from {min(dv):.0f} to {max(dv):.0f} min", 15, "left", "center", color=C["NOTE"]),
         "fade", 2.3, 0.4)


def parity(A, x, y, w, h):
    v = R["verification"]
    ax = Ax(A, (x, y, w, h), (0, 40), (0, 40), [(t, f"{t}") for t in (0, 10, 20, 30, 40)],
            [(t, f"{t}") for t in (0, 10, 20, 30, 40)], xlabel="Erlang-C formula, mean wait (min)",
            ylabel="our event loop (min)", grid="both")
    A.fx(ax.seg([(0, 0), (40, 40)], C["NOTE"], 1.3, "--"), "wipe-r", 0.2, 0.8)
    A.fx(ax.text(1, 38, "dashed line  simulation = formula", 15, "left", "center", color=C["NOTE"]), "fade", 0.9, 0.3)
    for k, p in enumerate(v):
        t = 1.1 + 0.4 * k
        mm, hh = p["sim"]
        A.fx(ax.seg([(p["theory"], mm - hh), (p["theory"], mm + hh)], ACC, 1.6), "fade", t, 0.3)
        A.fx(ax.mark(p["theory"], mm, ACC, "o", 9, face=ACC), "zoom", t, 0.3)
        A.fx(ax.text(p["theory"] + 0.9, mm - (2.4 if p["m"] == 3 and p["rho"] > 0.8 else -0.6),
                     f"M/M/{p['m']}  ρ = {p['rho']:.2f}", 15, "left", "center", color=C["INK"]), "fade", t + 0.1, 0.3)


# ==== results ===========================================================================================================
def clock(m):
    hh, mm = divmod(int(round(9 * 60 + 15 + m)), 60)
    return f"{hh}:{mm:02d}"


def profile(A, x, y, w, h, keys=("Current", "I", "IIIb", "IV")):
    ax = Ax(A, (x, y, w, h), (0, 600), (0, 22), [(m, clock(m)) for m in range(0, 601, 120)],
            [(v, f"{v}") for v in (0, 5, 10, 15, 20)], xlabel="time of day", ylabel="customers waiting in Q2")
    for m, lab, yy in ((435, "tickets stop", 21.2), (465, "counter 2 closes", 19.2)):
        A.fx(ax.seg([(m, 0), (m, 22)], C["NOTE"], 1.0, "--"), "fade", 0.1, 0.3)
        A.fx(ax.text(m + 6, yy, lab, 14, "left", "center", color=C["NOTE"]), "fade", 0.1, 0.3)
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
        yy = 20.5 - 2.0 * i
        A.fx(ax.seg([(12, yy), (52, yy)], col, lw, ls), "fade", 2.4 + 0.3 * i, 0.3)
        A.fx(ax.text(60, yy, f"{LABEL[k]}   mean wait {SC[k]['wait_Q2'][0]:.1f} min", 16, "left", "center", k == "IV",
                     color=col if col != GREY else DARK), "fade", 2.4 + 0.3 * i, 0.3)


def formula(A, x, y, w, h):
    """Steady-state M/M/m against the one-day simulation, log scale."""
    f2, f3 = R["formula"][0]["Tw"], R["formula"][1]["Tw"]
    s2, s3 = SC["Current"]["wait_Q2"], SC["II"]["wait_Q2"]
    TK = [(1, "1"), (10, "10"), (100, "100"), (1000, "1000")]
    ax = Ax(A, (x, y + 0.7, w, h - 0.7), (-0.6, 1.6), (1, 1000), [(0, "2 counters\ncurrent bank"), (1, "3 counters\nalternative II")],
            TK, ylabel="mean wait (min, log scale)", ylog=True, tfs=14)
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
            [(v, f"{v}") for v in (0, 10, 20, 30, 40, 50)], ylabel="mean wait in Q2 (min)", tfs=15)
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
            [(v, f"{v}") for v in (0, 10, 20, 30, 40, 50)], ylabel="mean wait in Q2 (min)", tfs=15)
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
            [(v, f"{v}%") for v in (0, 20, 40, 60)], ylabel="share of customers", tfs=15)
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
            [(v, f"{v}") for v in (0, 10, 20, 30, 40, 50, 60)], xlabel="simulated days R",
            ylabel="mean wait, current bank (min)")
    pw = R["paper"]["Current"]["wait"]
    A.fx(ax.seg([(-0.6, pw), (n - 0.4, pw)], C["NOTE"], 1.2, "--"), "fade", 0.1, 0.3)
    A.fx(ax.text(1.5, pw + 1.2, f"paper {pw}", 14, "center", "bottom", color=C["NOTE"]), "fade", 0.1, 0.3)
    for i, r in enumerate(rr):
        t = 0.4 + 0.4 * i
        col = DARK if r["R"] == 5 else ACC
        A.fx(ax.seg([(i, r["mean"] - r["hw"]), (i, r["mean"] + r["hw"])], col, 2.6), "zoom", t, 0.35)
        A.fx(ax.mark(i, r["mean"], col, "o", 9, face=col), "zoom", t, 0.35)
        A.fx(ax.text(i, r["mean"] - r["hw"] - 1.2, f"± {r['hw']:.1f}", 16, "center", "top", True, color=col), "fade",
             t + 0.2, 0.3)
    A.fx(ax.text(0.2, 52, "the paper used 5", 15, "left", "center", True, color=DARK), "fade", 0.6, 0.3)


def growth(A, x, y, w, h):
    gs = ["1.0", "1.1", "1.2"]
    ax = Ax(A, (x, y, w, h), (-0.3, 2.9), (0, 100), [(0, "today"), (1, "+10%"), (2, "+20%")],
            [(v, f"{v}") for v in (0, 20, 40, 60, 80, 100)], xlabel="more customers", ylabel="mean wait in Q2 (min)")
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
            [(v, f"{v}") for v in (0, 20, 40, 60, 80, 100)], xlabel="staff hours paid per day",
            ylabel="customer hours waiting per day", grid="both")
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
