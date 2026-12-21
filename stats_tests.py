"""Statistical analysis of the simulation output with the tools of lecture 9 (Statistical Tools in Performance
Evaluation): numerical summaries, histograms, box plots, time series and scatter diagrams with the auto-correlation
coefficient, the sampling distribution of the mean, and hypothesis tests. Writes stats.json (about 15 s).

    python3 stats_tests.py

One observation = one simulated day (seeds 1..100, the same days as results.json).
"""
import json
import math
import statistics
from pathlib import Path

from scipy import stats as S

import bank_sim as B
import bank_simpy as BS

R = 100
ALPHA = 0.05
HERE = Path(__file__).resolve().parent
RES = json.loads((HERE / "results.json").read_text())
PAPER = RES["paper"]
ORDER = ["Current", "I", "II", "IIIa", "IIIb", "IV"]


def summary(xs):
    """Lecture 9 numerical summaries: central tendency, variability, symmetry, and the five box-plot measures."""
    xs = sorted(xs)
    n = len(xs)
    m = statistics.fmean(xs)
    s = statistics.stdev(xs)
    q1, med, q3 = statistics.quantiles(xs, n=4, method="inclusive")
    skew = sum((x - m) ** 3 for x in xs) / (n * s ** 3)
    return dict(n=n, mean=m, median=med, s=s, cv=s / m if m else 0.0, skew=skew, min=xs[0], q1=q1, q3=q3, max=xs[-1],
                iqr=q3 - q1)


def r_k(xs, k=1):
    """Sample auto-correlation coefficient at lag k (lecture 9)."""
    m = statistics.fmean(xs)
    den = sum((x - m) ** 2 for x in xs)
    return sum((xs[i] - m) * (xs[i + k] - m) for i in range(len(xs) - k)) / den


