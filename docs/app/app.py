"""The bank simulator as an app: choose the inputs, run it, read the outputs. No code on screen.

    streamlit run app.py

Every number comes from bank_sim.simulate, the same engine as the report and the slides.
"""
import asyncio
import base64
import bisect
import functools
import json
import math
import statistics
import time
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

import bank_sim as B

# blue = your bank, grey = today's bank, red = trouble (a long wait, a broken counter); the 3D story and the report use the same
BLUE, RED, GREY, INK, NOTE, GRID = "#4A6380", "#C92025", "#8C8C8C", "#222222", "#5E5E5E", "#E1E3E5"
PAPER = json.loads((Path(__file__).parent / "results.json").read_text())["paper"]
LABEL = {"Current": "Today's bank", "I": "I  Training", "II": "II  Third counter", "IIIa": "III.a  Third counter, no table",
         "IIIb": "III.b  Third counter to 13:00, no table", "IV": "IV  Third counter, no table, all to 17:00"}
UNTIL = {"13:00": 225.0, "17:00": B.T_17, "bank is empty": None}
MAX_COUNTERS = 5
DEFAULTS = dict(scale=0, mtbf=180, repair=12)
VIEWS = ["Watch one day", "Run many days", "Compare the setups"]

st.set_page_config(page_title="Bank Queue Simulator", layout="wide")
st.markdown(f"""<style>
.block-container {{padding: 1rem 2.6rem 2rem; max-width: 1760px}}  header {{display: none !important}}
h1 {{font-size: 2.3rem !important; font-weight: 600 !important; letter-spacing: -.015em; padding: 0 !important}}
h2 {{font-size: 1.5rem !important; font-weight: 600 !important; padding: 0 0 .7rem !important}}
h3 {{font-size: 1.35rem !important; font-weight: 600 !important; padding: .3rem 0 .4rem !important}}
h4 {{font: 600 1.05rem "Source Sans", "Source Sans Pro", sans-serif !important; padding: .6rem 0 .35rem !important; border-top: 1px solid {GRID}}}
[data-testid=stVerticalBlock] {{gap: .65rem}}
[data-testid=stMetricValue] {{font-size: 1.7rem; font-variant-numeric: tabular-nums}}
</style>""", unsafe_allow_html=True)
ss = st.session_state


# ---- inputs ----------------------------------------------------------------------------------------------------------
def load_preset():
    """Fill the input boxes with one of the paper's setups."""
    sc = B.SCENARIOS[ss.preset]
    ss.n = len(sc["counters"])
    ss.table = sc["table"] is not None
    for i, (name, mean, close, fails) in enumerate(sc["counters"]):
        ss[f"name{i}"], ss[f"mean{i}"], ss[f"fails{i}"] = name, mean, fails
        ss[f"until{i}"] = next(k for k, v in UNTIL.items() if v == close)


def new_counters():
    """A counter added by hand starts as the paper's new counter and takes the first free number."""
    for i in range(ss.n):
        used = [ss[f"name{j}"] for j in range(i)]
        if f"name{i}" not in ss or ss[f"name{i}"] in used:
            ss[f"name{i}"] = next(f"Counter {j}" for j in range(1, 9) if f"Counter {j}" not in used)
        ss.setdefault(f"mean{i}", 6.92)
        ss.setdefault(f"until{i}", "17:00")
        ss.setdefault(f"fails{i}", False)


if "preset" not in ss:
    ss.preset, ss.view = "IV", VIEWS[0]
    load_preset()
for k in [k for k in ss if k[:-1] in ("name", "mean", "until", "fails")] + [k for k in ("preset", "n", "table", "view") if k in ss]:
    ss[k] = ss[k]                                  # keep the values of boxes that are not on screen


