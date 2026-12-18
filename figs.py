"""Figures for the report and the notebook, from results.json (matplotlib, grey + one steel-blue accent).

    python3 figs.py        -> figures/*.pdf and figures/*.png
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
R = json.loads((HERE / "results.json").read_text())
OUT = HERE / "figures"
OUT.mkdir(exist_ok=True)

INK, LINE, NOTE = "#222222", "#555555", "#5E5E5E"
GREY, DARK, SOFT = "#BDBDBD", "#8C8C8C", "#EDEDED"
ACC, ACC_T = "#4A6380", "#DCE4EE"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": LINE, "axes.labelcolor": INK,
                     "xtick.color": INK, "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#E6E6E6", "grid.linewidth": 0.8, "axes.axisbelow": True,
                     "legend.frameon": False, "savefig.bbox": "tight", "savefig.dpi": 200})
SC = R["scenarios"]
ORDER = ["Current", "I", "II", "IIIa", "IIIb", "IV"]
LABEL = {"Current": "Current", "I": "I", "II": "II", "IIIa": "III.a", "IIIb": "III.b", "IV": "IV"}


def save(fig, name):
    for ext in ("pdf", "png"):
        fig.savefig(OUT / f"{name}.{ext}")
    plt.close(fig)


def clock(m):
    h, mm = divmod(int(round(9 * 60 + 15 + m)), 60)
    return f"{h}:{mm:02d}"


def waits():
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    x = range(len(ORDER))
    paper = [R["paper"][k]["wait"] for k in ORDER]
    ours = [SC[k]["wait_Q2"][0] for k in ORDER]
    err = [SC[k]["wait_Q2"][1] for k in ORDER]
    ax.bar([i - 0.2 for i in x], paper, 0.4, color=GREY, edgecolor=LINE, lw=0.6, label="paper (5 days)")
    ax.bar([i + 0.2 for i in x], ours, 0.4, color=ACC, edgecolor=LINE, lw=0.6, yerr=err, capsize=3,
           error_kw=dict(ecolor=INK, lw=0.9), label=f"our simulation ({R['R']} days, 95% CI)")
    for i, (p, o) in enumerate(zip(paper, ours)):
        ax.text(i - 0.2, p + 0.8, f"{p:.1f}", ha="center", va="bottom", fontsize=8, color=NOTE)
        ax.text(i + 0.2, o + err[i] + 0.8, f"{o:.1f}", ha="center", va="bottom", fontsize=8, color=ACC, weight="bold")
    ax.set_xticks(list(x), [LABEL[k] for k in ORDER])
    ax.set_ylabel("mean wait in Q2 (min)")
    ax.set_ylim(0, 52)
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper right", ncol=1)
    save(fig, "waits")


def profile():
    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    n = len(SC["Current"]["profile"])
    t = [15 * j for j in range(n)]
    styles = {"Current": (DARK, "-", 2.0), "I": (GREY, "--", 1.6), "IIIb": (GREY, ":", 1.8), "IV": (ACC, "-", 2.4)}
    for k, (c, ls, lw) in styles.items():
        ax.plot(t, SC[k]["profile"], color=c, ls=ls, lw=lw, label=f"{LABEL[k]}  (mean wait {SC[k]['wait_Q2'][0]:.1f} min)")
    top = ax.get_ylim()[1]
    for m, lab, yy, ha in ((435, "16:30 tickets stop ", 0.32, "right"), (465, " 17:00 counter 2 closes", 0.80, "left")):
        ax.axvline(m, color=NOTE, lw=0.8, ls="--")
        ax.text(m, top * yy, lab, fontsize=8, color=NOTE, va="top", ha=ha)
    ax.set_xticks(range(0, 601, 60), [clock(m) for m in range(0, 601, 60)])
    ax.set_xlabel("time of day")
    ax.set_ylabel("customers waiting in Q2")
    ax.legend(loc="upper left")
    save(fig, "profile")


def reps():
    fig, ax = plt.subplots(figsize=(5.2, 3.0))
    rr = R["reps"]
    ax.errorbar([r["R"] for r in rr], [r["mean"] for r in rr], yerr=[r["hw"] for r in rr], fmt="o", color=ACC, ecolor=ACC,
                capsize=4, lw=1.4)
    ax.axhline(R["paper"]["Current"]["wait"], color=NOTE, ls="--", lw=1)
    ax.text(100, R["paper"]["Current"]["wait"] + 1.2, "paper 39.47", ha="right", fontsize=8, color=NOTE)
    for r in rr:
        ax.text(r["R"], r["mean"] - r["hw"] - 1.5, f"±{r['hw']:.1f}", ha="center", va="top", fontsize=8, color=INK)
    ax.set_xscale("log")
    ax.set_xticks([r["R"] for r in rr], [str(r["R"]) for r in rr])
    ax.minorticks_off()
    ax.set_xlabel("simulated days R")
    ax.set_ylabel("mean wait, current bank (min)")
    ax.set_ylim(0, 60)
    save(fig, "reps")


def chi2():
    fig, ax = plt.subplots(figsize=(5.6, 3.0))
    rows = R["chi2"]["rows"]
    x = range(len(rows))
    ax.bar([i - 0.2 for i in x], [r["observed"] for r in rows], 0.4, color=GREY, edgecolor=LINE, lw=0.6, label="observed")
    ax.bar([i + 0.2 for i in x], [r["expected"] for r in rows], 0.4, color=ACC, edgecolor=LINE, lw=0.6,
           label="expected, exponential mean 3.89")
    ax.set_xticks(list(x), [r["cls"] for r in rows])
    ax.set_xlabel("inter-arrival time of type 1 customers (min)")
    ax.set_ylabel("customers")
    ax.grid(axis="x", visible=False)
    ax.legend()
    ax.set_title(f"χ² = {R['chi2']['total']:.3f}  <  {R['chi2']['critical']}  (6 d.f., 5%)", fontsize=10, color=INK)
    save(fig, "chi2")


def verification():
    fig, ax = plt.subplots(figsize=(4.2, 3.6))
    v = R["verification"]
    th = [p["theory"] for p in v]
    ax.plot([0, 40], [0, 40], color=NOTE, ls="--", lw=1)
    ax.errorbar(th, [p["sim"][0] for p in v], yerr=[p["sim"][1] for p in v], fmt="o", color=ACC, capsize=3)
    for p in v:
        dy = -2.2 if p["m"] == 3 and p["rho"] > 0.8 else 0.6
        ax.text(p["theory"] + 1.0, p["sim"][0] + dy, f"M/M/{p['m']}, ρ = {p['rho']:.2f}", fontsize=8, color=INK)
    ax.set_xlim(0, 40)
    ax.set_ylim(0, 40)
    ax.set_xlabel("Erlang-C formula: mean wait (min)")
    ax.set_ylabel("our event loop (30 runs)")
    save(fig, "verification")


def cost():
    fig, ax = plt.subplots(figsize=(5.4, 3.4))
    for k in ORDER:
        c = R["cost"][k]
        col = ACC if k == "IV" else DARK
        ax.scatter(c["teller_h"], c["wait_h"], s=60, color=col, edgecolor=LINE, zorder=3)
        dx, ha = (0.25, "left") if k not in ("IIIa",) else (-0.25, "right")
        ax.text(c["teller_h"] + dx, c["wait_h"] + (2.5 if k != "IV" else -5), LABEL[k], fontsize=9, ha=ha,
                color=col, weight="bold" if k == "IV" else "normal")
    ax.set_xlabel("staff hours paid per day")
    ax.set_ylabel("customer hours spent waiting per day")
    ax.set_ylim(0, 100)
    save(fig, "cost")


def growth():
    fig, ax = plt.subplots(figsize=(5.4, 3.2))
    gs = ["1.0", "1.1", "1.2"]
    st = {"Current": (DARK, "o"), "I": (GREY, "s"), "IIIb": (GREY, "^"), "II": (NOTE, "D"), "IV": (ACC, "o")}
    for k, (c, mk) in st.items():
        ys = [R["growth"][k][g][0] for g in gs]
        es = [R["growth"][k][g][1] for g in gs]
        ax.errorbar([0, 10, 20], ys, yerr=es, color=c, marker=mk, capsize=3, lw=2 if k == "IV" else 1.4)
        ax.text(20.8, ys[-1] + {"IV": 2.5, "II": -2.5}.get(k, 0), LABEL[k], va="center", fontsize=9, color=c, weight="bold" if k == "IV" else "normal")
    ax.set_xticks([0, 10, 20], ["today", "+10%", "+20%"])
    ax.set_xlim(-1.5, 24)
    ax.set_xlabel("more customers")
    ax.set_ylabel("mean wait in Q2 (min)")
    save(fig, "growth")


def tail():
    fig, ax = plt.subplots(figsize=(6.0, 3.0))
    x = range(len(ORDER))
    for off, key, col, lab in ((-0.2, "over15", GREY, "waits > 15 min"), (0.2, "over30", ACC, "waits > 30 min")):
        ys = [100 * SC[k][key][0] for k in ORDER]
        ax.bar([i + off for i in x], ys, 0.4, color=col, edgecolor=LINE, lw=0.6, label=lab)
        for i, y in enumerate(ys):
            ax.text(i + off, y + 1, f"{y:.0f}%", ha="center", fontsize=8, color=INK)
    ax.set_xticks(list(x), [LABEL[k] for k in ORDER])
    ax.set_ylabel("share of customers")
    ax.set_ylim(0, 75)
    ax.grid(axis="x", visible=False)
    ax.legend()
    save(fig, "tail")


def crosscheck():
    """Our simulator against the independent SimPy model (crosscheck.json, from crosscheck.py)."""
    X = json.loads((HERE / "crosscheck.json").read_text())["scenarios"]
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    x = range(len(ORDER))
    for dx, key, c, lab in ((-0.2, "ours", ACC, "our simulator"), (0.2, "simpy", GREY, "SimPy model")):
        m = [X[k][key][0] for k in ORDER]
        e = [X[k][key][1] for k in ORDER]
        ax.bar([i + dx for i in x], m, 0.4, color=c, edgecolor=LINE, lw=0.6, yerr=e, capsize=3,
               error_kw=dict(ecolor=INK, lw=0.9), label=f"{lab} (100 days, 95% CI)")
        for i in x:
            ax.text(i + dx, m[i] + e[i] + 0.8, f"{m[i]:.1f}", ha="center", va="bottom", fontsize=8,
                    color=ACC if key == "ours" else NOTE, weight="bold" if key == "ours" else "normal")
    ax.set_xticks(list(x), [LABEL[k] for k in ORDER])
    ax.set_ylabel("mean wait in Q2 (min)")
    ax.set_ylim(0, 52)
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper right", ncol=1)
    save(fig, "crosscheck")


if __name__ == "__main__":
    for f in (waits, profile, reps, chi2, verification, cost, growth, tail, crosscheck):
        f()
    print("figures in", OUT)