def histogram(xs, k, lo, hi):
    """k equal bins over [lo, hi): frequency counts and relative frequencies."""
    w = (hi - lo) / k
    cnt = [0] * k
    for x in xs:
        j = min(int((x - lo) // w), k - 1)
        if 0 <= j:
            cnt[j] += 1
    return dict(lo=lo, hi=hi, k=k, width=w, count=cnt, rel=[c / len(xs) for c in cnt])


def t_test(stat, df):
    p = 2 * S.t.sf(abs(stat), df)
    return dict(t=stat, df=df, p=p, crit=S.t.ppf(1 - ALPHA / 2, df), reject=bool(p < ALPHA))


def main():
    days = {k: [B.simulate(B.SCENARIOS[k], seed) for seed in range(1, R + 1)] for k in ORDER}
    dw = {k: [d["wait_Q2"] for d in days[k]] for k in ORDER}
    assert all(abs(a - b) < 1e-9 for a, b in zip(dw["Current"], RES["days_current"])), "days differ from results.json"
    out = {"R": R, "alpha": ALPHA}

    # numerical summaries and box plots of the daily mean wait, every alternative
    out["days"] = {k: dict(waits=dw[k], **summary(dw[k])) for k in ORDER}

    # every customer's wait: summaries and histograms (Current and IV)
    out["customers"] = {}
    for k in ("Current", "IV"):
        w = [x for d in days[k] for x in d["waits"]]
        out["customers"][k] = dict(summary(w), over15=sum(x > 15 for x in w) / len(w),
                                   hist=histogram(w, 15, 0.0, 150.0))

    # independence: successive customers of one day vs successive days (scatter diagrams and r_1)
    day = days["Current"][58]                     # seed 59, the day of the live demo
    cw = day["waits"]
    r1_cust = [r_k(d["waits"]) for d in days["Current"]]
    out["independence"] = dict(seed=59, cust_pairs=[[cw[i], cw[i + 1]] for i in range(len(cw) - 1)],
                               r1_cust_day=r_k(cw), r1_cust_mean=statistics.fmean(r1_cust),
                               day_pairs=[[dw["Current"][i], dw["Current"][i + 1]] for i in range(R - 1)],
                               r1_days=r_k(dw["Current"]), bound=1.96 / math.sqrt(R))

    # sampling distribution of the mean: histogram of the 100 daily means with k = floor(sqrt(n)) bins
    k = math.isqrt(R)
    x = dw["Current"]
    lo, hi = math.floor(min(x) / 10) * 10, math.ceil(max(x) / 10) * 10
    sm = summary(x)
    tc = S.t.ppf(0.975, R - 1)
    out["clt"] = dict(hist=histogram(x, k, lo, hi), mean=sm["mean"], s=sm["s"], t=tc,
                      hw=tc * sm["s"] / math.sqrt(R), z_hw=1.96 * sm["s"] / math.sqrt(R))

    # validation: one-sample t-test of our mean against the paper's reported mean, H0: mu = mu_paper
    out["vs_paper"] = {}
    for k in ORDER:
        sm, mu0 = out["days"][k], PAPER[k]["wait"]
        out["vs_paper"][k] = dict(mu0=mu0, mean=sm["mean"], s=sm["s"],
                                  **t_test((sm["mean"] - mu0) / (sm["s"] / math.sqrt(R)), R - 1))

    # two independent implementations: two-sample (Welch) t-test, H0: mu_ours = mu_SimPy
    out["vs_simpy"] = {}
    for k in ORDER:
        a = dw[k]
        b = [BS.simulate(B.SCENARIOS[k], seed)["wait_Q2"] for seed in range(1, R + 1)]
        va, vb = statistics.variance(a) / R, statistics.variance(b) / R
        df = (va + vb) ** 2 / (va ** 2 / (R - 1) + vb ** 2 / (R - 1))
        out["vs_simpy"][k] = dict(ours=statistics.fmean(a), simpy=statistics.fmean(b), se=math.sqrt(va + vb),
                                  se_ours=math.sqrt(va), se_simpy=math.sqrt(vb),
                                  **t_test((statistics.fmean(a) - statistics.fmean(b)) / math.sqrt(va + vb), df))

    # alternatives: paired t-test on the daily differences (common random numbers), H0: mu_A = mu_B
    out["paired"] = []
    for a, b in (("Current", "I"), ("I", "II"), ("II", "IIIa"), ("IIIa", "IIIb"), ("II", "IV"), ("IIIa", "IV")):
        d = [x - y for x, y in zip(dw[a], dw[b])]
        dm, sd = statistics.fmean(d), statistics.stdev(d)
        row = dict(a=a, b=b, dbar=dm, sd=sd, n=R)
        if sd == 0:
            row.update(t=None, df=R - 1, p=None, crit=S.t.ppf(0.975, R - 1), reject=False, identical=True)
        else:
            row.update(identical=False, **t_test(dm / (sd / math.sqrt(R)), R - 1))
            # the same pair as if the days were independent (two-sample test): how much the pairing gains
            va, vb = statistics.variance(dw[a]) / R, statistics.variance(dw[b]) / R
            row["t_unpaired"] = (statistics.fmean(dw[a]) - statistics.fmean(dw[b])) / math.sqrt(va + vb)
        out["paired"].append(row)

    # five days, as in the paper: can the paired test separate II and III.a?
    d5 = [x - y for x, y in zip(dw["II"][:5], dw["IIIa"][:5])]
    out["five_days"] = dict(a="II", b="IIIa", dbar=statistics.fmean(d5), sd=statistics.stdev(d5),
                            **t_test(statistics.fmean(d5) / (statistics.stdev(d5) / math.sqrt(5)), 4))

    (HERE / "stats.json").write_text(json.dumps(out, indent=1))
    for k in ORDER:
        v, s = out["vs_paper"][k], out["vs_simpy"][k]
        print(f"{k:8s} day mean {out['days'][k]['mean']:6.2f}  vs paper t={v['t']:6.2f} p={v['p']:.3f} "
              f"reject={v['reject']}   vs SimPy t={s['t']:5.2f} p={s['p']:.3f}")
    for p in out["paired"]:
        print(p["a"], "vs", p["b"], {k: (round(v, 3) if isinstance(v, float) else v) for k, v in p.items()
                                     if k in ("dbar", "sd", "t", "p", "reject", "t_unpaired", "identical")})
    ind = out["independence"]
    print("r1 customers (day 59)", round(ind["r1_cust_day"], 3), "mean over days", round(ind["r1_cust_mean"], 3),
          " r1 days", round(ind["r1_days"], 3), "bound", ind["bound"])
    print("clt", {k: v for k, v in out["clt"].items() if k != "hist"}, out["clt"]["hist"]["count"])
    print("customers", {k: {kk: round(vv, 2) for kk, vv in v.items() if kk != "hist"} for k, v in out["customers"].items()})
    print("five days", out["five_days"])


if __name__ == "__main__":
    main()