def inputs():
    """Draw the input panel; returns (scenario, options of simulate)."""
    st.header("Input")
    st.selectbox("Start from one of the paper's setups", list(LABEL), key="preset", format_func=LABEL.get, on_change=load_preset)
    st.markdown("#### Counters")
    st.number_input("How many", 1, MAX_COUNTERS, key="n", on_change=new_counters)
    head = st.columns([1.15, 1.15, 1.75, 0.95])
    for c, t in zip(head, ("", "Minutes", "Works until", "Breaks")):
        c.caption(t)
    counters = []
    for i in range(ss.n):
        c = st.columns([1.15, 1.15, 1.75, 0.95], vertical_alignment="center")
        c[0].write(ss[f"name{i}"])
        mean = c[1].number_input("Minutes per customer", 1.0, 20.0, step=0.1, key=f"mean{i}", label_visibility="collapsed")
        until = c[2].selectbox("Works until", list(UNTIL), key=f"until{i}", label_visibility="collapsed")
        fails = c[3].checkbox("Breaks down", key=f"fails{i}", label_visibility="collapsed")
        counters.append((ss[f"name{i}"], mean, UNTIL[until], fails))
    st.checkbox("Information table, open 9:15 to 12:15", key="table")
    st.markdown("#### Customers and breakdowns")
    scale = st.slider("Customers, compared with today", -30, 50, DEFAULTS["scale"], 5, format="%d%%")
    a, b = st.columns(2)
    mtbf = a.slider("Breaks every (min)", 60, 600, DEFAULTS["mtbf"], 10)
    repair = b.slider("Repair time (min)", 0, 40, DEFAULTS["repair"])

    name = "Your bank"
    if all(c[2] is not None for c in counters):
        if all(c[2] < B.T_17 for c in counters):
            st.error("At least one counter must work until 17:00.")
            st.stop()
        counters.sort(key=lambda c: c[2])          # as in alternative IV: the last teller serves whoever is still inside
        name = "IV"                                # simulate() applies that rule to names starting with IV
    sc = dict(name=name, counters=counters, table=180.0 if ss.table else None)
    return sc, dict(arrival_scale=1 + scale / 100, mtbf=float(mtbf), repair=float(repair))


def same_bank(a, b):
    strip = lambda sc: ([c[1:] for c in sc["counters"]], sc["table"], sc["name"].startswith("IV"))
    return strip(a) == strip(b)


# ---- running the model -----------------------------------------------------------------------------------------------
@st.cache_data(show_spinner=False, max_entries=20_000)
def one_day(sc, seed, opts):
    d = B.simulate(sc, seed, **opts)
    keep = ("customers", "wait_Q2", "len_Q2", "over15", "max_wait", "end", "teller_min", "profile")
    return {k: v for k, v in d.items() if k in keep or k.startswith(("busy ", "shift "))}


@st.cache_data(show_spinner=False, max_entries=200)
def traced_day(sc, seed, opts):
    trace, log = [], []
    day = B.simulate(sc, seed, trace=trace, log=log, **opts)
    return {**day, "log": sorted(log, key=lambda p: (p[1] != 2, p[0]))}, trace        # prime customers stand first, as they are served


def t_tail(t, df):
    """P(|T| > t) for Student's t, by Simpson's rule on the angle form of its density. SciPy would double the web app's download."""
    a, n = math.atan(t / math.sqrt(df)), 400
    f = [math.cos(a * i / n) ** (df - 1) for i in range(n + 1)]
    area = a / n / 3 * (f[0] + f[-1] + 4 * sum(f[1:-1:2]) + 2 * sum(f[2:-1:2]))
    return max(0.0, 1 - 2 * area * math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(math.pi))


@functools.lru_cache(None)
def t_crit(df):
    """The two-sided 5% critical value, by bisection."""
    lo, hi = 1.9, 13.0
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if t_tail(mid, df) > 0.05 else (lo, mid)
    return lo


def ci(xs):
    """Mean and 95% half-width with Student's t."""
    n = len(xs)
    return statistics.fmean(xs), t_crit(n - 1) * statistics.stdev(xs) / math.sqrt(n)


def clock(t):
    m = int(t + 0.5) + 9 * 60 + 15
    return f"{m // 60 % 24:02d}:{m % 60:02d}" + (" next day" if m >= 24 * 60 else "")


# ---- view 1: watch one day --------------------------------------------------------------------------------------------
BOX = {"busy": (INK, "#fff", "serving"), "idle": ("#fff", INK, "free"), "down": (RED, "#fff", "broken"),
       "closed": ("#F0F1F2", "#6B6B6B", "closed")}


def warm(wait):
    """The colour of a waiting customer: grey on arrival, red after an hour."""
    u = min(1, wait / 60)
    return "rgb({},{},{})".format(*(round(a + (b - a) * u) for a, b in ((140, 201), (140, 32), (140, 37))))


