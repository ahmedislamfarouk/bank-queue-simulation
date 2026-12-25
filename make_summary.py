"""Findings_Summary.pdf: the results on two pages. Every number comes from results.json and stats.json.

    python3 make_summary.py
"""
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = json.loads((HERE / "results.json").read_text())
ST = json.loads((HERE / "stats.json").read_text())
SC, PAPER, COST, VP = R["scenarios"], R["paper"], R["cost"], ST["vs_paper"]
PAIR = {(p["a"], p["b"]): p for p in ST["paired"]}
NAME = {"Current": "Today's bank", "I": "I: training", "II": "II: third counter", "IIIa": "III.a: third counter, no table",
        "IIIb": "III.b: third counter to 13:00, no table", "IV": "IV: third counter, no table, all to 17:00"}
cur, iv = SC["Current"], SC["IV"]
pval = lambda p: "$p<0.001$" if p < 0.001 else f"$p={p:.3f}$"
pm = lambda v: rf"{v[0]:.1f} $\pm$ {v[1]:.1f}"
d4, d23 = PAIR[("Current", "IV")], PAIR[("II", "IIIa")]
staff = COST["IV"]["teller_h"] - COST["Current"]["teller_h"]
saved = COST["Current"]["wait_h"] - COST["IV"]["wait_h"]

rows = "\n".join(rf"{NAME[k]} & {pm(SC[k]['wait_Q2'])} & {PAPER[k]['wait']:.1f} & {100 * SC[k]['over15'][0]:.0f}\% & "
                 rf"{COST[k]['teller_h']:.1f} \\" for k in NAME)
tests = "\n".join(" & ".join(r) + r" \\" for r in [
    (r"Arrivals are exponential", r"$\chi^2$ goodness of fit", rf"$\chi^2={R['chi2']['total']:.2f}<12.59$, $p={ST['chi2_p']:.2f}$", "keep"),
    (r"Our program = SimPy program", r"two-sample $t$, 6 setups", rf"smallest $p={min(v['p'] for v in ST['vs_simpy'].values()):.2f}$", "keep"),
    (r"Today's bank = the paper", r"$t$, 100 days vs 5 runs", rf"$p={VP['Current']['p']:.2f}$", "keep"),
    (r"Training = the paper", r"$t$, 100 days vs 5 runs", rf"$p={VP['I']['p']:.2f}$", "keep"),
    (r"Third counter (II) = the paper", r"$t$, 100 days vs 5 runs", pval(VP["II"]["p"]), "reject"),
    (r"Today's bank = IV", r"paired $t$", rf"{d4['dbar']:.1f} min saved, {pval(d4['p'])}", "reject"),
])

TEX = rf"""\documentclass[11pt,a4paper]{{article}}
\usepackage[margin=2cm]{{geometry}}
\usepackage{{graphicx,booktabs,enumitem,titlesec,xcolor}}
\usepackage[T1]{{fontenc}}\usepackage{{newtxtext,newtxmath}}
\definecolor{{r}}{{HTML}}{{C92025}}
\titleformat{{\section}}{{\large\bfseries\color{{r}}}}{{}}{{0pt}}{{}}\titlespacing*{{\section}}{{0pt}}{{11pt}}{{4pt}}
\setlist{{itemsep=3pt,topsep=3pt,leftmargin=1.3em}}\setlength{{\parindent}}{{0pt}}\setlength{{\parskip}}{{4pt}}
\begin{{document}}
{{\LARGE\bfseries Bank Queue Simulation: findings}}\\[4pt]
Ahmed Islam, Abdallah, Farah, Moaaz \hfill Performance Evaluation, AIU, December 2026

We rebuilt the bank of Madadi et al.\ (2013) as a simulation, ran each setup for {R['R']} days on the same customers, and
compared the waiting times.

\section{{Main result}}
\textbf{{Add a third counter and remove the information table (alternative IV).}} The mean wait falls from
{cur['wait_Q2'][0]:.0f} to {iv['wait_Q2'][0]:.0f} minutes for {staff:.0f} more staff hours a day. The paper chose the same alternative.

\section{{Results}}
\begin{{center}}\setlength{{\tabcolsep}}{{5pt}}\begin{{tabular}}{{lrrrr}}\toprule
Setup & Wait, min & Paper, min & Over 15 min & Staff h/day\\\midrule
{rows}
\bottomrule\end{{tabular}}\end{{center}}
\vspace{{-4pt}}{{\small Mean of 100 days $\pm$ the 95\% confidence interval. Over 15 min: the share of customers who wait that long.}}

\begin{{center}}\includegraphics[width=.72\linewidth]{{figures/boxes.pdf}}\\[-2pt]
{{\small The mean wait of each of the 100 days, for every setup.}}\end{{center}}

\section{{What we found}}
\begin{{itemize}}
\item \textbf{{Two counters are full.}} Customers bring {100 * R['formula'][0]['rho']:.0f}\% of the work two counters can do, and more once the table closes, so the line grows until tickets stop at 16:30.
\item \textbf{{The third counter does most of the work.}} It saves {PAIR[('I', 'II')]['dbar']:.0f} minutes more than training the staff.
\item \textbf{{It is needed all day.}} Closing it at 13:00 adds {-PAIR[('IIIa', 'IIIb')]['dbar']:.0f} minutes.
\item \textbf{{The table hardly matters.}} Keeping it saves {-ST['long']['dbar']:.2f} minutes (3000 days) and costs
{COST['II']['teller_h'] - COST['IV']['teller_h']:.1f} more staff hours a day than IV.
\item \textbf{{It is worth the cost.}} IV adds {staff:.0f} staff hours and removes {saved:.0f} hours of customer waiting a day.
\item \textbf{{Five runs, as in the paper, are too few.}} They leave $\pm${R['reps'][0]['hw']:.0f} minutes on today's wait; 100 days leave
$\pm${R['reps'][-1]['hw']:.0f}.
\end{{itemize}}

\newpage
\begin{{center}}\includegraphics[width=.8\linewidth]{{figures/profile.pdf}}\\[-2pt]
{{\small Customers waiting through the day: with two counters the line grows until 16:30.}}\end{{center}}

\section{{Hypothesis tests, $\alpha=0.05$}}
\begin{{center}}\begin{{tabular}}{{llll}}\toprule
$H_0$ & Test & Result & Decision\\\midrule
{tests}
\bottomrule\end{{tabular}}\end{{center}}

\section{{What stays open}}
With a third counter all day our waits are about half of the paper's. Bad luck in five runs does not explain it. A slow new
teller, 11 to 12 minutes per customer, would explain II, III.a and IV but not III.b. The advice is the same in both. The input data come from one day in
one branch, and the new counter's speed and the breakdown times are our assumptions.
\end{{document}}
"""
out = HERE / "Findings_Summary.tex"
out.write_text(TEX)
r = subprocess.run(["pdflatex", "-interaction=nonstopmode", out.name], cwd=HERE, capture_output=True, text=True)
print("\n".join(l for l in r.stdout.splitlines() if l.startswith(("!", "Overfull", "Output written"))))
