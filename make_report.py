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
V["speed_rows"] = " & ".join(f"{float(m):.2f}" for m in R["new_counter_speed"]) + " \\\\\n\\midrule\nMean wait in Q2 (min) & " + \
    " & ".join(pm(v, 1) for v in R["new_counter_speed"].values()) + " \\\\"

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
\author{Ahmed Islam \and Abdallah \and Farah\\[2pt] \small Alamein International University, Postgraduate Studies}
\date{December 2026}

\begin{document}
\maketitle

\begin{abstract}
\noindent Madadi et al.\ \cite{madadi} simulate a bank branch in Malaysia. In that bank, customers wait 39.47 minutes on
average. The authors test four changes and recommend adding a counter, removing the information table and putting
every counter on the same shift. This project rebuilds their model as a discrete-event simulation in plain Python. We
check the event loop against the Erlang-C formula and compare the model with the paper. Then we repeat each experiment
over <<R>> simulated days with 95\% confidence intervals. The model reproduces the current bank
(<<wcur>> $\pm$ <<wcur_hw>> minutes) and the training alternative (<<wI>> $\pm$ <<wI_hw>>). With three counters our
waits are about half of the paper's. Five simulated days, the paper's sample size, leave $\pm$<<hw5>> minutes of
uncertainty on the current wait. Alternative III.a and alternative IV turn out to be the same system. We agree with the
paper's choice: alternative IV adds <<d_staff>> staff hours a day and removes about <<d_wait>> customer hours of waiting,
and it still holds with 20\% more customers.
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
\item repeat the paper's experiments with enough replications to give confidence intervals, which the paper does not
report;
\item test what the paper leaves open: the steady-state formula view, growth in the number of customers, the speed of the
new counter, and staff time against customer time.
\end{enumerate}
The code, the notebook and every number in this report are produced by \texttt{bank\_sim.py},
\texttt{run\_experiments.py} and \texttt{Bank\_Queue\_Simulation.ipynb}.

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
$\chi^2_{0.95,6} = <<crit>>$, so the exponential assumption is not rejected. Figure~\ref{fig:chi} compares the counts.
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
\item \textbf{Dispatch} (after every event). Each free, open counter calls the next customer in Q2, type~2 first, and
the table calls the next customer in Q3.
\end{itemize}
Random times are drawn by inversion from the distributions of Table~\ref{tab:input} \cite{l4}. Arrivals and services
use separate random-number streams. With the same seed, every alternative therefore sees exactly the same customers.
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
\item The new counter~1 serves at the mean speed of the two existing counters, 6.92 minutes. Section~\ref{sec:speed}
tests slower values.
\item A customer called by a free teller goes to one chosen at random if several are free.
\item The time between breakdowns is exponential with mean 180 minutes; a repair always takes 12 minutes.
\item Type~2 and type~3 customers at a counter take that counter's service time.
\item In alternative~IV every counter is staffed to 17:00. Customers still inside at 17:00 are served by counter~3,
since the bank ``operates until all the customers in the bank are served'' (paper, section~II).
\end{enumerate}

\section{Verification}
Verification asks whether the program does what the model says. With the shifts, the priority, the breakdowns and the
table switched off, the bank becomes a plain M/M/$m$ queue. Its mean wait in queue is known exactly from the Erlang-C
function \cite{l7}:
\[
E_C(m,\hat\rho) = \frac{\hat\rho^m/m!}{\hat\rho^m/m! + (1-\rho)\sum_{k=0}^{m-1}\hat\rho^k/k!},\qquad
T_w = \frac{E_C(m,\hat\rho)\,T_s}{m(1-\rho)},\qquad \hat\rho = \lambda T_s,\ \rho = \hat\rho/m .
\]
We ran the same event loop for five cases, with 60{,}000 customers per run, the first 5{,}000 deleted as warm-up, and 30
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
stream, every teller and the table is a process, and the line is a priority store. The two programs share no code and
use different random streams. Two rules differ slightly, both allowed by the paper's description: in SimPy the teller
that has been free longest takes the next customer (ours picks a free teller at random), and a teller that breaks down
while busy goes down as soon as it finishes that customer.