def bank_html(title, sc, day, trace, times, t):
    i = bisect.bisect_right(times, t) - 1
    tellers = [c[0] for c in sc["counters"]]
    if i >= 0:
        _, line, at_table, states, tstate, served, mean = trace[i]
    else:
        line, at_table, states, tstate, served, mean = 0, 0, ["idle"] * len(tellers), "idle", 0, 0.0
    if sc["table"] is None:
        tstate = None
    elif tstate == "idle" and t >= sc["table"]:
        tstate = "closed"
    if t >= day["end"]:
        states, tstate = ["closed"] * len(states), tstate and "closed"
    boxes = ""
    for name, s in zip(tellers + ["Table"], list(states) + ([tstate] if tstate else [])):
        bg, fg, word = BOX[s]
        boxes += (f"<div style='flex:1;max-width:150px;text-align:center'><div style='color:{NOTE};font-size:15px'>{name}"
                  f"</div><div style='border:1.5px solid {INK};border-radius:3px;padding:9px 0;background:{bg};color:{fg};"
                  f"font-weight:700;font-size:17px'>{word}</div></div>")
    at_t = [t - p[0] for p in day["log"] if p[0] <= t < p[2] and not (sc["table"] and p[1] == 3 and p[0] < sc["table"] and t < sc["table"])]
    dots = "".join(f"<span style='width:15px;height:15px;border-radius:50%;background:{warm(w)}'></span>" for w in at_t[:min(line, 120)])
    more = f"<b>+{line - 120}</b>" if line > 120 else ""
    note = f", {at_table} at the table" if at_table else ""
    num = lambda v, w: (f"<div><div style='font-size:28px;font-weight:600;font-variant-numeric:tabular-nums'>{v}</div>"
                        f"<div style='color:{NOTE};font-size:15px'>{w}</div></div>")
    return (f"<div style='flex:1;min-width:330px'><div style='font-size:20px;font-weight:600;margin-bottom:4px'>{title}</div>"
            f"<div style='display:flex;gap:10px'>{boxes}</div>"
            f"<div style='color:{NOTE};font-size:15px;margin:10px 0 6px'>Waiting for a teller{note}</div>"
            f"<div style='display:flex;flex-wrap:wrap;gap:6px;min-height:42px;align-content:flex-start;overflow:hidden'>"
            f"{dots}{more}</div><div style='display:flex;gap:34px;margin-top:8px'>{num(line, 'waiting now')}"
            f"{num(served, 'served')}{num(f'{mean:.1f}', 'mean wait so far, min')}</div></div>")


def line_svg(runs, t, end):
    """Customers waiting against the time of day, drawn up to minute t."""
    W, H, L, BOT, TOP = 1000, 205, 62, 44, 8
    top = max(5, max(s[1] for *_, tr, _ in runs for s in tr))
    X, Y = (lambda m: L + (W - L - 10) * m / end), (lambda q: H - BOT - (H - BOT - TOP) * q / top)
    step = next(s for s in (2, 5, 10, 20, 50, 100, 200, 500, 1000) if top / s <= 4.5)
    g = "".join(f"<line x1='{L}' x2='{W - 10}' y1='{Y(q):.1f}' y2='{Y(q):.1f}' stroke='{GRID}'/><line x1='{L - 5}' x2='{L}' y1='{Y(q):.1f}' y2='{Y(q):.1f}' stroke='{INK}'/><text x='{L - 9}' "
                f"y='{Y(q) + 5:.1f}' text-anchor='end'>{q}</text>" for q in range(0, top + 1, step))
    hours = 1 if end < 720 else 3
    g += "".join(f"<line x1='{X(m):.1f}' x2='{X(m):.1f}' y1='{H - BOT}' y2='{H - BOT + 5}' stroke='{INK}'/>"
                 f"<text x='{X(m):.1f}' y='{H - 24}' text-anchor='middle'>{clock(m)[:5]}</text>"
                 for m in range(45, int(end) + 1, 60 * hours))
    g += (f"<path d='M{L} {TOP}V{H - BOT}H{W - 10}' fill='none' stroke='{INK}' stroke-width='1.4'/>"
          f"<text x='{(L + W) / 2}' y='{H - 5}' text-anchor='middle' font-size='15' fill='{INK}'>Time of day (h:min)</text>"
          f"<text transform='translate(15 {(TOP + H - BOT) / 2}) rotate(-90)' text-anchor='middle' font-size='15' fill='{INK}'>"
          "Customers waiting</text>")
    for color, _, _, _, tr, _ in runs:
        pts, q = [f"{X(0):.1f},{Y(0):.1f}"], 0
        for s in tr:
            if s[0] > t:
                break
            pts += [f"{X(s[0]):.1f},{Y(q):.1f}", f"{X(s[0]):.1f},{Y(s[1]):.1f}"]
            q = s[1]
        g += f"<polyline points='{' '.join(pts)} {X(t):.1f},{Y(q):.1f}' fill='none' stroke='{color}' stroke-width='2.2'/>"
    key = "".join(f"<span style='margin-right:22px'><i style='display:inline-block;width:22px;height:4px;background:{r[0]};"
                  f"vertical-align:middle;margin-right:7px'></i>{r[1]}</span>" for r in runs)
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {H}' font-family='Source Sans, Helvetica, Arial, sans-serif' font-size='14.5' "
           f"fill='{NOTE}'>{g}</svg>")                # as a picture: st.html drops inline svg
    return (f"<div style='margin-top:8px;font-size:15px'>{key}</div>"
            f"<img style='width:100%' src='data:image/svg+xml;base64,{base64.b64encode(svg.encode()).decode()}'>")


