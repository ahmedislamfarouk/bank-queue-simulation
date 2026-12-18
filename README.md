# Mini-project: Bank Queuing Simulation (Madadi et al. 2013)

Our replication of N. Madadi et al., "Modeling and Simulation of a Bank Queuing System", IEEE CIMSim 2013,
doi [10.1109/CIMSim.2013.41](https://doi.org/10.1109/CIMSim.2013.41). The paper itself is not in this repo (IEEE copyright).

AIU Masters, Performance Evaluation. Team: Ahmed, Abdallah, Farah.

## Start here (team review)
1. `presentation/Bank_Simulation.pdf` - the talk, 24 slides
2. `presentation/speaker_guide.pdf` - your slides, what to say, likely questions
3. `demo.mp4` - the 84 s demo video (or run `python3 demo.py`)
4. `Bank_Report.pdf` - the full report with every number
5. `Bank_Queue_Simulation.html` - the notebook (opens in any browser, no Python needed)

Things to check and push back on: the three modelling choices the paper does not give us (new counter at 6.92 min,
breakdowns every 180 min on average with a 12 min repair, same customers across alternatives), the slide split,
and anything you would say differently. Open an issue or message the group.

| File | What it is |
|---|---|
| `bank_sim.py` | the simulator (standard-library Python, discrete-event loop) |
| `run_experiments.py` | every experiment -> `results.json` (about 10 s) |
| `figs.py` | report figures -> `figures/` |
| `Bank_Queue_Simulation.ipynb` / `.html` | the notebook: the full code with explanations and saved outputs (`make_nb.py` rebuilds it) |
| `Bank_Report.pdf` | the report (`make_report.py` rebuilds it; every number comes from results.json) |
| `presentation/Bank_Simulation.pptx` / `.pdf` | the talk, 24 slides, native editable charts (`build_deck.py`) |
| `presentation/speaker_guide.pdf`, `script.md` | what each of us says, timing, likely questions (`make_guide.py`) |

Requirements: Python 3 standard library for the simulator; matplotlib for figures and the demo; jupyter/nbconvert for
the notebook; LaTeX for the report. The slide builder also needs our course slide helpers (`aiu_style.py`,
`perf_native.py`), which live outside this repo, so edit the `.pptx` directly if you only want to change a slide.

Rebuild everything: `python3 run_experiments.py && python3 figs.py && python3 make_nb.py && python3 make_report.py && cd presentation && python3 build_deck.py && python3 make_guide.py`

Split: Farah slides 1-7 (paper, data), Abdallah 8-15 (simulator, checks), Ahmed 16-24 (results).

## Live demo
`python3 demo.py` opens a window: the current bank and alternative IV run side by side on the same 142 customers
(a typical day, seed 59), one simulated minute per frame. At 8 moments it slows down and freezes for 6 s with a
callout (breakdown, table closing, peak, the same moment in IV, 16:30, both banks emptying). Space pauses and resumes.
`--hold 10` keeps each callout longer, `--plain` plays it straight through, `--b II` or `--seed 6` changes the run.
`demo.mp4` (84 s) is the same run recorded, as a backup if the laptop has no Python.
