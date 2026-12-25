# Bank Queuing Simulation

A Python rebuild of the bank simulation in N. Madadi et al., *Modeling and Simulation of a Bank Queuing System*,
IEEE CIMSim 2013 ([doi 10.1109/CIMSim.2013.41](https://doi.org/10.1109/CIMSim.2013.41)).
Mini-project for Performance Evaluation, Alamein International University. Team: Ahmed, Abdallah, Farah, Moaaz.

**[Open the live page](https://ahmedislamfarouk.github.io/bank-queue-simulation/)**: scroll (or press →) through one simulated day in 3D, change the bank and watch the line react, then run your
own bank in the simulator at the end. Nothing to install.

[![The 3D story: the same minute in today's bank and with a third counter](docs/story.png)](https://ahmedislamfarouk.github.io/bank-queue-simulation/)

![One simulated day: the current bank (grey) and alternative IV (blue) get the same 142 customers](docs/demo.gif)

*One simulated day. Both banks get the same 142 customers. Left: today's bank with 2 tellers. Right: the paper's
choice, a third teller and no information table.*
[Full demo video with explanations (84 s)](docs/demo.mp4)

## The app: inputs, run, outputs

![The app during a run](docs/app.png)

The simulator [alone in a page](https://ahmedislamfarouk.github.io/bank-queue-simulation/app/) (the first load takes up to a minute,
because Python runs inside your browser), or on your own computer:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Set the counters, the table, the customers and the breakdowns on the left. Then watch one day, run up to 300 days (means with 95%
intervals and a paired t-test against today's bank), or compare all the setups. It runs `bank_sim.py`, the same simulator as the report.

**Short on time?** [`Findings_Summary.pdf`](Findings_Summary.pdf) gives the findings in two pages.

## What we did

1. **Rebuilt the bank** as a discrete-event simulation in plain Python (`bank_sim.py`, standard library only).
2. **Verified the simulator** against the exact M/M/m (Erlang-C) formula: 5 of 5 cases inside the 95% interval.
   Then **built the bank a second time with SimPy**, sharing only the input data, and got the same waits for all six setups.
3. **Validated it against the paper**: the current bank waits 40.6 ± 5.1 min, the paper reports 39.47. Little's law on
   the paper's own tables gives 141 customers a day; ours has 140.
4. **Re-ran the paper's four alternatives** over 100 simulated days each, with 95% confidence intervals
   (the paper used 5 days and no intervals).
5. **Went past the paper**: how many days are enough, what happens with 10-20% more customers, and staff hours
   against customer waiting hours.

## Results

| Alternative | Change | Mean wait, ours (100 days) | Paper (5 days) |
|---|---|---|---|
| Current | 2 counters and the information table | **40.6 ± 5.1 min** | 39.47 |
| I | tellers trained, 6.2 and 6.5 min | 25.9 ± 3.5 | 26.36 |
| II | add counter 1 | 4.3 ± 0.7 | 9.07 |
| III.a | add counter 1, remove the table | 5.2 ± 0.9 | 9.89 |
| III.b | as III.a, counter 1 only until 13:00 | 19.4 ± 2.8 | 32.07 |
| IV | as III.a, every counter to 17:00 | **5.2 ± 0.9** | 10.88 |

![Mean wait per alternative, paper and ours](docs/figs/waits.png)

- The current bank and alternative I match the paper.
- With a third counter our waits are about half the paper's. We tested two explanations:
  - **Bad luck:** we repeated the paper's 5-day experiment 600 times. Only 0.7% of the runs reach its 9.07 min for II, so luck is ruled out.
  - **A slow new teller:** the paper does not give the new counter's speed. At 11 to 12 min per customer our waits fit the
    paper's in II, III.a and IV, but III.b gives 24 min against 32. So this explains a part of the gap, not all of it.
- III.a and IV serve customers identically in our reading of the paper. Only the staff hours differ.
- A third counter and no table, the paper's recommendation, still holds with 20% more customers: 12 min, against 85 min
  for today's bank.

## Checks and extra experiments

![Our simulator against the independent SimPy model](docs/figs/crosscheck.png)

**Second implementation.** `bank_simpy.py` builds the same bank with SimPy: every teller and customer stream is a
process and the line is a priority store. It shares only the input data with `bank_sim.py` and uses other random numbers. Over
100 days the intervals overlap for all six setups. Over 3000 days the gap is under half a minute and inside its own 95%
interval every time (`crosscheck.py`).


| | |
|---|---|
| ![Chi-squared test of the arrival data](docs/figs/chi2.png) | ![Simulation against the Erlang-C formula](docs/figs/verification.png) |
| **Input data.** Chi-squared 10.96 < 12.59, p = 0.09, so exponential arrivals are not rejected (paper: 10.958). | **Verification.** The simulator agrees with the exact M/M/m formula in all 5 test cases. |
| ![Line length over the day](docs/figs/profile.png) | ![Confidence interval against number of days](docs/figs/reps.png) |
| **The line over the day.** Types 1 and 2 alone bring 99% of the work 2 counters can do, so the line grows until the ticket machine stops at 16:30. | **How many days.** 5 days give ± 16.7 min. 100 days give ± 5.1 min. |
| ![Waits over 15 and 30 minutes](docs/figs/tail.png) | ![Mean wait with more customers](docs/figs/growth.png) |
| **Long waits.** Share of customers who wait over 15 and 30 minutes. | **More customers.** Arrival rates × 1.1 and × 1.2. |
| ![Staff hours against customer waiting hours](docs/figs/cost.png) | |
| **Cost.** IV adds about 3 staff hours a day and saves about 79 customer hours of waiting. | |

## Statistical analysis of the results

The professor asked us to analyse the simulation output with the course's statistical tools (lecture 9).
[`stats_tests.py`](stats_tests.py) does this and writes [`stats.json`](stats.json). One observation is one simulated
day: 100 days per alternative.

- **Scatter diagrams and r₁.** Successive customers are strongly correlated (r₁ = 0.83), but
  successive days are not (r₁ = 0.05, bound ±0.20). So a day is the unit of observation.
- **Histogram and CLT.** The 100 daily means are skewed. Their mean is still close to normal, so the t interval
  holds.
- **Time series plot, histograms, numerical summaries and box plots** of every alternative.
- **Six performance metrics** (mean and longest wait, share over 15 minutes, line length, busy counters, closing time): mean with
  95% confidence interval, standard deviation, box plots, and a paired t-test each. The app shows the same for any bank you set up.
- **χ² test** on the input data: 10.96 < 12.59, p = 0.09, H₀ kept.
- **t-test against the paper**, counting the noise of its 5 runs too.
  - Current bank p = 0.92 and training p = 0.95: they agree.
  - II, III.a and IV differ (p ≤ 0.03), III.b is borderline (p = 0.050).
- **Two-sample t-test against the SimPy model.** H₀ is kept for all six setups; over 3000 days every gap is under half
  a minute.
- **Paired t-tests between alternatives** (common random numbers).
  - Current bank to IV: 35 min less, p < 0.001. Training, a third counter and the full-day shift each matter (p < 0.001).
  - Keeping the table (II against III.a) is close at 100 days (p = 0.018). Over 3000 days it saves 0.73 ± 0.12 min: real
    but small, and it costs 2.6 more staff hours a day.

![Box plots of the daily waits](docs/figs/boxes.png)
![The paper's 5-day experiment repeated 600 times](docs/figs/five_runs.png)

## Slides

33 slides plus 12 backup: what the paper did and what we did, step by step, the system with its inputs, a video of it running
and its outputs, and mostly graphs of the results. The code is in the backup slides.

![All slides](docs/slides.png)

## Files

| File | What it is |
|---|---|
| [`presentation/Bank_Simulation.pdf`](presentation/Bank_Simulation.pdf) / [`.pptx`](presentation/Bank_Simulation.pptx) | the talk, 33 slides + 13 backup, editable charts |
| [`presentation/speaker_guide.pdf`](presentation/speaker_guide.pdf) | each slide with who presents it, what to say and likely questions |
| [`presentation/script.md`](presentation/script.md) | the spoken text only |
| [`Findings_Summary.pdf`](Findings_Summary.pdf) | the findings on two pages, built by `make_summary.py` |
| [`app.py`](app.py) | the Streamlit app; `make_web_app.py` builds its web version in `docs/app/` and the data of the 3D story |
| [`docs/index.html`](docs/index.html), [`docs/story/`](docs/story) | the 3D story (three.js); every figure in it is one customer of `bank_sim.py` |
| [`Bank_Report.pdf`](Bank_Report.pdf) | the report, 14 pages |
| [`Bank_Queue_Simulation.ipynb`](Bank_Queue_Simulation.ipynb) | the notebook: the code explained step by step, with every output |
| [`bank_sim.py`](bank_sim.py) | the simulator |
| [`run_experiments.py`](run_experiments.py) | every experiment, writes [`results.json`](results.json) |
| [`bank_simpy.py`](bank_simpy.py), [`crosscheck.py`](crosscheck.py) | the independent SimPy model and the comparison, writes [`crosscheck.json`](crosscheck.json) |
| [`stats_tests.py`](stats_tests.py) | the statistical analysis (lecture 9), writes [`stats.json`](stats.json) |
| [`demo.py`](demo.py) | the live demo |
| [`docs/light/`](docs/light/index.html), [`docs/sim.js`](docs/sim.js) | a light JavaScript version that opens at once; `node docs/test_sim.cjs` checks it against Python over 3000 days |
| `figs.py`, `make_nb.py`, `make_report.py`, `presentation/*.py` | build the figures, notebook, report and slides from the JSON files |

Talk split, about 17 minutes plus a minute of live app: Farah slides 1-10 (the paper, what we did, the model and its data),
Abdallah 11-15 (the simulator and the app), Moaaz 16-22 (how we checked it, today's bank), Ahmed 23-35 (the designs compared with box plots,
confidence intervals and hypothesis tests).

## Run it

```bash
python3 run_experiments.py     # all experiments, writes results.json
python3 demo.py                # live demo window, space pauses, --plain skips the explanations
python3 demo.py --b II --seed 6   # any two alternatives, any day
pip install simpy && python3 crosscheck.py   # the SimPy cross-check
```

The simulator needs only Python 3. Figures and the demo need matplotlib, the notebook needs Jupyter and the report
needs LaTeX. Full rebuild:
`python3 run_experiments.py && python3 stats_tests.py && python3 crosscheck.py && python3 figs.py && python3 make_nb.py && python3 make_report.py`.
The slide builders in `presentation/` also need our course slide helpers, which are not in this repo. To change a
slide, edit the `.pptx`.

## Choices the paper leaves open

These are ours, not the paper's. They are the first things to question.

- **New counter speed**: 6.92 min per customer, the mean of counters 2 and 3.
- **Alternative IV after 17:00**: counter 3 stays until the last customer is served.
- **Breakdowns**: counter 2 fails about every 180 min (exponential), the repair takes 12 min, and a busy teller
  finishes the current customer first.
- **Same customers in every alternative** (common random numbers), so differences between alternatives are not luck.