async def watch(sc, opts):
    today = B.SCENARIOS["Current"]
    a, b, c, d = st.columns([1, 1, 1, 3], vertical_alignment="bottom")
    seed = a.number_input("Day number", 1, 100_000, 59, help="Another number gives other customers, like another day.")
    speed = b.selectbox("Speed", ["Slow", "Normal", "Fast"], index=1)
    play = c.button("Play the day", type="primary", use_container_width=True)
    runs = []
    if not same_bank(sc, today):
        runs.append((GREY, "Today's bank", today))
    runs.append((BLUE, "Your bank", sc))
    runs = [(col, name, s, *traced_day(s, seed, opts)) for col, name, s in runs]
    runs = [(*r, [s[0] for s in r[4]]) for r in runs]
    end = math.ceil(max(r[3]["end"] for r in runs))
    if "at" in ss:                                 # where the last run was stopped
        ss.time = ss.pop("at")
    ss.time = min(ss.get("time", 0), end)
    start = d.select_slider("Clock", range(end + 1), key="time", format_func=clock)
    stage = st.empty()

    def draw(t):
        stage.html(f"<div style='color:{INK};font-family:Source Sans,Source Sans Pro,sans-serif'><div style='display:flex;justify-content:space-between;align-items:end;"
                   f"margin-bottom:8px'><div style='font:600 40px/1 Source Serif,Source Serif Pro,serif;font-variant-numeric:tabular-nums'>{clock(t)}</div>"
                   f"<div style='color:{NOTE};font-size:15px'>Each dot is a customer who has waited 0 <i style='display:inline-block;width:110px;height:9px;"
                   f"margin:0 4px;background:linear-gradient(90deg,{GREY},{RED})'></i> 60 min</div></div>"
                   "<div style='display:flex;gap:44px;flex-wrap:wrap'>"
                   + "".join(bank_html(n, s, day, tr, tm, t) for _, n, s, day, tr, tm in runs)
                   + f"</div>{line_svg(runs, t, end)}</div>")

    if play:
        for t in range(0 if start >= end else start, end + 1, 1 if speed == "Slow" else 2 if speed == "Normal" else 5):
            ss.at = t                              # any click stops the loop here and keeps the clock
            draw(t)
            await asyncio.sleep(0.07)
        ss.at = end
        st.rerun()
    draw(start)
    if start >= end:
        st.markdown("**Output of this day**")
        st.dataframe(pd.DataFrame({
            "": [r[1] for r in runs],
            "Customers": [r[3]["customers"] for r in runs],
            "Mean wait (min)": [f"{r[3]['wait_Q2']:.1f}" for r in runs],
            "Longest wait (min)": [f"{r[3]['max_wait']:.0f}" for r in runs],
            "Waited over 15 min": [f"{100 * r[3]['over15']:.0f}%" for r in runs],
            "Last customer leaves": [clock(r[3]["end"]) for r in runs]}), hide_index=True, use_container_width=True)


