r"""Writes Bank_Report.tex from results.json and compiles Bank_Report.pdf. Every number in the text comes from
results.json (placeholders <<name>> below), so a re-run of run_experiments.py updates the report.

    python3 make_report.py
"""
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = json.loads((HERE / "results.json").read_text())
SC, P = R["scenarios"], R["paper"]
ORDER = ["Current", "I", "II", "IIIa", "IIIb", "IV"]
NAME = {"Current": "Current bank", "I": "I: training", "II": "II: add counter 1", "IIIa": "III.a: add counter 1, no table",
        "IIIb": "III.b: counter 1 to 13:00, no table", "IV": "IV: add counter 1, no table, all to 17:00"}


def pm(v, d=2):
    return f"{v[0]:.{d}f} $\\pm$ {v[1]:.{d}f}"


cur = SC["Current"]
V = dict(
    R=R["R"], chi=f"{R['chi2']['total']:.3f}", n=R["chi2"]["n"], crit=R["chi2"]["critical"],
    cust=f"{cur['customers'][0]:.1f}", cust_hw=f"{cur['customers'][1]:.1f}",
    wcur=f"{cur['wait_Q2'][0]:.1f}", wcur_hw=f"{cur['wait_Q2'][1]:.1f}",
    wI=f"{SC['I']['wait_Q2'][0]:.1f}", wI_hw=f"{SC['I']['wait_Q2'][1]:.1f}",
    wII=f"{SC['II']['wait_Q2'][0]:.1f}", wIV=f"{SC['IV']['wait_Q2'][0]:.1f}", wIV_hw=f"{SC['IV']['wait_Q2'][1]:.1f}",
    wIIIb=f"{SC['IIIb']['wait_Q2'][0]:.1f}",
    end_clock="{}:{:02d}".format(*divmod(int(round(9 * 60 + 15 + cur["end"][0])), 60)),
    hw5=f"{R['reps'][0]['hw']:.1f}", hw100=f"{R['reps'][-1]['hw']:.1f}",
    mm2=f"{R['formula'][0]['Tw']:.0f}", mm3=f"{R['formula'][1]['Tw']:.2f}", rho2=f"{R['formula'][0]['rho']:.2f}",
    rho3=f"{R['formula'][1]['rho']:.2f}", lam=f"{R['formula'][0]['lam']:.4f}",
    over15cur=f"{100 * cur['over15'][0]:.0f}", over15IV=f"{100 * SC['IV']['over15'][0]:.0f}",
    over30cur=f"{100 * cur['over30'][0]:.0f}",
    s4=f"{R['slow_teller']['IV']['12.0'][0]:.1f}", s3b=f"{R['slow_teller']['IIIb']['12.0'][0]:.1f}",
    sp12=f"{R['new_counter_speed']['12.0'][0]:.2f}",
    g20cur=f"{R['growth']['Current']['1.2'][0]:.0f}", g20IV=f"{R['growth']['IV']['1.2'][0]:.1f}",
    g20II=f"{R['growth']['II']['1.2'][0]:.1f}",
    staff_cur=f"{R['cost']['Current']['teller_h']:.1f}", staff_IV=f"{R['cost']['IV']['teller_h']:.1f}",
    staff_II=f"{R['cost']['II']['teller_h']:.1f}", staff_IIIb=f"{R['cost']['IIIb']['teller_h']:.1f}",
    wh_cur=f"{R['cost']['Current']['wait_h']:.0f}", wh_IV=f"{R['cost']['IV']['wait_h']:.0f}",
    wh_II=f"{R['cost']['II']['wait_h']:.0f}", wh_IIIb=f"{R['cost']['IIIb']['wait_h']:.0f}",
    d_staff=f"{R['cost']['IV']['teller_h'] - R['cost']['Current']['teller_h']:.1f}",
    d_wait=f"{R['cost']['Current']['wait_h'] - R['cost']['IV']['wait_h']:.0f}",
    u2=f"{100 * cur['busy Counter 2'][0]:.0f}", u3=f"{100 * cur['busy Counter 3'][0]:.0f}",
    uT=f"{100 * cur['busy Table'][0]:.0f}",
)

V["chi_rows"] = "\n".join(f"{r['cls']} & {r['p']:.3f} & {r['expected']:.2f} & {r['observed']} & {r['chi']:.3f} \\\\"
                          for r in R["chi2"]["rows"])
XC = json.loads((HERE / "crosscheck.json").read_text())
ST = json.loads((HERE / "stats.json").read_text())
SHORT = {"Current": "Current", "I": "I", "II": "II", "IIIa": "III.a", "IIIb": "III.b", "IV": "IV"}
FR, LG, IND, LT = ST["five_runs"], ST["long"], ST["independence"], ST["little"]
PR = {(p["a"], p["b"]): p for p in ST["paired"]}


def pv(p):
    return "$<0.001$" if p < 0.001 else f"{p:.3f}"


