"""Writes Bank_Queue_Simulation.ipynb: the whole simulator (the exact code of bank_sim.py, cell by cell, with the
explanation between) and every experiment of the report, then runs it so the outputs are saved.

    python3 make_nb.py
"""
import json
import subprocess
from pathlib import Path

import nbformat as nbf

HERE = Path(__file__).resolve().parent
SRC = (HERE / "bank_sim.py").read_text()
RES, ST = (json.loads((HERE / f).read_text()) for f in ("results.json", "stats.json"))
CO = RES["cost"]


def W(k):
    return "{:.1f} ± {:.1f}".format(*RES["scenarios"][k]["wait_Q2"])


md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell


def part(start, end=None):
    """The source of bank_sim.py from the line that starts with `start` up to the one that starts with `end`."""
    lines = SRC.splitlines()
    i = next(k for k, l in enumerate(lines) if l.startswith(start))
    j = next((k for k, l in enumerate(lines) if k > i and end and l.startswith(end)), len(lines))
    return "\n".join(lines[i:j]).rstrip()


c = [
    md("# Modelling and Simulation of a Bank Queuing System: our replication\n"
       "**Performance Evaluation mini-project · Ahmed · Abdallah · Farah · Moaaz · AIU 2026**\n\n"
       "We rebuild the bank of Madadi et al. (2013, IEEE CIMSim) as a discrete-event simulation in plain Python, "
       "check it, and use it to compare the paper's four alternatives with 100 simulated days each and 95% confidence "
       "intervals. Only the Python standard library is used for the simulation; matplotlib draws the plots.\n\n"
       "Clock: minutes after 9:15 (t = 0 is 9:15, t = 435 is 16:30 when the ticket machine stops, t = 465 is 17:00)."),
    code("import heapq, math, random, statistics\n"
         "import matplotlib.pyplot as plt\n"
         "plt.rcParams.update({'figure.dpi': 110, 'savefig.transparent': True, 'figure.facecolor': 'none', 'axes.facecolor': 'none', 'axes.spines.top': False, 'axes.spines.right': False})\n"
         "ACC, GREY, DARK = '#4A6380', '#BDBDBD', '#8C8C8C'\n\n" + part("T_STOP", "class Counter")),
    md("## 1. The model\n"
       "| What | Paper value | Distribution |\n|---|---|---|\n"
       "| Type 1 arrivals (deposit, Western Union, account opening) | mean 3.89 min | exponential |\n"
       "| Type 2 arrivals (prime account, served first) | 34 ± 5 min | uniform |\n"
       "| Type 3 arrivals (information) | mean 29.62 min | exponential |\n"
       "| Counter 2 service | mean 6.7 min, open to 17:00, breaks 12 min about every 180 min | exponential |\n"
       "| Counter 3 service | mean 7.14 min, open until the bank is empty | exponential |\n"
       "| Service table | 10 ± 0.5 min, open 9:15–12:15 | uniform |\n\n"
       "A type 3 customer goes to the table (Q3) while it is open, otherwise to the counters (Q2) like type 1. "
       "Type 2 customers jump the Q2 line but never interrupt a service. A counter keeps three states: busy, down "
       "(broken), closed."),
    code(part("class Counter", "# ---- the scenarios")),
    md("### The current bank and the paper's four alternatives\n"
       "The paper does not give the new counter's service time; we use the mean of the two measured counters, 6.92 min "
       "(and test slower values in section 7)."),
    code(part("# ---- the scenarios", "def simulate")),
    md("### One working day\n"
       "The event list is a heap of (time, event). Events: an arrival, a departure from a counter or the table, a "
       "breakdown, a repair, a counter closing. After every event, each free counter takes the next customer (type 2 "
       "first). Arrivals and services use two separate random streams, so with the same seed every alternative sees "
       "**the same customers** (common random numbers)."),
    code(part("def simulate", "def ci")),
    md("### Many days and a 95% confidence interval\n"
       "Each day starts empty and ends empty, like the real bank, so this is a *terminating* simulation: no warm-up is "
       "needed. One day = one observation; R independent days give mean ± t·s/√R."),
    code(part("def ci", "# ---- verification")),
    md("## 2. Input data: the chi-squared test of the paper's Table I\n"
       "H0: type 1 inter-arrival times are exponential with mean 3.89 min. Expected count of a class = n · P(class)."),
    code(part("# ---- chi-squared") + "\n\n"
         "rows, chi, n = chi_squared()\n"
         "print(f\"{'class':>6} {'P':>7} {'expected':>9} {'observed':>9} {'chi2':>7}\")\n"
         "for r in rows:\n"
         "    print(f\"{r['cls']:>6} {r['p']:7.3f} {r['expected']:9.3f} {r['observed']:9d} {r['chi']:7.3f}\")\n"
         "print(f'n = {n},  chi2 = {chi:.3f},  d.f. = 8 classes - 1 - 1 estimated parameter = 6,  critical (5%) = 12.592')\n"
         "print('keep H0' if chi < 12.592 else 'reject H0', '(paper: 10.958)')"),
    md("## 3. Verification: the simulator against the exact formula\n"
       "Switch off everything special (shifts, priority, breakdowns, the table) and the bank is a plain M/M/m queue, "
       "for which the Erlang-C formula gives the mean wait exactly. 30 long runs per case, first 5,000 customers "
       "deleted (warm-up). `mmm_check` runs `simulate` itself, not a separate program."),
    code(part("# ---- verification", "# ---- chi-squared") + "\n\n"
         "print(' m   lam    Ts   rho    simulated (95% CI)    Erlang-C')\n"
         "for m, lam, Ts in ((1, 0.10, 7.0), (2, 0.20, 7.0), (2, 0.26, 7.0), (3, 0.286, 6.92), (3, 0.38, 6.92)):\n"
         "    mean, hw = ci([mmm_check(m, lam, Ts, seed) for seed in range(1, 31)])\n"
         "    th = mmm_wait(m, lam, Ts)\n"
         "    print(f'{m:2d} {lam:5.3f} {Ts:5.2f} {lam*Ts/m:5.2f}   {mean:7.3f} ± {hw:5.3f}      {th:7.3f}   '\n"
         "          f\"{'inside' if abs(mean-th) <= hw else 'OUTSIDE'}\")"),
    md("## 4. Validation: the current bank against the paper\n"
       "Paper: 129 simulated customers a day (real bank: 134 over 5 days), wait in Q2 39.47 min, Q2 length 8.75."),
    code("R = 100\n"
         "res = {k: replicate(k, R=R) for k in SCENARIOS}\n"
         "cur = res['Current']\n"
         "for key, label, paper in (('customers', 'customers per day', 129), ('wait_Q2', 'mean wait in Q2 (min)', 39.47),\n"
         "                          ('len_Q2', 'mean Q2 length', 8.75), ('wait_Q3', 'mean wait in Q3 (min)', 3.03),\n"
         "                          ('end', 'last customer leaves (min after 9:15)', 600)):\n"
         "    m, h = cur[key]\n"
         "    print(f'{label:40s} {m:8.2f} ± {h:5.2f}   paper {paper}')"),
    md("## 5. The alternatives\n"
       "Same 100 days (same customers) for every alternative."),
    code("PAPER = {'Current': 39.47, 'I': 26.36, 'II': 9.07, 'IIIa': 9.89, 'IIIb': 32.07, 'IV': 10.88}\n"
         "print(f\"{'alternative':38s} {'wait Q2 (95% CI)':>18} {'paper':>6} {'> 15 min':>9} {'staff h':>8}\")\n"
         "for k, r in res.items():\n"
         "    m, h = r['wait_Q2']\n"
         "    print(f\"{SCENARIOS[k]['name']:38s} {m:9.2f} ± {h:5.2f} {PAPER[k]:6.2f} {100*r['over15'][0]:8.0f}% \"\n"
         "          f\"{r['teller_min'][0]/60:8.1f}\")\n"
         "print()\n"
         "for k, r in res.items():\n"
         "    print(SCENARIOS[k]['name'], {n[5:]: round(100*v[0], 1) for n, v in r.items() if n.startswith('busy')})"),
    code("fig, ax = plt.subplots(figsize=(8, 3.6))\n"
         "keys = list(res)\n"
         "ax.bar([i-0.2 for i in range(6)], [PAPER[k] for k in keys], 0.4, color=GREY, label='paper (5 days)')\n"
         "ax.bar([i+0.2 for i in range(6)], [res[k]['wait_Q2'][0] for k in keys], 0.4, color=ACC,\n"
         "       yerr=[res[k]['wait_Q2'][1] for k in keys], capsize=3, label='ours (100 days, 95% CI)')\n"
         "ax.set_xticks(range(6), keys); ax.set_xlabel('Bank setup'); ax.set_ylabel('Mean wait in Q2 (min)'); ax.legend(); plt.show()"),
    md("### The queue over the day\n"
       "Types 1 and 2 alone bring 99% of the work two counters can do, so the line grows all day until the ticket machine stops at "
       "16:30. A third counter (IV) keeps it near two people."),
    code("fig, ax = plt.subplots(figsize=(8, 3.4))\n"
         "t = [15*j for j in range(len(cur['profile']))]\n"
         "for k, col in (('Current', DARK), ('I', GREY), ('IIIb', GREY), ('IV', ACC)):\n"
         "    ax.plot(t, res[k]['profile'], color=col, lw=2, ls='-' if k in ('Current', 'IV') else '--', label=k)\n"
         "ax.axvline(435, color='k', lw=0.8, ls=':'); ax.axvline(465, color='k', lw=0.8, ls=':')\n"
         "ax.set_xticks(range(0, 601, 60), [f'{9+(15+m)//60}:{(15+m)%60:02d}' for m in range(0, 601, 60)])\n"
         "ax.set_xlabel('Time of day (h:min)'); ax.set_ylabel('Customers waiting in Q2'); ax.legend(); plt.show()"),
    md("## 6. How many days are enough?\n"
       "The paper ran 5 days. The 95% half-width of the current wait with the first R of our days:"),
    code("days = [simulate(SCENARIOS['Current'], s)['wait_Q2'] for s in range(1, 101)]\n"
         "TT = {5: 2.7764, 10: 2.2622, 20: 2.0930, 30: 2.0452, 50: 2.0096, 100: 1.9842}\n"
         "for k in (5, 10, 20, 30, 50, 100):\n"
         "    m, s = statistics.fmean(days[:k]), statistics.stdev(days[:k])\n"
         "    print(f'R = {k:3d}:  {m:6.2f} ± {TT[k]*s/k**0.5:5.2f} min')"),
    md("## 7. What the paper does not test\n"
       "**(a) The formula view.** With types 1 and 2 at the counters, λ = 1/3.89 + 1/34 per minute and Ts ≈ 6.92 min. "
       "The steady-state M/M/m wait shows why two counters are not enough, and why a one-day simulation is needed: "
       "at ρ ≈ 0.99 the queue never reaches steady state within a day."),
    code("lam = 1/3.89 + 1/34\n"
         "for m in (2, 3, 4):\n"
         "    print(f'M/M/{m}: rho = {lam*6.92/m:.3f},  steady-state mean wait = {mmm_wait(m, lam, 6.92):7.2f} min')"),
    md("**(b) More customers.** Arrival rates of every type +10% and +20%."),
    code("for k in ('Current', 'I', 'II', 'IIIb', 'IV'):\n"
         "    row = [replicate(k, R=R, arrival_scale=g)['wait_Q2'] for g in (1.0, 1.1, 1.2)]\n"
         "    print(f'{k:8s}', '   '.join(f'{m:6.2f} ± {h:4.2f}' for m, h in row))"),
    md("**(c) The new counter's speed.** The paper does not give it. Alternative II with a slower new teller. At 12 min the wait matches the paper. The same teller also fits III.a and IV but not III.b (`slow_teller` in `results.json`), and the paper's busy times cannot decide: 59.78% in II, 82.46% in IV for the same counter."),
    code("keep = SCENARIOS['II']['counters'][0]\n"
         "for mean in (6.92, 8.0, 10.0, 12.0):\n"
         "    SCENARIOS['II']['counters'][0] = ('Counter 1', mean, T_17, False)\n"
         "    r = replicate('II', R=R)\n    m, h = r['wait_Q2']\n"
         "    print(f\"new counter mean {mean:5.2f} min:  wait {m:5.2f} ± {h:4.2f} (paper 9.07),  busy {100*r['busy Counter 1'][0]:4.1f}% (paper 59.78%)\")\n"
         "SCENARIOS['II']['counters'][0] = keep"),
    md("**(d) Staff time against customer time.** Staff hours paid per day (each counter's shift, including the time "
       "counter 3 stays to clear the bank, plus the table's 3 hours) against customer hours spent waiting."),
    code("for k, r in res.items():\n"
         "    n_q2 = r['customers'][0] - r.get('served Table', (0, 0))[0]\n"
         "    print(f\"{k:8s} staff {r['teller_min'][0]/60:5.1f} h   customers waiting {r['wait_Q2'][0]*n_q2/60:5.1f} h\")"),
    md("## 8. Statistical tests\n"
       "The full analysis is in `stats_tests.py` (scatter diagrams, box plots, t-tests). The main one: a paired t-test on "
       "the daily differences, since day i has the same customers in every alternative. H0: equal mean waits."),
    code("def paired(a, b, R=100):\n"
         "    d = [simulate(SCENARIOS[a], s)['wait_Q2'] - simulate(SCENARIOS[b], s)['wait_Q2'] for s in range(1, R+1)]\n"
         "    m, sd = statistics.fmean(d), statistics.stdev(d)\n"
         "    t0 = m / (sd / R**0.5)\n"
         "    print(f'{a:8s} - {b:5s} R = {R:4d}  mean difference {m:7.2f}  t0 = {t0:7.2f}  '\n"
         "          f\"{'reject H0' if abs(t0) > (1.984 if R == 100 else 1.961) else 'keep H0'}\")\n"
         "for a, b in (('Current', 'I'), ('I', 'II'), ('II', 'IIIa'), ('IIIa', 'IIIb'), ('Current', 'IV')):\n"
         "    paired(a, b)\n"
         "paired('II', 'IIIa', R=3000)      # the close call, settled with more days"),
    md("## Conclusion\n"
       f"* The model reproduces the current bank (wait {W('Current')} min against 39.47) and alternative I ({W('I')} "
       "against 26.36).\n"
       "* With a third counter our waits are about half the paper's. Five unlucky runs do not explain it, a slow new teller explains "
       "II, III.a and IV but not III.b; the cause stays open.\n"
       f"* Removing the table costs only {-ST['long']['dbar']:.2f} min (3000 days) and saves staff hours.\n"
       "* III.a and IV serve customers identically in our reading; only the paid hours differ.\n"
       f"* Five days give ±{RES['reps'][0]['hw']:.0f} min on the current wait: too few to rank close alternatives.\n"
       f"* Alternative IV: about {CO['IV']['teller_h'] - CO['Current']['teller_h']:.0f} more staff hours a day, about "
       f"{CO['Current']['wait_h'] - CO['IV']['wait_h']:.0f} fewer customer hours of waiting, and it still holds at +20% "
       "customers. We support the paper's choice: a third counter and no table."),
]

nb = nbf.v4.new_notebook(cells=c, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3",
                                                           "language": "python"}})
out = HERE / "Bank_Queue_Simulation.ipynb"
nbf.write(nb, out)
subprocess.run(["jupyter", "nbconvert", "--to", "notebook", "--execute", "--inplace", str(out)], check=True)
subprocess.run(["jupyter", "nbconvert", "--to", "html", str(out)], check=True)
print("wrote", out)