# ---- view 2: run many days --------------------------------------------------------------------------------------------
def axis(**kw):
    """Both axes drawn and named in dark ink, with ticks."""
    return alt.Axis(**{**dict(domain=True, ticks=True, domainColor=INK, tickColor=INK, labelColor=INK, titleColor=INK, titleFontSize=15,
                              labelFontSize=13, titlePadding=10), **kw})


def scale_of(names):
    return alt.Scale(domain=names, range=[GREY, BLUE][-len(names):])


def mean_chart(days, R):
    """The mean wait and its 95% interval as the days add up."""
    rows = []
    for name, ds in days.items():
        w = [d["wait_Q2"] for d in ds]
        for n in range(5, len(w) + 1):
            if n <= 30 or n % 5 == 0:
                m, h = ci(w[:n])
                rows.append(dict(Bank=name, Days=n, Mean=m, Low=max(0, m - h), High=m + h))
    base = alt.Chart(pd.DataFrame(rows)).encode(
        x=alt.X("Days:Q", scale=alt.Scale(domain=[5, max(R, 6)], nice=False), title="Number of simulated days",
                axis=axis(tickCount=8, grid=False)),
        color=alt.Color("Bank:N", scale=scale_of(list(days)), legend=alt.Legend(orient="top", title=None)))
    tip = ["Bank", "Days"] + [alt.Tooltip(k, format=".1f") for k in ("Mean", "Low", "High")]
    return (base.mark_area(opacity=0.16).encode(y=alt.Y("Low:Q", title="Mean wait (min)", axis=axis(tickCount=6)), y2="High:Q")
            + base.mark_line(strokeWidth=2.4).encode(y="Mean:Q")
            + base.mark_point(size=90, opacity=0).encode(y="Mean:Q", tooltip=tip)).properties(height=290)


def line_chart(days):
    rows = [dict(Bank=name, t=15 * j, Time=clock(15 * j), Waiting=statistics.fmean(d["profile"][j] for d in ds))
            for name, ds in days.items() for j in range(41)]
    base = alt.Chart(pd.DataFrame(rows)).encode(
        x=alt.X("t:Q", title="Time of day (h:min)", scale=alt.Scale(domain=[0, 600]),
                axis=axis(values=list(range(45, 601, 60)), grid=False,
                              labelExpr="floor((datum.value + 555) / 60) + ':00'")),
        y=alt.Y("Waiting:Q", title="Mean number waiting", axis=axis(tickCount=5)),
        color=alt.Color("Bank:N", scale=scale_of(list(days)), legend=alt.Legend(orient="top", title=None)))
    return (base.mark_line(strokeWidth=2.4) + base.mark_point(size=90, opacity=0).encode(
        tooltip=["Bank", "Time", alt.Tooltip("Waiting", format=".1f")])).properties(height=290)


METRIC = {name: (key, f) for key, name, f in B.METRICS}


def shown(name, v):
    """A value of this metric as text: the closing time is a time of day."""
    return clock(v) if METRIC[name][0] == "end" else f"{v:.1f}"


def interval(name, xs):
    m, h = ci(xs)
    return f"{shown(name, m)} ± {h:.0f} min" if METRIC[name][0] == "end" else f"{m:.1f} ± {h:.1f}"


def paired(xs, ys):
    """Paired t-test on x - y, the same day in two banks: mean difference, half-width, t, p. None if every day is identical."""
    diff = [x - y for x, y in zip(xs, ys)]
    if statistics.stdev(diff) < 1e-12:
        return None
    m, h = ci(diff)
    t = m / (statistics.stdev(diff) / math.sqrt(len(diff)))
    return m, h, t, t_tail(abs(t), len(diff) - 1)


def p_text(p):
    return "< 0.001" if p < 0.001 else f"{p:.3f}"


def test_cells(xs, ys):
    """The three cells of a table row: difference with interval, p, decision."""
    r = paired(xs, ys)
    return ("0", "", "Same every day") if r is None else (f"{r[0]:+.1f} ± {r[1]:.1f}".replace("-", "−"), p_text(r[3]), "Reject H₀" if r[3] < 0.05 else "Keep H₀")


