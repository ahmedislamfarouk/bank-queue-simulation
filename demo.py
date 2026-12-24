"""Live demo: two banks run side by side on the same simulated customers.

    python3 demo.py                      # current bank vs alternative IV, a typical day (seed 59)
    python3 demo.py --b II --seed 6      # any two of Current, I, II, IIIa, IIIb, IV
    python3 demo.py --save demo.mp4      # record a video instead of opening a window (backup for the talk)
    python3 demo.py --deck --step 2 --hold 3.5 --bg presentation/figs/marble.png --save presentation/figs/demo_deck.mp4   # the clip inside the slides

Each frame is one simulated minute. Boxes are tellers (blue = serving, grey = broken down), dots are people waiting.
The numbers come from bank_sim.simulate, the same engine as the report; the last frame adds the 100-day results.
"""
import argparse
import bisect
import json
import os

import matplotlib
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.patches import Rectangle

import bank_sim as B

INK, LINE, NOTE = "#222222", "#555555", "#5E5E5E"
PANEL, SOFT, MID, DARK = "#F7F7F7", "#EDEDED", "#D6D6D6", "#8C8C8C"
ACC, ACC_FILL = "#4A6380", "#DCE4EE"
STYLE = {"busy": (ACC, "white", "-", "serving"), "idle": (PANEL, INK, "-", "free"),
         "down": (DARK, "white", "-", "broken"), "closed": ("white", "#9A9A9A", "--", "closed")}
MARK, MARK_FILL = ACC, ACC_FILL       # the explanations: frames, circles and callouts
FS = 1.0                              # font scale
TITLE_Y, STATS_Y, NOTE_Y = 9.75, 0.9, 2.9   # heights inside a panel: bank name, running numbers, explanations
MAX_DOTS, PER_ROW = 84, 14
HERE = os.path.dirname(os.path.abspath(__file__))


def deck_style():
    """The look of the slides: wide, larger Calibri-like text, ink for our bank, red only for what is pointed at."""
    global ACC, MARK, MARK_FILL, FS, TITLE_Y, STATS_Y, NOTE_Y
    ACC, MARK, MARK_FILL, FS = "#2B2B2B", "#C92025", "#F4F4F4", 1.2
    TITLE_Y, STATS_Y, NOTE_Y = 10.5, 0.2, 2.9
    STYLE["busy"] = (ACC, "white", "-", "serving")
    STYLE["idle"] = ("none", INK, "-", "free")
    STYLE["closed"] = ("none", "#767676", "--", "closed")
    STYLE["down"] = (MARK, "white", "-", "broken")
    plt.rcParams["font.family"] = "Carlito"


def clock(t):
    m = int(round(t)) + 9 * 60 + 15
    return f"{m // 60:02d}:{m % 60:02d}"


