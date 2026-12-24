"""Cross-check: our hand-written simulator (bank_sim.py) against an independent SimPy model (bank_simpy.py).

    python3 crosscheck.py      -> crosscheck.json (about 1 min)

1. 100 days per alternative in each model: mean wait with its 95% interval (what the slides show).
2. 3000 days per alternative: the difference between the two models with its 95% interval. With this many days
   the interval is narrow, so a real logic difference of even half a minute would show up.
"""
import json
import math
import statistics as st
from functools import partial
from multiprocessing import Pool
from pathlib import Path

import bank_sim as B
import bank_simpy as S

HERE = Path(__file__).resolve().parent
ORDER = ["Current", "I", "II", "IIIa", "IIIb", "IV"]


def waits(model, key, R):
    return POOL.map(partial(one, model.__name__, key), range(1, R + 1), chunksize=50)


def one(model, key, seed):
    return {"bank_sim": B, "bank_simpy": S}[model].simulate(B.SCENARIOS[key], seed)["wait_Q2"]


POOL = Pool()
out = {"R": 100, "R_long": 3000, "scenarios": {}}
for k in ORDER:
    a, b = waits(B, k, 100), waits(S, k, 100)
    al, bl = waits(B, k, 3000), waits(S, k, 3000)
    d = st.fmean(al) - st.fmean(bl)
    hw = 1.96 * math.sqrt(st.variance(al) / 3000 + st.variance(bl) / 3000)
    out["scenarios"][k] = dict(ours=B.ci(a), simpy=B.ci(b), diff_long=[d, hw], ours_long=st.fmean(al),
                               simpy_long=st.fmean(bl))
    print(f"{k:8s} ours {B.ci(a)[0]:6.2f} ± {B.ci(a)[1]:5.2f}   SimPy {B.ci(b)[0]:6.2f} ± {B.ci(b)[1]:5.2f}"
          f"   3000-day difference {d:+.2f} ± {hw:.2f}   {'agree' if abs(d) <= hw else 'DIFFER'}")
(HERE / "crosscheck.json").write_text(json.dumps(out, indent=1))
