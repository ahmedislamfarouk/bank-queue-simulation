# Bank Queuing Simulation

A Python rebuild of the bank simulation in N. Madadi et al., *Modeling and Simulation of a Bank Queuing System*,
IEEE CIMSim 2013 ([doi 10.1109/CIMSim.2013.41](https://doi.org/10.1109/CIMSim.2013.41)).
Mini-project for Performance Evaluation, Alamein International University. Team: Ahmed, Abdallah, Farah.

**[Try it in your browser](https://ahmedislamfarouk.github.io/bank-queue-simulation/)**: change the tellers, the
customers and the breakdowns, then watch a day or run 100 days. Nothing to install.

![One simulated day: the current bank (grey) and alternative IV (blue) get the same 142 customers](docs/demo.gif)

*One simulated day. Both banks get the same 142 customers. Left: today's bank with 2 tellers. Right: the paper's
choice, a third teller and no information table.*
[Full demo video with explanations (84 s)](docs/demo.mp4)

## What we did

1. **Rebuilt the bank** as a discrete-event simulation in plain Python (`bank_sim.py`, standard library only).
2. **Verified the engine** against the exact M/M/m (Erlang-C) formula: 5 of 5 cases inside the 95% interval.
   Then **built the bank a second time with SimPy**, sharing no code, and got the same waits for all six setups.
3. **Validated it against the paper**: the current bank waits 40.9 ± 5.1 min, the paper reports 39.47.
4. **Re-ran the paper's four alternatives** over 100 simulated days each, with 95% confidence intervals
   (the paper used 5 days and no intervals).
5. **Went past the paper**: how many days are enough, what happens with 10-20% more customers, and staff hours
   against customer waiting hours.

## Results

| Alternative | Change | Mean wait, ours (100 days) | Paper (5 days) |
|---|---|---|---|
| Current | 2 counters and the information table | **40.9 ± 5.1 min** | 39.47 |
| I | tellers trained, 6.2 and 6.5 min | 25.6 ± 3.5 | 26.36 |
| II | add counter 1 | 4.4 ± 0.7 | 9.07 |
| III.a | add counter 1, remove the table | 5.1 ± 0.9 | 9.89 |
| III.b | as III.a, counter 1 only until 13:00 | 19.9 ± 2.9 | 32.07 |
| IV | as III.a, every counter to 17:00 | **5.1 ± 0.9** | 10.88 |

![Mean wait per alternative, paper and ours](figures/waits.png)

- The current bank and alternative I match the paper.
- With a third counter our waits are about half the paper's. The paper never gives the new teller's speed.
  We use 6.92 min, the mean of the two existing counters. A teller at about 12 min per customer reproduces the
  paper's 9 min.
- III.a and IV are the same system for the customers. Only the staff hours differ.
- IV, the paper's recommendation, still holds with 20% more customers: 12 min, against 86 min for today's bank.

## Checks and extra experiments

![Our simulator against the independent SimPy model](figures/crosscheck.png)

**Second implementation.** `bank_simpy.py` builds the same bank with SimPy: every teller and customer stream is a
process and the line is a priority store. It shares no code with `bank_sim.py` and uses other random numbers. Over
100 days the intervals overlap for all six setups. Over 3000 days the gap is under half a minute and inside its own 95%
interval every time (`crosscheck.py`).


| | |
|---|---|
| ![Chi-squared test of the arrival data](figures/chi2.png) | ![Simulation against the Erlang-C formula](figures/verification.png) |
| **Input data.** Chi-squared 10.96 < 12.59, so the gaps between arrivals are exponential (paper: 10.958). | **Verification.** The engine agrees with the exact M/M/m formula in all 5 test cases. |
| ![Line length over the day](figures/profile.png) | ![Confidence interval against number of days](figures/reps.png) |
| **The line over the day.** With 2 counters at 99% load the line grows until the ticket machine stops at 16:30. | **How many days.** 5 days give ± 16.7 min. 100 days give ± 5.1 min. |
| ![Waits over 15 and 30 minutes](figures/tail.png) | ![Mean wait with more customers](figures/growth.png) |
| **Long waits.** Share of customers who wait over 15 and 30 minutes. | **More customers.** Arrival rates × 1.1 and × 1.2. |
| ![Staff hours against customer waiting hours](figures/cost.png) | |
| **Cost.** IV adds about 3 staff hours a day and saves about 79 customer hours of waiting. | |

## Statistical analysis of the results

The professor asked us to analyse the simulation output with the course's statistical tools (lecture 9).
[`stats_tests.py`](stats_tests.py) does this and writes [`stats.json`](stats.json). One observation is one simulated
day: 100 days per alternative.

- **Scatter diagrams and r₁.** Successive customers are strongly correlated (r₁ = 0.83), but
  successive days are not (r₁ = 0.06, bound ±0.20). So a day is the unit of observation.
- **Histogram and CLT.** The 100 daily means are skewed. Their mean is still close to normal, so the t interval
  holds.
- **Time series plot, histograms, numerical summaries and box plots** of every alternative.
- **χ² test** on the input data: 10.96 < 12.59, so the arrivals are exponential.
- **One-sample t-test against the paper.**
  - Current bank: t = 0.54, p = 0.59, match.
  - Every three-counter setup is rejected: our new teller is faster than the paper's.
- **Two-sample t-test against the SimPy model.** H₀ is kept for all six setups.
- **Paired t-tests between alternatives** (common random numbers).
  - Training, a third counter and the longer shift each cut the wait (p < 0.001).
  - II and III.a are not significantly different (p = 0.053), and III.a and IV are identical.
  - So cost decides, and IV wins.

## Slides

31 slides plus 7 backup. Mostly graphs of the results, the paper's own figures, and 4 short code slides in an
editor-style panel with the real line numbers.

![All slides](docs/slides.png)

## Files

| File | What it is |
|---|---|
| [`presentation/Bank_Simulation.pdf`](presentation/Bank_Simulation.pdf) / [`.pptx`](presentation/Bank_Simulation.pptx) | the talk, 31 slides + 7 backup, editable charts |
| [`presentation/speaker_guide.pdf`](presentation/speaker_guide.pdf) | each slide with who presents it, what to say and likely questions |
| [`presentation/script.md`](presentation/script.md) | the spoken text only |
| [`Bank_Report.pdf`](Bank_Report.pdf) | the report, 11 pages |
| [`Bank_Queue_Simulation.ipynb`](Bank_Queue_Simulation.ipynb) | the notebook: the code explained step by step, with every output |
| [`bank_sim.py`](bank_sim.py) | the simulator |
| [`run_experiments.py`](run_experiments.py) | every experiment, writes [`results.json`](results.json) |
| [`bank_simpy.py`](bank_simpy.py), [`crosscheck.py`](crosscheck.py) | the independent SimPy model and the comparison, writes [`crosscheck.json`](crosscheck.json) |
| [`stats_tests.py`](stats_tests.py) | the statistical analysis (lecture 9), writes [`stats.json`](stats.json) |
| [`demo.py`](demo.py) | the live demo |
| [`docs/index.html`](docs/index.html), [`docs/sim.js`](docs/sim.js) | the browser version; `node docs/test_sim.cjs` checks it against Python over 3000 days |
| `figs.py`, `make_nb.py`, `make_report.py`, `presentation/*.py` | build the figures, notebook, report and slides from the JSON files |

Talk split, about 13 minutes: Farah slides 1-8 (the paper and its data), Abdallah 9-18 (the simulator, its code
and the checks), Ahmed 19-31 (the results in graphs and hypothesis tests).

## Run it

```bash
python3 run_experiments.py     # all experiments, about 10 s, writes results.json
python3 demo.py                # live demo window, space pauses, --plain skips the explanations
python3 demo.py --b II --seed 6   # any two alternatives, any day
pip install simpy && python3 crosscheck.py   # the SimPy cross-check, about 1 min
```

The simulator needs only Python 3. Figures and the demo need matplotlib, the notebook needs Jupyter and the report
needs LaTeX. Full rebuild:
`python3 run_experiments.py && python3 stats_tests.py && python3 crosscheck.py && python3 figs.py && python3 make_nb.py && python3 make_report.py`.
The slide builders in `presentation/` also need our course slide helpers, which are not in this repo. To change a
slide, edit the `.pptx`.

## Choices the paper leaves open

These are ours, not the paper's. They are the first things to question.

- **New counter speed**: 6.92 min per customer, the mean of counters 2 and 3.
- **Breakdowns**: counter 2 fails about every 180 min (exponential), the repair takes 12 min, and a busy teller
  finishes the current customer first.
- **Same customers in every alternative** (common random numbers), so differences between alternatives are not luck.