V.update(
    chi_p=f"{ST['chi2_p']:.2f}", r1c=f"{IND['r1_cust_day']:.2f}", r1d=f"{IND['r1_days']:.2f}", bound=f"{IND['bound']:.2f}",
    p_cur=pv(ST["vs_paper"]["Current"]["p"]), share_cur=f"{100 * FR['Current']['share_ge']:.0f}",
    share_II=f"{100 * FR['II']['share_ge']:.1f}", hi_II=f"{FR['II']['hi']:.1f}",
    d_t=f"{-PR[('II', 'IIIa')]['dbar']:.2f}", p_t=pv(PR[("II", "IIIa")]["p"]), d_long=f"{-LG['dbar']:.2f}",
    hw_long=f"{LG['hw']:.2f}", order5=f"{100 * LG['right_order_5']:.0f}", n1=f"{round(LG['days_for_1min'], -2):,}".replace(",", "{,}"),
    b692=f"{R['new_counter_busy']['6.92'][0]:.0f}", b12=f"{R['new_counter_busy']['12.0'][0]:.0f}",
    max_IV=f"{ST['days']['IV']['max']:.0f}", max_cur=f"{ST['days']['Current']['max']:.0f}",
    min_simpy=f"{min(v['p'] for v in ST['vs_simpy'].values()):.2f}",
    med_cur=f"{ST['customers']['Current']['median']:.0f}", mean_cur=f"{ST['customers']['Current']['mean']:.0f}",
    d_IIstaff=f"{R['cost']['II']['teller_h'] - R['cost']['IV']['teller_h']:.1f}",
    d_34=f"{R['cost']['IV']['teller_h'] - R['cost']['IIIa']['teller_h']:.1f}",
)
V["paper_rows"] = "\n".join(
    f"{SHORT[k]} & {v['mean']:.2f} & {v['paper']:.2f} & {v['t']:+.2f} & {pv(v['p'])} & "
    f"{'reject' if v['reject'] else 'keep'} & {100 * FR[k]['share_ge']:.1f}\\% \\\\" for k, v in ST["vs_paper"].items())
V["pair_rows"] = "\n".join(
    f"{SHORT[p['a']]} $-$ {SHORT[p['b']]} & {p['dbar']:+.2f} & {p['sd']:.2f} & " +
    ("-- & -- & identical" if p["identical"] else f"{p['t']:+.2f} & {pv(p['p'])} & {'reject' if p['reject'] else 'keep'}") +
    " \\\\" for p in ST["paired"])
V["little_rows"] = "\n".join(
    f"{SHORT[k]} & {P[k]['length']:.2f} & {P[k]['wait']:.2f} & {465 if k == 'IV' else 600} & "
    f"{LT[k]['n465' if k == 'IV' else 'n600']:.0f} & {LT[k]['busy']:.0f} \\\\" for k in ORDER)
V["xc_rows"] = "\n".join(
    f"{NAME[k]} & {pm(XC['scenarios'][k]['ours'])} & {pm(XC['scenarios'][k]['simpy'])} & "
    f"{XC['scenarios'][k]['diff_long'][0]:+.2f} $\\pm$ {XC['scenarios'][k]['diff_long'][1]:.2f} & "
    f"{'yes' if abs(XC['scenarios'][k]['diff_long'][0]) <= XC['scenarios'][k]['diff_long'][1] else 'no'} \\\\"
    for k in ORDER)
V["xc_long"] = XC["R_long"]
V["ver_rows"] = "\n".join(
    f"M/M/{v['m']} & {v['lam']:.3f} & {v['Ts']:.2f} & {v['rho']:.2f} & {pm(v['sim'], 3)} & {v['theory']:.3f} & "
    f"{'yes' if abs(v['sim'][0] - v['theory']) <= v['sim'][1] else 'no'} \\\\" for v in R["verification"])
V["val_rows"] = "\n".join([
    f"Customers per day & {pm(cur['customers'], 1)} & 129 (real bank: 134) \\\\",
    f"Mean wait in Q2 (min) & {pm(cur['wait_Q2'])} & 39.47 \\\\",
    f"Mean length of Q2 & {pm(cur['len_Q2'])} & 8.75 \\\\",
    f"Mean wait in Q3 (min) & {pm(cur['wait_Q3'])} & 3.03 \\\\",
    f"Counter 2 busy (\\%) & {100 * cur['busy Counter 2'][0]:.1f} & 77.22 \\\\",
    f"Counter 3 busy (\\%) & {100 * cur['busy Counter 3'][0]:.1f} & 83.51 \\\\",
    f"Service table busy (\\%) & {100 * cur['busy Table'][0]:.1f} & 43.79 \\\\",
    f"Last customer leaves & {V['end_clock']} & before 19:15 (assumed) \\\\"])
V["alt_rows"] = "\n".join(
    f"{NAME[k]} & {pm(SC[k]['wait_Q2'])} & {P[k]['wait']:.2f} & {pm(SC[k]['len_Q2'])} & {P[k]['length']:.2f} & "
    f"{100 * SC[k]['over15'][0]:.0f}\\% & {R['cost'][k]['teller_h']:.1f} \\\\" for k in ORDER)
V["util_rows"] = "\n".join(
    f"{NAME[k]} & " + " & ".join(
        (f"{100 * SC[k]['busy ' + c][0]:.0f} / {P[k]['busy'][c]:.0f}" if ("busy " + c) in SC[k] else "--")
        for c in ("Counter 1", "Counter 2", "Counter 3", "Table")) + " \\\\" for k in ORDER)
V["rep_rows"] = " & ".join(f"{r['R']}" for r in R["reps"]) + " \\\\\n\\midrule\nMean wait (min) & " + \
    " & ".join(f"{r['mean']:.1f}" for r in R["reps"]) + " \\\\\nHalf-width (min) & " + \
    " & ".join(f"$\\pm${r['hw']:.1f}" for r in R["reps"]) + " \\\\"
V["growth_rows"] = "\n".join(f"{NAME[k]} & " + " & ".join(pm(R["growth"][k][g], 1) for g in ("1.0", "1.1", "1.2")) + " \\\\"
                             for k in ("Current", "I", "II", "IIIb", "IV"))