class Bank:
    """One panel: tellers on top, the waiting line as dots, running numbers underneath."""

    def __init__(self, ax, key, seed):
        self.ax, self.key = ax, key
        sc = B.SCENARIOS[key]
        self.trace = []
        self.day = B.simulate(sc, seed, trace=self.trace)
        self.times = [s[0] for s in self.trace]
        names = [c[0] for c in sc["counters"]] + (["Table"] if sc["table"] else [])
        ax.set_xlim(0, 10.6)
        ax.set_ylim(0, 10)
        ax.axis("off")
        ax.text(0.2, TITLE_Y, sc["name"] if key != "Current" else "Current bank", fontsize=FS * 20, weight="bold",
                color=INK, va="top")
        self.boxes, self.labels = [], []
        w = 2.3
        for i, n in enumerate(names):
            x = 0.2 + i * (w + 0.25)
            r = Rectangle((x, 6.5), w, 1.5, lw=1.4, ec=LINE, fc=PANEL)
            ax.add_patch(r)
            ax.text(x + w / 2, 8.25, n, ha="center", fontsize=FS * 14, color=NOTE)
            self.boxes.append(r)
            self.labels.append(ax.text(x + w / 2, 7.25, "", ha="center", va="center", fontsize=FS * 15, weight="bold"))
        ax.text(0.2, 5.8, "Waiting for a teller", fontsize=FS * 13, color=NOTE)
        self.dots = ax.scatter([], [], s=150, c=LINE, edgecolors="white", linewidths=0.8)
        self.more = ax.text(10.4, 1.9, "", ha="right", fontsize=FS * 14, color=INK, weight="bold")
        self.table_q = ax.text(10.4, 5.8, "", ha="right", fontsize=FS * 13, color=NOTE)
        self.stats = ax.text(0.2, STATS_Y, "", fontsize=FS * 16, color=INK)

    def state(self, t):
        i = bisect.bisect_right(self.times, t) - 1
        if i >= 0:
            return self.trace[i]
        has_table = B.SCENARIOS[self.key]["table"] is not None
        return (0.0, 0, 0, ["idle"] * (len(self.boxes) - has_table), "idle" if has_table else None, 0, 0.0)

    def draw(self, t):
        _, q2, q3, states, tstate, served, mean_w = self.state(t)
        tc = B.SCENARIOS[self.key]["table"]
        if tstate == "idle" and tc is not None and t >= tc:
            tstate = "closed"
        if t > self.day["end"]:
            states = ["closed"] * len(states)
            tstate = "closed" if tstate else None
        for r, lab, s in zip(self.boxes, self.labels, states + ([tstate] if tstate else [])):
            fc, tc, ls, word = STYLE[s]
            r.set_facecolor(fc)
            r.set_linestyle(ls)
            lab.set_text(word)
            lab.set_color(tc)
        shown = min(q2, MAX_DOTS)
        self.dots.set_offsets([(0.55 + (k % PER_ROW) * 0.7, 5.05 - (k // PER_ROW) * 0.62) for k in range(shown)]
                              or [(-9, -9)])
        self.more.set_text(f"+{q2 - shown} more" if q2 > shown else "")
        self.table_q.set_text(f"{q3} waiting at the table" if tstate in ("idle", "busy") else "")
        self.stats.set_text(f"In line {q2}    Served {served}    Mean wait at counters so far {mean_w:.1f} min")
        return q2


def find_beats(banks, chart):
    """The moments worth stopping at, found from the two traces (so they follow --seed, --a and --b)."""
    A, Bb = banks
    pa, pb = A.ax, Bb.ax
    a_names = [c[0] for c in B.SCENARIOS[A.key]["counters"]]
    beats = [dict(t=0.0, text="One simulated day starts at 09:15\nthe same customers walk into both banks",
                  targets=[("clock",)], text_at=(pa.figure, (0.385 if FS > 1 else 0.47, 0.945)), arrow_to=(pa.figure, (0.2, 0.955)))]
    for s in A.trace:                              # the first breakdown that happens while people are waiting
        if "down" in s[3] and s[1] >= 3:
            i = s[3].index("down")
            beats.append(dict(t=s[0], text=f"{a_names[i]} breaks down\nrepair takes 12 min, the line builds up",
                              targets=[("box", 0, i)], text_at=(pa, (5.3, NOTE_Y)), arrow_to=(pa, box_bottom(A, i))))
            break
    tc = B.SCENARIOS[A.key]["table"]
    if tc:
        i = len(a_names)
        beats.append(dict(t=tc, text="12:15 the information table closes\nits customers now queue at the counters",
                          targets=[("box", 0, i)], text_at=(pa, (5.3, NOTE_Y)), arrow_to=(pa, box_bottom(A, i))))
    pk = max((s for s in A.trace if s[0] < B.T_STOP), key=lambda s: s[1])
    nb = Bb.state(pk[0])[1]
    nt = len(B.SCENARIOS[A.key]["counters"])
    beats.append(dict(t=pk[0], text=f"Peak {pk[1]} people waiting\n{nt} tellers busy almost all day",
                      targets=[("dots", 0), ("chart", 0)], text_at=(chart, (pk[0] - 200, pk[1] * 0.85)),
                      arrow_to=(chart, (pk[0], pk[1]))))
    beats.append(dict(t=pk[0], text=f"Same moment here {nb} waiting\n"
                                    f"{len(B.SCENARIOS[Bb.key]['counters'])} tellers absorb the rush",
                      targets=[("dots", 1), ("box", 1, 0)], text_at=(pb, (5.3, NOTE_Y)),
                      arrow_to=(pb, box_bottom(Bb, 0))))
    qa = A.state(B.T_STOP)[1]
    beats.append(dict(t=B.T_STOP, text="16:30 the ticket machine stops\nno new customers, the lines drain",
                      targets=[("chart", 0)], text_at=(chart, (B.T_STOP - 165, pk[1] * 0.86)),
                      arrow_to=(chart, (B.T_STOP, qa))))
    for k, (bank, ax_, side) in enumerate(((Bb, pb, 1), (A, pa, 0))):
        e = bank.day["end"]
        late = "" if e <= B.T_17 else f", {round(e) - round(B.T_17)} min after 17:00"
        beats.append(dict(t=e, text=f"Last customer leaves at {clock(e)}{late}\n"
                                    f"mean wait {bank.day['wait_Q2']:.1f} min",
                          targets=[("stats", side)], text_at=(ax_, (5.3, NOTE_Y)), arrow_to=(ax_, (5.3, STATS_Y + 0.35))))
    return sorted(beats, key=lambda b: b["t"])


def box_bottom(bank, i):
    r = bank.boxes[i]
    return (r.get_x() + r.get_width() / 2, r.get_y())


def highlight(fig, banks, chart, tg, t):
    """A frame or circle around what the current explanation talks about."""
    kw = dict(fill=False, ec=MARK, lw=3.2, zorder=15, clip_on=False)
    if tg[0] == "clock":
        return fig.add_artist(Rectangle((0.04, 0.925), 0.17, 0.06, transform=fig.transFigure, **kw))
    if tg[0] == "box":
        r0 = banks[tg[1]].boxes[tg[2]]
        return banks[tg[1]].ax.add_patch(Rectangle((r0.get_x() - 0.12, r0.get_y() - 0.12), r0.get_width() + 0.24,
                                                   r0.get_height() + 0.24, **kw))
    if tg[0] == "dots":
        q = min(banks[tg[1]].state(t)[1], MAX_DOTS)
        rows = max(1, -(-q // PER_ROW))
        y0 = 5.05 - (rows - 1) * 0.62 - 0.4
        return banks[tg[1]].ax.add_patch(Rectangle((0.15, y0), 10.0, 5.45 - y0, **kw))
    if tg[0] == "stats":
        return banks[tg[1]].ax.add_patch(Rectangle((0.05, STATS_Y - 0.4), 10.45, 1.3, **kw))
    q = banks[tg[1]].state(t)[1]                   # "chart": a circle on that bank's line
    return chart.scatter([t], [q], s=1100, facecolors="none", edgecolors=MARK, linewidths=3.2, zorder=15,
                         clip_on=False)


def build_frames(beats, t_end, step, hold, slow=0.2, before=6.0, after=3.0):
    """(time, beat) per frame: normal speed, slow motion around each beat, then a freeze while it is explained."""
    frames, t, k, last = [], 0.0, 0, -1e9
    while t <= t_end + 1e-9:
        frames.append((t, None))
        while k < len(beats) and beats[k]["t"] <= t + 1e-9:
            frames += [(t, k)] * hold
            last = t
            k += 1
        nb = beats[k]["t"] if k < len(beats) else float("inf")
        s = slow if (nb - t <= before or t - last < after) else step
        t = min(t + s, nb) if nb > t else t + s
    frames += [(frames[-1][0], None)] * (5 * 25)  # hold the last frame
    return frames


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--a", default="Current", choices=B.SCENARIOS)
    p.add_argument("--b", default="IV", choices=B.SCENARIOS)
    p.add_argument("--seed", type=int, default=59, help="which simulated day (59 is a typical one)")
    p.add_argument("--step", type=float, default=1.0, help="simulated minutes per frame")
    p.add_argument("--fps", type=int, default=25)
    p.add_argument("--save", help="write an .mp4 or .gif instead of opening a window")
    p.add_argument("--hold", type=float, default=6.0, help="seconds each explanation stays on screen")
    p.add_argument("--deck", action="store_true", help="wide and in the colours of the slides")
    p.add_argument("--bg", help="a picture behind everything, so the clip blends into the slide")
    p.add_argument("--plain", action="store_true", help="no slow motion and no explanations")
    args = p.parse_args()
    if args.save:
        matplotlib.use("Agg")

    plt.rcParams["font.family"] = "DejaVu Sans"
    if args.deck:
        deck_style()
    fig = plt.figure(figsize=(16, 6.4) if args.deck else (16, 9), facecolor="white")
    if args.bg:
        back = fig.add_axes([0, 0, 1, 1], zorder=-10)
        back.imshow(plt.imread(args.bg), aspect="auto")
        back.axis("off")
    gs = fig.add_gridspec(2, 2, height_ratios=[1.9 if args.deck else 1.25, 1], hspace=0.3 if args.deck else 0.18, wspace=0.06,
                          left=0.05, right=0.98, top=0.86 if args.deck else 0.9, bottom=0.2 if args.deck else 0.11)
    banks = [Bank(fig.add_subplot(gs[0, 0]), args.a, args.seed), Bank(fig.add_subplot(gs[0, 1]), args.b, args.seed)]
    ttl = fig.text(0.05, 0.955, "", fontsize=FS * 26, weight="bold", color=INK, va="center")
    fig.text(0.98, 0.955, f"same {banks[0].day['customers']} customers in both banks", fontsize=FS * 15, color=NOTE,
             ha="right", va="center")

    ax = fig.add_subplot(gs[1, :])
    t_end = max(b.day["end"] for b in banks) + 5
    ax.set_xlim(0, t_end)
    ymax = max(max(s[1] for s in b.trace) for b in banks)
    ax.set_ylim(0, ymax * 1.15 + 1)
    ticks = list(range(0, int(t_end) + 1, 60))
    ax.set_xticks(ticks, [clock(t) for t in ticks], fontsize=FS * 12)
    ax.tick_params(axis="y", labelsize=12)
    ax.set_ylabel("Customers waiting", fontsize=FS * 14, color=INK)
    ax.set_xlabel("Time of day (h:min)", fontsize=FS * 14, color=INK, labelpad=2)
    ax.set_facecolor("none")
    ax.grid(color=SOFT, lw=0.8)
    for side, s in ax.spines.items():
        s.set_color(INK)
        s.set_visible(side in ("left", "bottom"))
    ax.axvline(B.T_STOP, color=DARK, lw=1, ls=":")
    ax.text(B.T_STOP + 3, ymax * 1.08, "no new tickets after 16:30", va="center" if args.deck else "baseline", fontsize=FS * 12, color=NOTE)
    lines = [ax.plot([], [], color=c, lw=2.6, label=lab)[0]
             for c, lab in ((DARK, banks[0].ax.texts[0].get_text()), (ACC, banks[1].ax.texts[0].get_text()))]
    ax.legend(loc="lower left" if args.deck else "upper left", bbox_to_anchor=(0, 0.97) if args.deck else None,
              fontsize=FS * 13, frameon=False, ncol=2)
    hist = ([], [], [])
    final = fig.text(0.5, 0.015, "", ha="center", fontsize=FS * 15, color=INK, weight="bold")

    res = json.load(open(os.path.join(HERE, "results.json")))["scenarios"]
    beats = [] if args.plain else find_beats(banks, ax)
    frames = build_frames(beats, t_end, args.step, int(args.hold * args.fps))
    shown = {"beat": None, "artists": []}

    def show(k):
        """Draw beat k: a callout box with an arrow, plus frames or circles around what it talks about."""
        if shown["beat"] == k:
            return
        for a in shown["artists"]:
            a.remove()
        shown["artists"], shown["beat"] = [], k
        if k is None:
            return
        b = beats[k]
        for tg in b["targets"]:
            shown["artists"].append(highlight(fig, banks, ax, tg, b["t"]))
        tx_ax, tx_xy = b["text_at"]
        xy_ax, xy = b["arrow_to"]
        host = tx_ax if tx_ax is not fig else banks[0].ax
        shown["artists"].append(host.annotate(
            b["text"], xy=xy, xycoords=xy_ax.transData if xy_ax is not fig else fig.transFigure,
            xytext=tx_xy, textcoords=tx_ax.transData if tx_ax is not fig else fig.transFigure,
            ha="center", va="center", fontsize=FS * 16, color=INK, zorder=20, annotation_clip=False,
            bbox=dict(boxstyle="round,pad=0.6", fc=MARK_FILL, ec=MARK, lw=2),
            arrowprops=dict(arrowstyle="-|>", color=MARK, lw=2.2, mutation_scale=22, shrinkA=2, shrinkB=12)))

    def update(frame):
        t, k = frame
        ttl.set_text(f"Clock {clock(t)}")
        qs = [b.draw(t) for b in banks]
        if not hist[0] or t != hist[0][-1]:
            hist[0].append(t)
            hist[1].append(qs[0])
            hist[2].append(qs[1])
            for ln, y in zip(lines, hist[1:]):
                ln.set_data(hist[0], y)
        show(k)
        if frame is frames[-1] or (t == frames[-1][0] and k is None):
            (ma, ha), (mb, hb) = res[args.a]["wait_Q2"], res[args.b]["wait_Q2"]
            final.set_text(f"This day {banks[0].day['wait_Q2']:.1f} vs {banks[1].day['wait_Q2']:.1f} min mean wait"
                           f"      Over 100 days {ma:.1f} ± {ha:.1f} vs {mb:.1f} ± {hb:.1f} min")
        return []

    def init():
        for h in hist:
            h.clear()
        final.set_text("")
        show(None)
        return []

    anim = FuncAnimation(fig, update, frames=frames, init_func=init, interval=1000 / args.fps, repeat=False,
                         cache_frame_data=False)
    paused = [False]

    def key(e):                                    # space pauses and resumes, so the presenter can talk
        if e.key == " ":
            (anim.resume if paused[0] else anim.pause)()
            paused[0] = not paused[0]
    fig.canvas.mpl_connect("key_press_event", key)
    if args.save:
        anim.save(args.save, fps=args.fps, dpi=120 if args.deck else 100)
        print("saved", args.save)
    else:
        plt.show()


if __name__ == "__main__":
    main()