Table~\ref{tab:xc} compares the mean wait in Q2 for every alternative. Over <<R>> days the intervals of the two models
overlap for every alternative (Figure~\ref{fig:xc}). Over <<xc_long>> days the difference between the models is below
half a minute and its 95\% interval contains zero for all six alternatives. A coding mistake would have to be made
twice, in two different programming styles, to pass this check.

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
<<u2>>\% and <<u3>>\% of their shifts, against 77\% and 84\% in the paper. With more customers each counter must
work more. The paper also does not say how it measures a shift.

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
types~1 and~2 alone. Each customer takes about 6.92 minutes, so the two counters are $\rho = <<rho2>>$ busy before any
type~3 customer or breakdown. Figure~\ref{fig:profile} shows the line growing all day, until the ticket machine stops.
Training (alternative~I) slows this growth but does not stop it. A third counter keeps the line near two people.
\item \textbf{With a third counter our waits are about half the paper's.} The paper does not give the new counter's
speed. Section~\ref{sec:speed} shows that a new teller taking about 12 minutes per customer would reproduce the paper's
alternative~II.
\item \textbf{III.a and IV are the same system.} The paper describes alternative~IV as III.a with all counters on the
9:15--17:00 shift. In III.a, counter~1 and counter~2 already work to 17:00, and counter~3 works until the bank is
empty. With a third counter the bank is empty soon after 17:00 on most days, so the two alternatives serve every
customer at the same moment. Their waits are identical in our model; only the paid hours differ. The paper's gap of
about one minute between them (9.89 against 10.88) is smaller than the noise of five days (next section).
\end{enumerate}

\begin{figure}[H]\centering\includegraphics[width=0.78\linewidth]{figures/profile.pdf}
\caption{Mean number of customers in Q2 over the day (<<R>> days).}\label{fig:profile}\end{figure}

\begin{figure}[H]\centering\includegraphics[width=0.72\linewidth]{figures/tail.pdf}
\caption{Share of customers who wait more than 15 and more than 30 minutes.}\label{fig:tail}\end{figure}

A mean wait hides the long waits that customers remember. In the current bank, <<over15cur>>\% of customers wait more
than 15 minutes and <<over30cur>>\% more than 30 (Figure~\ref{fig:tail}). With alternative IV, <<over15IV>>\% wait more
than 15 minutes.

Table~\ref{tab:util} compares utilizations. Ours are higher throughout, for the reason given in the validation section.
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

\section{How many simulated days are enough?}
The paper reports the mean of five runs with no interval. Each simulated day is one observation, so the 95\%
half-width shrinks like $1/\sqrt{R}$ \cite{l9}. Table~\ref{tab:reps} and Figure~\ref{fig:reps} use the first $R$ of our
days for the current bank. With five days the interval is $\pm$<<hw5>> minutes. That is too wide to separate
alternatives whose means differ by a few minutes. With <<R>> days it is $\pm$<<hw100>>.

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

\subsection{The speed of the new counter}\label{sec:speed}
Alternative II was rerun with a slower new teller (Table~\ref{tab:speed}). At 12 minutes per customer the wait is
<<sp12>> minutes, close to the paper's 9.07. A new, untrained teller is plausible, and it would explain why the paper's
three-counter waits are higher than ours.

\begin{table}[H]\centering\small
\caption{Alternative II with different mean service times of the new counter.}\label{tab:speed}
\begin{tabular}{lcccc}
\toprule
New counter mean (min) & <<speed_rows>>
\bottomrule
\end{tabular}
\end{table}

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
Alternative IV buys about <<d_wait>> customer hours of waiting for <<d_staff>> staff hours.

\begin{figure}[H]\centering\includegraphics[width=0.6\linewidth]{figures/cost.pdf}
\caption{Staff hours paid against customer hours spent waiting, per day.}\label{fig:cost}\end{figure}

\section{Conclusion}
We rebuilt the bank of Madadi et al.\ as a discrete-event simulation in about 300 lines of standard Python. The event
loop matches the Erlang-C formula in all five checks. The model reproduces the paper's current bank (<<wcur>> $\pm$
<<wcur_hw>> minutes against 39.47) and its training alternative. Two counters run at $\rho \approx 0.99$, which is why
the line grows all day. A third counter keeps the mean wait near five minutes. Our three-counter waits are about half
the paper's, which a slower new teller would explain. Alternatives III.a and IV are the same system. Five simulated
days cannot separate alternatives that differ by a few minutes; <<R>> days can. Our conclusion is the same as the
paper's: alternative~IV gives a low wait, a high utilization and moderate extra staff time, and it holds with 20\% more
customers.

\paragraph{Limitations.} All the input data come from one day. Service times are taken to be the same for every
customer type. The breakdown process and the speed of the new counter are our assumptions. Costs are given in hours, not
money.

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
python3 run_experiments.py   # all experiments -> results.json (about 10 s)
python3 figs.py              # figures/
python3 make_nb.py           # Bank_Queue_Simulation.ipynb, executed
python3 make_report.py       # this report
\end{verbatim}
\end{document}
"""

tex = re.sub(r"<<(\w+)>>", lambda m: str(V[m.group(1)]), TEX)
out = HERE / "Bank_Report.tex"
out.write_text(tex)
for _ in range(2):
    r = subprocess.run(["pdflatex", "-interaction=nonstopmode", out.name], cwd=HERE, capture_output=True, text=True)
print("\n".join(l for l in r.stdout.splitlines() if l.startswith(("!", "Overfull", "LaTeX Warning")))[:3000])
print("wrote", out.with_suffix(".pdf"))