def box_chart(days, name):
    """One box per bank: the middle half of the days, the median, and the lowest and highest day."""
    key, f = METRIC[name]
    df = pd.DataFrame([dict(Bank=b, v=f(d), Kind="Your bank" if b == "Your bank" else "Other") for b, ds in days.items() for d in ds])
    ax = axis(tickCount=8)
    if key == "end":
        lo, hi = df.v.min(), df.v.max()
        step = next(s for s in (30, 60, 120, 240, 480, 960) if (hi - lo) / s <= 9)
        ax = axis(values=[v for v in range(-15, int(hi) + step, step) if v > lo - step], labelExpr=                  # -15 is 9:00
                  "floor((datum.value + 555) / 60) % 24 + ':' + (((datum.value + 555) % 60) < 10 ? '0' : '') + ((datum.value + 555) % 60)")
    return alt.Chart(df).mark_boxplot(extent="min-max", size=26, median=dict(color=INK, thickness=3, opacity=1), rule=dict(color=INK), ticks=dict(color=INK, size=14),
                                      box=dict(stroke=INK, strokeWidth=1)).encode(
        x=alt.X("v:Q", title=name + (" (h:min)" if key == "end" else "") + ", one value per day", axis=ax, scale=alt.Scale(zero=key != "end")),
        y=alt.Y("Bank:N", sort=list(days), title="Bank setup", axis=axis(labelLimit=330, labelFontSize=14, grid=False)),
        color=alt.Color("Kind:N", scale=alt.Scale(domain=["Other", "Your bank"], range=["#C9CDD1", "#9DB0C6"]), legend=None)
    ).properties(height=48 * len(days) + 50)


def stats_table(days, name):
    """The numerical summary behind the box plot."""
    key, f = METRIC[name]
    rows = []
    for b, ds in days.items():
        xs = sorted(f(d) for d in ds)
        q1, med, q3 = statistics.quantiles(xs, n=4, method="inclusive")
        rows.append({"Bank": b, "Mean ± 95% interval": interval(name, xs), "Std deviation": f"{statistics.stdev(xs):.1f}" + (" min" if key == "end" else ""),
                     "Lowest": shown(name, xs[0]), "Q1": shown(name, q1), "Median": shown(name, med), "Q3": shown(name, q3), "Highest": shown(name, xs[-1])})
    st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)