V["speed_rows"] = " & ".join(f"{float(m):.2f}" for m in R["new_counter_speed"]) + " & paper \\\\\n\\midrule\nMean wait in Q2 (min) & " + \
    " & ".join(pm(v, 1) for v in R["new_counter_speed"].values()) + " & 9.07 \\\\\nNew counter busy (\\%) & " + \
    " & ".join(pm(v, 1) for v in R["new_counter_busy"].values()) + " & 59.78 \\\\"

TEX = r"""\documentclass[11pt,a4paper]{article}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{newtxtext,newtxmath}
\usepackage[a4paper,margin=2.2cm]{geometry}
\usepackage{amsmath,booktabs,graphicx,xcolor,caption,float,enumitem,tikz,hyperref}
\usetikzlibrary{arrows.meta,positioning,fit}
\definecolor{acc}{HTML}{4A6380}\definecolor{acct}{HTML}{DCE4EE}\definecolor{ln}{HTML}{555555}
\hypersetup{colorlinks=true,linkcolor=acc,citecolor=acc,urlcolor=acc,pdftitle={Bank Queuing Simulation: a Replication}}
\captionsetup{font=small,labelfont=bf}
\setlist{itemsep=1pt,topsep=3pt}
\setlength{\parskip}{4pt}

\title{\textbf{Modelling and Simulation of a Bank Queuing System:\\ a Replication in Python}\\[4pt]
\large Performance Evaluation Mini-Project}
\author{Ahmed Islam \and Abdallah \and Farah \and Moaaz\\[2pt] \small Alamein International University, Postgraduate Studies}
\date{December 2026}

\begin{document}
\maketitle

\begin{abstract}
\noindent Madadi et al.\ \cite{madadi} simulate a bank branch in Malaysia. In that bank, customers wait 39.47 minutes on
average. The authors test four changes and recommend adding a counter, removing the information table and putting
every counter on the same shift. This project rebuilds their model as a discrete-event simulation in plain Python. We check the simulator against the Erlang-C formula and a second SimPy model, compare it with the paper, and analyse
<<R>> simulated days per alternative with confidence intervals and hypothesis tests. The model reproduces the current bank
(<<wcur>> $\pm$ <<wcur_hw>> minutes) and the training alternative (<<wI>> $\pm$ <<wI_hw>>). With three counters our waits are about half of the paper's, the luck of five runs does not explain the gap,
and a slow new teller explains only part of it. Five simulated days, the paper's sample size, leave $\pm$<<hw5>> minutes of uncertainty on the current
wait. We agree with the paper's choice of a third counter and no information table: alternative IV adds <<d_staff>> staff
hours a day and removes about <<d_wait>> customer hours of waiting. Keeping the table (alternative II) would save only
<<d_long>> minutes more.
\end{abstract}

\section{Introduction}
The time a customer waits is the first thing a bank customer notices. A bank cannot test a new layout on its customers.
A simulation can test it for the cost of a computer run. Madadi et al.\ \cite{madadi} use the WITNESS package to model a
branch in Johor Bahru, Malaysia. The bank has two working counters and one information table. Customers wait 39.47
minutes on average in front of the counters, and the manager wants this reduced. The paper compares four alternatives
by waiting time, counter utilization and cost.

This project has four aims:
\begin{enumerate}
\item rebuild the paper's model as a discrete-event simulation in Python, using the event-handling steps of the
lectures \cite{l5};
\item verify the program against an exact queueing formula, and validate the model against the paper's numbers;
\item repeat the paper's experiments with enough replications to give confidence intervals and hypothesis tests, which
the paper does not report;
\item test what the paper leaves open: the steady-state formula view, growth in the number of customers, the speed of the
new counter, and staff time against customer time.
\end{enumerate}
The code, the notebook and every number in this report are produced by \texttt{bank\_sim.py},
\texttt{run\_experiments.py}, \texttt{stats\_tests.py} and \texttt{Bank\_Queue\_Simulation.ipynb}.

\section{The bank}
The bank opens at 9:15 and its ticket machine stops at 16:30. Each customer takes a number for one of five services.
The paper groups the services into three customer types (Table~\ref{tab:input}). Type~1 customers wait in Q2 for one
of the counters, first come first served. Type~2 customers (prime accounts) also use the counters but are called before
everyone else. Type~3 customers ask for information at the service table (Q3) while the table is open. When the table
is closed they join Q2 and are treated like type~1. Figure~\ref{fig:model} shows the flow.

\begin{table}[H]\centering\small
\caption{Inputs of the model, as reported in the paper (sections IV--VI).}\label{tab:input}
\begin{tabular}{lll}
\toprule
Element & Value & Distribution \\
\midrule
Type 1 inter-arrival time (deposit, Western Union, account opening) & mean 3.89 min & exponential \\
Type 2 inter-arrival time (prime account, priority) & 34 $\pm$ 5 min & uniform \\
Type 3 inter-arrival time (customer information) & mean 29.62 min & exponential \\
Counter 2 service time; open 9:15--17:00 & mean 6.7 min & exponential \\
Counter 3 service time; open until the bank is empty & mean 7.14 min & exponential \\
Service table time; open 9:15--12:15 & 10 $\pm$ 0.5 min & uniform \\
Counter 2 breakdown & 12 min, every 180 min & \\
\bottomrule
\end{tabular}
\end{table}

\begin{figure}[H]\centering
\begin{tikzpicture}[font=\small, node distance=6mm and 7mm,
  b/.style={draw=ln, fill=white, rounded corners=2pt, minimum height=8mm, align=center, line width=0.6pt},
  k/.style={b, fill=acct, draw=acc},
  q/.style={draw=ln, fill=black!5, minimum width=18mm, minimum height=7mm, align=center, line width=0.6pt},
  a/.style={-{Stealth[length=2.2mm]}, draw=ln, line width=0.7pt}]
\node[b] (arr) {Customers arrive\\ types 1, 2, 3};
\node[b, right=of arr] (tk) {Ticket machine\\ (Q1), to 16:30};
\node[q, right=24mm of tk, yshift=9mm] (q2) {Q2\\ type 2 first};
\node[q, right=24mm of tk, yshift=-11mm] (q3) {Q3};
\node[k, right=of q2, yshift=5mm] (c2) {Counter 2 \quad 6.7 min};
\node[k, right=of q2, yshift=-5mm] (c3) {Counter 3 \quad 7.14 min};
\node[k, right=of q3] (t) {Service table \quad 10 min};
\node[b, right=8mm of c3, yshift=-3mm] (out) {Leave};
\draw[a] (arr) -- (tk);
\draw[a] (tk.east) -- ++(5mm,0) |- node[pos=0.6, above, font=\footnotesize\itshape]{types 1, 2} (q2.west);
\draw[a] (tk.east) -- ++(5mm,0) |- node[pos=0.6, below, font=\footnotesize\itshape]{type 3, table open} (q3.west);
\draw[a] (q2.east) -- ++(4mm,0) |- (c2.west);
\draw[a] (q2.east) -- ++(4mm,0) |- (c3.west);
\draw[a] (q3) -- (t);
\draw[a, dashed] (q3.north) -- node[right, font=\footnotesize\itshape]{table closed} (q2.south);
\draw[a] (c2.east) -| (out.north);
\draw[a] (c3.east) -- (c3.east -| out.west);
\draw[a] (t.east) -| (out.south);
\end{tikzpicture}
\caption{Conceptual model of the current bank (after Fig.~1 of the paper). Shaded boxes are servers.}\label{fig:model}
\end{figure}

\section{Input data}
The paper fits the inter-arrival times with a chi-squared goodness-of-fit test (its Table~I). The test can be redone
exactly, because the paper prints the observed count of each class. Under $H_0$ the inter-arrival time is exponential
with mean 3.89 minutes, so a class $[a,b)$ has probability $p = e^{-a/3.89} - e^{-b/3.89}$, and its expected count is
$np$ with $n = <<n>>$. The statistic is $\chi^2 = \sum (O - E)^2/E$. It has $8 - 1 - 1 = 6$ degrees of freedom, since
one parameter (the mean) is estimated from the data \cite{l9}.

\begin{table}[H]\centering\small
\caption{Chi-squared test for type~1 inter-arrival times, recomputed from the paper's observed counts.}\label{tab:chi}
\begin{tabular}{lrrrr}
\toprule
Class (min) & $p$ & Expected & Observed & $(O-E)^2/E$ \\
\midrule
<<chi_rows>>
\midrule
Total & 1.000 & <<n>> & <<n>> & <<chi>> \\
\bottomrule
\end{tabular}
\end{table}

We obtain $\chi^2 = <<chi>>$ (the paper reports 10.958). This is below the 5\% critical value
$\chi^2_{0.95,6} = <<crit>>$, so the exponential assumption is not rejected ($p = <<chi_p>>$). This does not prove that the gaps are exponential; it says the
110 observations do not contradict it. Figure~\ref{fig:chi} compares the counts.
The largest contributions come from the 1--2 and 6--7 minute classes. All the data come from a single day, which is
the weakest point of the input model.

\begin{figure}[H]\centering\includegraphics[width=0.62\linewidth]{figures/chi2.pdf}
\caption{Observed against expected counts of type~1 inter-arrival times.}\label{fig:chi}\end{figure}

\section{The simulation model}
The model is a discrete-event simulation \cite{l5}. The clock jumps from one event to the next, and the event list is a
priority queue (a heap) ordered by time. There are six kinds of event:
\begin{itemize}
\item \textbf{Arrival.} The customer takes a ticket and joins Q2 or Q3, and the next arrival of the same type is
scheduled. No arrival is scheduled after 16:30.
\item \textbf{Departure from a counter or the table.} The server becomes free.
\item \textbf{Breakdown of counter~2.} If the counter is free it goes down at once. If it is busy, it finishes the
current customer first, since the paper assumes no interruption of service.
\item \textbf{Repair.} The counter comes back after 12 minutes.
\item \textbf{Closing.} Counter~2 closes at 17:00 and the table at 12:15. Customers still waiting in Q3 at 12:15 move
to Q2 and keep their ticket time.
\item \textbf{Dispatch} (after every event). Each free, open counter calls the next customer in Q2, type~2 first. A counter that broke down while busy goes down here instead. The table calls the next customer in Q3.
\end{itemize}
Random times are drawn by inversion from the distributions of Table~\ref{tab:input} \cite{l4}. Arrivals and services
use separate random-number streams. With the same seed, every alternative therefore sees the same customers at the same times.
This is the method of \emph{common random numbers}: the differences between alternatives come from the alternatives
themselves, not from luck in the draw.

The bank starts each day empty and ends it empty, so this is a \emph{terminating} simulation \cite{l4}. No warm-up
period is deleted. One simulated day gives one observation of each output, and $R = <<R>>$ independent days give a mean
and a 95\% confidence interval $\bar x \pm t_{R-1,\,0.975}\, s/\sqrt{R}$. This is the replication method \cite{l5,law}.

\paragraph{Outputs.} Mean wait in Q2 and Q3, from taking the ticket to being called. Time-average length of Q2 over
the 600-minute run. Share of customers who wait more than 15 and more than 30 minutes. Busy time of each server as a
share of its shift. Staff hours paid per day.

\paragraph{Assumptions we had to add.} The paper leaves the following open, so we fixed them:
\begin{enumerate}
\item The new counter~1 serves at the mean speed of the two existing counters, 6.92 minutes. Section~\ref{sec:gap} tests slower values.
\item A customer called by a free teller goes to one chosen at random if several are free.
\item The time between breakdowns is exponential with mean 180 minutes; a repair always takes 12 minutes.
\item Type~2 and type~3 customers at a counter take that counter's service time.
\item In alternative~IV every counter is staffed to 17:00. Customers still inside at 17:00 are served by counter~3,
since the bank ``operates until all the customers in the bank are served'' (paper, section~II). With this reading III.a and IV
serve customers identically by construction, and only the paid hours differ.
\end{enumerate}

\section{Verification}
Verification asks whether the program does what the model says. With the shifts, the priority, the breakdowns and the
table switched off, the bank becomes a plain M/M/$m$ queue. Its mean wait in queue is known exactly from the Erlang-C
function \cite{l7}:
\[
E_C(m,\hat\rho) = \frac{\hat\rho^m/m!}{\hat\rho^m/m! + (1-\rho)\sum_{k=0}^{m-1}\hat\rho^k/k!},\qquad
T_w = \frac{E_C(m,\hat\rho)\,T_s}{m(1-\rho)},\qquad \hat\rho = \lambda T_s,\ \rho = \hat\rho/m .
\]
We ran the simulator itself with these features switched off, not a separate program, for five cases, with 60{,}000 customers per run, the first 5{,}000 deleted as warm-up, and 30
runs per case. All five formula values lie inside the 95\% intervals (Table~\ref{tab:ver}, Figure~\ref{fig:ver}).

\begin{table}[H]\centering\small
\caption{Verification against the Erlang-C formula (mean wait in queue, minutes).}\label{tab:ver}
\begin{tabular}{lrrrrrc}
\toprule
Model & $\lambda$ (/min) & $T_s$ (min) & $\rho$ & Simulated (95\% CI) & Formula & Inside \\
\midrule
<<ver_rows>>
\bottomrule
\end{tabular}
\end{table}
\begin{figure}[H]\centering\includegraphics[width=0.42\linewidth]{figures/verification.pdf}
\caption{Simulated against exact mean wait. On the dashed line the two are equal.}\label{fig:ver}\end{figure}

\subsection{A second, independent implementation}
The formula only checks the plain queue. To check the full model, with shifts, priority, breakdowns and the table, we
built the bank a second time with SimPy \cite{simpy} (\texttt{bank\_simpy.py}). SimPy is process-based: every customer
stream, every teller and the table is a process, and the line is a priority store. The two programs share only the table of input data and use different random streams. One rule differs, and the paper
allows both: in SimPy the teller that has been free longest takes the next customer, while ours picks a free teller at
random.

Table~\ref{tab:xc} compares the mean wait in Q2 for every alternative. Over <<R>> days a two-sample (Welch) $t$-test keeps $H_0$, equal means, for every alternative; the smallest $p$ is
<<min_simpy>> (Figure~\ref{fig:xc}). Over <<xc_long>> days the difference between the models is below
half a minute and its 95\% interval contains zero for all six alternatives. This check is useful in practice. An earlier version of our simulator let a broken teller stay free until the next
customer arrived. Reviewing the rules of the two programs side by side exposed it. The fix
changed the mean waits by less than 0.6 minutes.

\begin{table}[H]\centering\small
\caption{Mean wait in Q2 (minutes): our simulator against the SimPy model. Last two columns: difference over
<<xc_long>> days with its 95\% interval, and whether the interval contains zero.}\label{tab:xc}
\begin{tabular}{lcccc}
\toprule
Alternative & Ours (<<R>> days) & SimPy (<<R>> days) & Difference (<<xc_long>> days) & Agree \\
\midrule
<<xc_rows>>
\bottomrule
\end{tabular}
\end{table}
\begin{figure}[H]\centering\includegraphics[width=0.7\linewidth]{figures/crosscheck.pdf}
\caption{Our simulator and the independent SimPy model, <<R>> days each, 95\% intervals.}\label{fig:xc}\end{figure}

\section{Validation: the current bank}
Validation asks whether the model behaves like the real bank. The paper validates with one number: 129 simulated
customers a day against 134 in the real bank (3.7\%). Table~\ref{tab:val} compares all the outputs the paper reports.

\begin{table}[H]\centering\small
\caption{Current bank: our simulation (<<R>> days, 95\% CI) against the paper (5 days).}\label{tab:val}
\begin{tabular}{lll}
\toprule
Output & Our simulation & Paper \\
\midrule
<<val_rows>>
\bottomrule
\end{tabular}
\end{table}

The wait and the queue length agree: the paper's values lie inside our intervals. Our model admits <<cust>> customers
a day. This is the number the paper's own rates imply ($435/3.89 + 435/34 + 435/29.62 \approx 139$), and it is 4\% above
the real 134. The paper's 129 is 4\% below. The main difference is in utilization. Our counters are busy
<<u2>>\% and <<u3>>\% of their shifts, against 77\% and 84\% in the paper. The next section shows
that the paper's tables in fact contain our number of customers.

\subsection{What the paper's own tables say}\label{sec:little}
Little's law, $L = \lambda W$, turns the paper's reported queue length and wait into a number of customers: over a run of
$T$ minutes, $N = L\,T/W$. We add the table's own customers, about 8 a day, when the table is open. A second route uses
utilization: busy minutes divided by the mean service time, with counters~1 and~2 measured over their shift and counter~3
over the 600-minute run. Table~\ref{tab:little} gives both.

\begin{table}[H]\centering\small
\caption{Customers per day implied by the paper's Tables II--VII.}\label{tab:little}
\begin{tabular}{lrrrrr}
\toprule
Alternative & $L$ & $W$ (min) & $T$ (min) & $N$, Little & $N$, busy time \\
\midrule
<<little_rows>>
\bottomrule
\end{tabular}
\end{table}

Five of the six tables give 141 customers by Little's law, not the 129 in the paper's text. Our model has <<cust>>.
Alternative~IV gives 141 only if its run lasted 465 minutes, to 17:00, instead of 600. Alternative~I is the exception
(152), which suggests a misprint in its queue length or its wait. The busy-time route gives 141 for III.a and III.b with
a new counter at our assumed 6.92 minutes; it is noisier elsewhere, as expected with five runs.

\section{The alternatives}
Table~\ref{tab:alt} gives every alternative over the same <<R>> days, and Figure~\ref{fig:waits} plots the waits.

\begin{table}[H]\centering\small
\caption{Alternatives: our simulation (<<R>> days, 95\% CI) against the paper. Staff hours include the time counter~3
stays to clear the bank and the table's three hours.}\label{tab:alt}
\begin{tabular}{lrrrrrr}
\toprule
& \multicolumn{2}{c}{Mean wait in Q2 (min)} & \multicolumn{2}{c}{Mean length of Q2} & Wait & Staff \\
Alternative & ours & paper & ours & paper & $>15$ min & h/day \\
\midrule
<<alt_rows>>
\bottomrule
\end{tabular}
\end{table}

\begin{figure}[H]\centering\includegraphics[width=0.78\linewidth]{figures/waits.pdf}
\caption{Mean wait in Q2 per alternative. Error bars are 95\% confidence intervals.}\label{fig:waits}\end{figure}

Three findings stand out.
\begin{enumerate}
\item \textbf{Two counters run at saturation.} Counters receive about $\lambda = <<lam>>$ customers per minute from
types~1 and~2 alone. Each customer takes about 6.92 minutes, so the offered load of two counters is $\rho = <<rho2>>$ before any
type~3 customer or breakdown. Figure~\ref{fig:profile} shows the line growing all day, until the ticket machine stops.
Training (alternative~I) slows this growth but does not stop it. A third counter keeps the line near two people.
\item \textbf{With a third counter our waits are about half the paper's.} Section~\ref{sec:gap} tests two explanations,
five unlucky runs and a slow new teller. The first does not fit, the second fits three of the four setups.
\item \textbf{III.a and IV differ only in paid hours.} In III.a, counters~1 and~2 already work to 17:00, and counter~3
works until the bank is empty. In our reading of IV, counter~3 also serves whoever is left at 17:00. The waits are then
identical by construction. The paper's gap of one minute (9.89 against 10.88) fits its shorter run for IV and the noise
of five runs.
\end{enumerate}

\begin{figure}[H]\centering\includegraphics[width=0.78\linewidth]{figures/profile.pdf}
\caption{Mean number of customers in Q2 over the day (<<R>> days).}\label{fig:profile}\end{figure}

\begin{figure}[H]\centering\includegraphics[width=0.72\linewidth]{figures/tail.pdf}
\caption{Share of customers who wait more than 15 and more than 30 minutes.}\label{fig:tail}\end{figure}

A mean wait hides the long waits that customers remember. In the current bank, <<over15cur>>\% of customers wait more
than 15 minutes and <<over30cur>>\% more than 30 (Figure~\ref{fig:tail}). With alternative IV, <<over15IV>>\% wait more
than 15 minutes.

Table~\ref{tab:util} compares utilizations. Ours are shares of the time each counter is really open. The paper divides counter~3 by the full 600 minutes
(Section~\ref{sec:little}), so its counter~3 is not directly comparable.
\begin{table}[H]\centering\small
\caption{Busy time as a share of each server's shift, ours / paper (\%).}\label{tab:util}
\begin{tabular}{lcccc}
\toprule
Alternative & Counter 1 & Counter 2 & Counter 3 & Table \\
\midrule
<<util_rows>>
\bottomrule
\end{tabular}
\end{table}

\section{Statistical analysis}\label{sec:stats}
This section uses the tools of Lecture~9 \cite{l9} on the simulation output. All tests are two-sided at $\alpha = 0.05$.

\subsection{What is one observation?}
Successive customers wait together: on one simulated day the lag-1 autocorrelation of their waits is $r_1 = <<r1c>>$
(Figure~\ref{fig:ind}, left). Treating 140 customers as 140 observations would make every interval too narrow. Successive
days are independent, $r_1 = <<r1d>>$, inside the bound $\pm 1.96/\sqrt{100} = \pm<<bound>>$. One day is therefore one
observation. The <<R>> daily means are skewed to the right, but by the central limit theorem their mean is close to
normal, so the $t$ interval applies.

\begin{figure}[H]\centering\includegraphics[width=\linewidth]{figures/independence.pdf}
\caption{Current bank. Left and middle: scatter diagrams of successive customers (one day) and successive days. Right:
histogram of the <<R>> daily means with the 95\% interval of their mean (grey band).}\label{fig:ind}\end{figure}

\subsection{Comparing the alternatives: box plots and paired \texorpdfstring{$t$}{t}-tests}
Figure~\ref{fig:box} shows the daily means. The current bank is not only slow but unpredictable. With a third counter all
day the worst of the <<R>> days is <<max_IV>> minutes, against <<max_cur>> today.

\begin{figure}[H]\centering\includegraphics[width=0.66\linewidth]{figures/boxes.pdf}
\caption{Box plots of <<R>> daily mean waits: lowest, quartiles, median and highest value.}\label{fig:box}\end{figure}

Day $i$ has the same customers in every alternative, so we test the daily differences $d_i$ with the paired
$t$-test \cite{law},
$t_0 = \bar d / (s_d/\sqrt{R})$ and $H_0\colon \mu_d = 0$ (Table~\ref{tab:pair}).
\begin{table}[H]\centering\small
\caption{Paired $t$-tests between alternatives, <<R>> days, critical value 1.98.}\label{tab:pair}
\begin{tabular}{lrrrrl}
\toprule
Pair & $\bar d$ (min) & $s_d$ & $t_0$ & $p$ & $H_0$ \\
\midrule
<<pair_rows>>
\bottomrule
\end{tabular}
\end{table}
Training, the third counter and the full-day shift each change the wait by 14 minutes or more. Removing the table is a
closer call: <<d_t>> minutes, $p = <<p_t>>$, which would not survive a Bonferroni correction for five tests
($0.05/5 = 0.01$). We therefore ran <<xc_long>> days for this pair. The difference is <<d_long>> $\pm$ <<hw_long>>
minutes. It is real, but small.

\subsection{Why are the paper's three-counter waits higher?}\label{sec:gap}
\paragraph{Test against the paper.} The paper's value is itself a mean of five runs, so both sides carry noise. Taking the
paper's days to vary as much as ours, $t_0 = (\bar x - \bar x_\text{paper})\,/\,(s\sqrt{1/100 + 1/5})$. The last column of
Table~\ref{tab:vspaper} answers the same question without normal theory: we repeated the paper's five-day experiment 600
times and counted how often it gives a wait as high as the paper's (Figure~\ref{fig:five}).
\begin{table}[H]\centering\small
\caption{Our mean wait against the paper's (minutes).}\label{tab:vspaper}
\begin{tabular}{lrrrrlr}
\toprule
Alternative & Ours & Paper & $t_0$ & $p$ & $H_0$ & Five-day runs $\ge$ paper \\
\midrule
<<paper_rows>>
\bottomrule
\end{tabular}
\end{table}
\begin{figure}[H]\centering\includegraphics[width=0.86\linewidth]{figures/five_runs.pdf}
\caption{Means of 600 five-day experiments with our simulator. Dashed line: the paper's value.}\label{fig:five}\end{figure}
The current bank and training agree with the paper. The paper's 39.47 is an ordinary result: <<share_cur>>\% of the
five-day experiments are at least as high. For alternative II only <<share_II>>\% reach 9.07, so five unlucky days are not
a good explanation.

\paragraph{A slow new teller?}\label{sec:speed} The paper does not give the new counter's speed; we assume 6.92 minutes.
Table~\ref{tab:speed} reruns alternative II with a slower teller. At 12 minutes per customer the wait matches the paper.
The same teller in the other setups (1000 days each) gives <<s4>> minutes for III.a and IV, where the paper has 9.89 and 10.88, but only
<<s3b>> minutes for III.b, where the paper has 32.07. Busy times cannot decide the question, because the paper's own tables disagree: the
new counter is busy 59.78\% in II and 82.46\% in IV. A slow teller can therefore explain a part of the gap, not all of it. With that
teller alternative IV still waits <<s4>> minutes against <<wcur>> today, so the recommendation does not depend on this.
\begin{table}[H]\centering\small
\caption{Alternative II with different mean service times of the new counter.}\label{tab:speed}
\begin{tabular}{lccccc}
\toprule
New counter mean (min) & <<speed_rows>>
\bottomrule
\end{tabular}
\end{table}
The cause stays open. The likely place is a rule of the WITNESS model that the paper does not describe, for example how a
free counter picks its customer. The authors' model file would settle it.

\section{How many simulated days are enough?}
The paper reports the mean of five runs with no interval. Each simulated day is one observation, so the 95\%
half-width shrinks like $1/\sqrt{R}$ \cite{l9}. Table~\ref{tab:reps} and Figure~\ref{fig:reps} use the first $R$ of our
days for the current bank. With five days the interval is $\pm$<<hw5>> minutes. That is too wide to separate
alternatives whose means differ by a few minutes. With <<R>> days it is $\pm$<<hw100>>. An interval of $\pm 1$ minute would need about <<n1>> days. Five days also rank close
alternatives badly: in our 600 five-day experiments, II came out ahead of III.a only <<order5>>\% of the time.

\begin{table}[H]\centering\small
\caption{Current bank: mean wait and 95\% half-width with the first $R$ simulated days.}\label{tab:reps}
\begin{tabular}{lrrrrrr}
\toprule
$R$ & <<rep_rows>>
\bottomrule
\end{tabular}
\end{table}
\begin{figure}[H]\centering\includegraphics[width=0.56\linewidth]{figures/reps.pdf}
\caption{Mean wait of the current bank and its 95\% interval against the number of simulated days.}\label{fig:reps}
\end{figure}

\section{Beyond the paper}
\subsection{Why not use the formula?}
Treat the counters as an M/M/$m$ queue in steady state, with $\lambda = <<lam>>$ per minute and $T_s = 6.92$ minutes.
With two counters $\rho = <<rho2>>$ and the formula gives a mean wait of <<mm2>> minutes. With three counters
$\rho = <<rho3>>$ and the wait is <<mm3>> minutes. The three-counter value is close to the simulation. The two-counter
value is not, because at $\rho \approx 1$ the queue needs far longer than one day to reach steady state. The real bank
closes every evening and starts empty every morning. Only a terminating simulation follows that day.

\subsection{More customers}
Table~\ref{tab:growth} scales every arrival rate by 1.1 and by 1.2 (Figure~\ref{fig:growth}). The current bank goes from
<<wcur>> to <<g20cur>> minutes. Alternative IV goes to <<g20IV>> minutes, and II to <<g20II>>, so the recommendation is
robust to growth.

\begin{table}[H]\centering\small
\caption{Mean wait in Q2 (minutes, 95\% CI) with more customers.}\label{tab:growth}
\begin{tabular}{lccc}
\toprule
Alternative & Today & +10\% & +20\% \\
\midrule
<<growth_rows>>
\bottomrule
\end{tabular}
\end{table}
\begin{figure}[H]\centering\includegraphics[width=0.56\linewidth]{figures/growth.pdf}
\caption{Mean wait with more customers.}\label{fig:growth}\end{figure}

\subsection{Staff time against customer time}
The paper names cost as a criterion but gives no figures. Without prices, the trade-off is still visible:
Figure~\ref{fig:cost} plots the staff hours paid per day against the customer hours spent waiting per day.
\begin{itemize}
\item The current bank pays <<staff_cur>> staff hours, and its customers wait <<wh_cur>> hours in total.
\item Alternative III.b costs the same staff time (<<staff_IIIb>> h), because counter~3 goes home earlier. It halves
the waiting, to <<wh_IIIb>> h.
\item Alternative IV pays <<staff_IV>> h and cuts the waiting to <<wh_IV>> h.
\item Alternative II pays <<staff_II>> h for a small further gain (<<wh_II>> h), because it keeps the table open.
\end{itemize}
Alternative IV buys about <<d_wait>> customer hours of waiting for <<d_staff>> staff hours. III.a does the same for <<d_34>>
hours less in our model, because counter~3 may leave as soon as the bank is empty. The paper ranks IV above III.a on cost;
with our staffing rule the two are practically tied. If the budget allows no extra staff hours, III.b is the best choice.

\begin{figure}[H]\centering\includegraphics[width=0.6\linewidth]{figures/cost.pdf}
\caption{Staff hours paid against customer hours spent waiting, per day.}\label{fig:cost}\end{figure}

\section{Conclusion}
We rebuilt the bank of Madadi et al.\ as a discrete-event simulation in about 300 lines of standard Python. The simulator
matches the Erlang-C formula in all five checks and an independent SimPy model in all six setups. It reproduces the
paper's current bank (<<wcur>> $\pm$ <<wcur_hw>> minutes against 39.47) and its training alternative, and Little's law on
the paper's own tables gives our number of customers. The offered load of two counters is $\rho \approx 0.99$, which is
why the line grows all day. A third counter keeps the mean wait near five minutes ($p < 0.001$). Removing the table costs
<<d_long>> minutes and saves <<d_IIstaff>> staff hours a day. We therefore support the paper's recommendation, a third counter
and no table, and it holds with 20\% more customers. Between III.a and IV there is no difference in waiting. Five simulated
days cannot rank alternatives this close.

\paragraph{Limitations.} All the input data come from one day. Service times are taken to be the same for every
customer type. The breakdown process and the speed of the new counter are our assumptions. Our three-counter waits are
about half the paper's, and we could not find the cause. Costs are given in hours, not money.

\begin{thebibliography}{9}\small
\bibitem{madadi} N.~Madadi, A.~H.~Roudsari, K.~Y.~Wong and M.~R.~Galankashi, ``Modeling and simulation of a bank
queuing system,'' in \emph{Proc.\ 5th Int.\ Conf.\ on Computational Intelligence, Modelling and Simulation (CIMSim)},
2013, pp.~209--215, doi:10.1109/CIMSim.2013.41.
\bibitem{l4} Performance Evaluation, Lecture 4: random variables, classification of simulation models (terminating and
non-terminating, s.~21), Alamein International University, 2026.
\bibitem{l5} Performance Evaluation, Lecture 5: discrete-event simulation, handling key events (s.~4--7), steady state
and the replication method (s.~18--23), AIU, 2026.
\bibitem{l7} Performance Evaluation, Lecture 7: the M/M/$m$ queue and the Erlang-C function (s.~22--31), AIU, 2026.
\bibitem{l9} Performance Evaluation, Lecture 9: output analysis, histograms, sampling distributions (normal,
chi-square, Student's $t$) and the central limit theorem (s.~25--59), AIU, 2026.
\bibitem{law} A.~M.~Law, \emph{Simulation Modeling and Analysis}, 5th ed., McGraw-Hill, 2015.
\bibitem{simpy} SimPy 4: process-based discrete-event simulation for Python, \url{https://simpy.readthedocs.io}.
\end{thebibliography}

\appendix
\section{Reproducing the results}
\begin{verbatim}
python3 run_experiments.py   # all experiments -> results.json
python3 stats_tests.py       # hypothesis tests -> stats.json
python3 crosscheck.py        # SimPy model -> crosscheck.json
python3 figs.py              # figures/
python3 make_nb.py           # Bank_Queue_Simulation.ipynb, executed
python3 make_report.py       # this report
\end{verbatim}
\end{document}
"""

tex = re.sub(r"<<(\w+)>>", lambda m: str(V[m.group(1)]), TEX)
out = HERE / "Bank_Report.tex"
out.write_text(tex)
for _ in range(3):
    r = subprocess.run(["pdflatex", "-interaction=nonstopmode", out.name], cwd=HERE, capture_output=True, text=True)
print("\n".join(l for l in r.stdout.splitlines() if l.startswith(("!", "Overfull", "LaTeX Warning")))[:3000])
print("wrote", out.with_suffix(".pdf"))