def hist_chart(days):
    """How many days had which mean wait: one row per bank, the same bins."""
    top = max(d["wait_Q2"] for ds in days.values() for d in ds)
    step = next(s for s in (1, 2, 5, 10, 20, 50, 100, 200, 500) if top / s <= 16)
    rows = []
    for name, ds in days.items():
        for k in range(int(top // step) + 1):
            n = sum(k * step <= d["wait_Q2"] < (k + 1) * step for d in ds)
            rows.append(dict(Bank=name, lo=k * step, hi=(k + 1) * step, Days=n, Wait=f"{k * step} to {(k + 1) * step} min"))
    return alt.Chart(pd.DataFrame(rows)).mark_bar(stroke="white", strokeWidth=2).encode(
        x=alt.X("lo:Q", title="Mean wait of the day (min)", axis=axis(grid=False)), x2="hi:Q",
        y=alt.Y("Days:Q", title="Number of days", axis=axis(tickCount=4)), y2=alt.datum(0),
        color=alt.Color("Bank:N", scale=scale_of(list(days)), legend=None),
        row=alt.Row("Bank:N", sort=list(days), title=None, header=alt.Header(labelAnchor="start", labelFontSize=14, labelFontWeight="bold")),
        tooltip=["Bank", "Wait", "Days"]).properties(height=118, width=620)


async def many(sc, opts):
    a, b, _ = st.columns([1.6, 1, 2.4], vertical_alignment="bottom")
    R = a.select_slider("Days to simulate", [5, 10, 30, 100, 300], value=100)
    go = b.button(f"Run {R} days", type="primary", use_container_width=True)
    banks = {} if same_bank(sc, B.SCENARIOS["Current"]) else {"Today's bank": B.SCENARIOS["Current"]}
    banks["Your bank"] = sc
    sig = (sc, opts, R)
    if not go and ss.get("done") != sig:
        st.info(f"Set the inputs on the left, then press **Run {R} days**.")
        return
    top, bar, chart = st.container(), st.empty(), st.empty()
    days = {name: [] for name in banks}
    for seed in range(1, R + 1):
        for name, s in banks.items():
            days[name].append(one_day(s, seed, opts))
        if go and seed >= 5 and (seed % max(1, R // 25) == 0):
            bar.progress(seed / R, f"Day {seed} of {R}")
            chart.altair_chart(mean_chart(days, R), use_container_width=True)
            await asyncio.sleep(0.05)
    bar.empty()
    ss.done = sig

    yours = days["Your bank"]
    m, h = ci([d["wait_Q2"] for d in yours])
    with top:
        st.markdown(f"### Customers wait {m:.1f} ± {h:.1f} minutes on average")
        ds, two = days["Your bank"], len(days) == 2
        more = [("Customers per day", lambda d: d["customers"]), ("Staff hours paid per day", lambda d: d["teller_min"] / 60)]
        tab = []
        for name, f in [(n, f) for n, (_, f) in METRIC.items()] + more:
            show = (lambda xs, n=name: interval(n, xs)) if name in METRIC else (lambda xs: "{:.1f} ± {:.1f}".format(*ci(xs)))
            mine = [f(d) for d in ds]
            row = {"Mean ± 95% interval": name + (" (difference in min)" if name == "Last customer leaves" and two else "")}
            if two:
                old = [f(d) for d in days["Today's bank"]]
                row["Today's bank"] = show(old)
            row["Your bank"] = show(mine)
            if two:
                row["Today − yours"], row["p"], row["H₀: same mean"] = test_cells(old, mine)
            tab.append(row)
        st.dataframe(pd.DataFrame(tab), hide_index=True, use_container_width=True)
        if len(days) == 2:
            test_box([d["wait_Q2"] for d in days["Today's bank"]], [d["wait_Q2"] for d in yours])
    with chart.container():
        l, r = st.columns(2, gap="large")
        l.markdown("**The mean settles as days are added**")
        l.altair_chart(mean_chart(days, R), use_container_width=True)
        r.markdown("**The line through the day**")
        r.altair_chart(line_chart(days), use_container_width=True)
        st.markdown("**Good days and bad days**")
        name = st.selectbox("Box plot of", list(METRIC), key="metric")
        st.altair_chart(box_chart(days, name), use_container_width=True)
        stats_table(days, name)
        st.altair_chart(hist_chart(days))


def test_box(xs, ys):
    """Paired t-test on the daily mean waits: both banks get the same customers every day."""
    st.markdown("**Paired t-test**, H₀: both banks have the same mean wait")
    r = paired(xs, ys)
    if r is None:
        st.write("The two banks are identical every day, so there is nothing to test.")
        return
    m, h, t, p = r
    c = st.columns(4)
    c[0].metric("Minutes saved per customer", f"{m:.1f} ± {h:.1f}")
    c[1].metric("t", f"{t:.2f}")
    c[2].metric("p", p_text(p))
    c[3].metric("Decision at 5%", "Reject H₀" if p < 0.05 else "Keep H₀")
    st.caption("Your bank is " + ("faster" if m > 0 else "slower") + " than today's, and it is not luck." if p < 0.05 else
               "These days do not show a difference between the two banks.")


# ---- view 3: compare the setups ---------------------------------------------------------------------------------------
def compare(sc, opts):
    a, b, _ = st.columns([1.6, 1, 2.4], vertical_alignment="bottom")
    R = a.select_slider("Days to simulate", [5, 10, 30, 100, 300], value=100, key="Rc")
    go = b.button("Run every setup", type="primary", use_container_width=True)
    banks = {LABEL[k]: (k, s) for k, s in B.SCENARIOS.items()}
    if not any(same_bank(sc, s) for _, s in banks.values()):
        banks["Your bank"] = (None, sc)
    sig = (sc, opts, R)
    if not go and ss.get("done_c") != sig:
        st.info("Runs today's bank, the paper's alternatives and your own bank on the same customers.")
        return
    bar, rows, days = st.empty(), [], {}
    as_paper = opts == dict(arrival_scale=1.0, mtbf=180.0, repair=12.0)
    for i, (name, (k, s)) in enumerate(banks.items()):
        if go:
            bar.progress(i / len(banks), f"Running {name}")
        ds = days[name] = [one_day(s, seed, opts) for seed in range(1, R + 1)]
        m, h = ci([d["wait_Q2"] for d in ds])
        rows.append(dict(Setup=name, Mean=m, Low=max(0, m - h), High=m + h, h=h, Paper=PAPER[k]["wait"] if k and as_paper else None,
                         over=100 * statistics.fmean(d["over15"] for d in ds), end=clock(statistics.fmean(d["end"] for d in ds)),
                         staff=statistics.fmean(d["teller_min"] for d in ds) / 60, Kind="Your bank" if k is None else "Setup"))
    bar.empty()
    ss.done_c = sig
    df = pd.DataFrame(rows)
    best = df.loc[df.Mean.idxmin()]
    st.markdown(f"### Shortest wait: {best.Setup}, {best.Mean:.1f} ± {best.h:.1f} minutes")
    y = alt.Y("Setup:N", sort=list(df.Setup), title="Bank setup", axis=axis(labelLimit=330, labelFontSize=14))
    base = alt.Chart(df).encode(y=y)
    tip = ["Setup"] + [alt.Tooltip(k, format=".1f") for k in ("Mean", "Low", "High")]
    layers = (base.mark_bar(size=22, cornerRadiusEnd=4).encode(
                  x=alt.X("Mean:Q", axis=axis(tickCount=8), title="Mean wait in Q2 (min), with its 95% interval" + ("; diamond = the paper" if as_paper else "")),
                  color=alt.Color("Kind:N", scale=alt.Scale(domain=["Setup", "Your bank"], range=["#B4B8BC", BLUE]), legend=None), tooltip=tip)
              + base.mark_rule(strokeWidth=2, color=INK).encode(x="Low:Q", x2="High:Q"))
    if as_paper:
        layers += alt.Chart(df.dropna(subset=["Paper"])).mark_point(shape="diamond", size=130, filled=True, color="white", stroke=INK,
                                                                   strokeWidth=2, opacity=1).encode(
            y=y, x="Paper:Q", tooltip=["Setup", alt.Tooltip("Paper", title="Paper, min", format=".2f")])
    st.altair_chart(layers.properties(height=46 * len(df) + 40), use_container_width=True)
    out = pd.DataFrame({"Setup": df.Setup, "Mean wait (min)": [f"{r.Mean:.1f} ± {r.h:.1f}" for r in df.itertuples()],
                        "Waited over 15 min": [f"{v:.0f}%" for v in df.over], "Last customer leaves": df.end,
                        "Staff hours per day": [f"{v:.1f}" for v in df.staff]})
    if as_paper:
        out.insert(2, "Paper (min)", ["" if pd.isna(v) else f"{v:.1f}" for v in df.Paper])
    st.dataframe(out, hide_index=True, use_container_width=True)
    st.markdown("**Box plots and tests**")
    name = st.selectbox("Performance metric", list(METRIC), key="metric_c")
    st.altair_chart(box_chart(days, name), use_container_width=True)
    stats_table(days, name)
    f = METRIC[name][1]
    first, *rest = days
    base_xs = [f(d) for d in days[first]]
    cells = {b: test_cells(base_xs, [f(d) for d in days[b]]) for b in rest}
    st.markdown("**Paired t-tests against today's bank**, H₀: the same mean" + (", difference in minutes" if name == "Last customer leaves" else ""))
    st.dataframe(pd.DataFrame({"Setup": rest, "Today − setup, ± 95% interval": [cells[b][0] for b in rest], "p": [cells[b][1] for b in rest],
                               "Decision at 5%": [cells[b][2] for b in rest]}), hide_index=True, use_container_width=True)


# ---- the page ---------------------------------------------------------------------------------------------------------
st.title("Bank Queue Simulator")
st.markdown("Change the bank on the left, then run it on the right. The model follows Madadi et al. (2013).")
left, right = st.columns([1, 2.2], gap="large")
with left:
    scenario, options = inputs()
with right:
    st.header("Output")
    view = st.segmented_control("View", VIEWS, key="view", label_visibility="collapsed") or VIEWS[0]
    if view == VIEWS[2]:
        compare(scenario, options)
    else:
        await {VIEWS[0]: watch, VIEWS[1]: many}[view](scenario, options)
