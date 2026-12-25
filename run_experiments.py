"""Every number of the mini-project: runs bank_sim.py and writes results.json (under a minute).

    python3 run_experiments.py
"""
import json
import statistics
from multiprocessing import Pool
from pathlib import Path

import bank_sim as B

R = 100
OUT = Path(__file__).with_name("results.json")

# what the paper reports (Tables II-VII, sections VI and IX)
PAPER = {
    "Current": dict(wait=39.47, length=8.75, busy={"Counter 2": 77.22, "Counter 3": 83.51, "Table": 43.79}, wait_Q3=3.03),
    "I": dict(wait=26.36, length=6.34, busy={"Counter 2": 67.44, "Counter 3": 81.38, "Table": 43.79}),
    "II": dict(wait=9.07, length=2.01, busy={"Counter 1": 59.78, "Counter 2": 51.16, "Counter 3": 70.99, "Table": 43.79}),
    "IIIa": dict(wait=9.89, length=2.32, busy={"Counter 1": 61.11, "Counter 2": 52.09, "Counter 3": 75.63}),
    "IIIb": dict(wait=32.07, length=7.54, busy={"Counter 1": 68.93, "Counter 2": 74.54, "Counter 3": 79.40}),
    "IV": dict(wait=10.88, length=3.30, busy={"Counter 1": 82.46, "Counter 2": 69.09, "Counter 3": 76.72}),
    "customers_real": 134, "customers_sim": 129, "replications": 5,
}


def main():
    res = {"R": R, "paper": PAPER}

    # 1. input data: the chi-squared test of Table I
    rows, chi, n = B.chi_squared()
    res["chi2"] = dict(rows=rows, total=chi, n=n, df=len(rows) - 1 - 1, critical=12.592)

    # 2. verification: simulate() itself, everything special switched off, against the Erlang-C formula (plain M/M/m, long runs, 30 seeds)
    ver = []
    cases = ((1, 0.10, 7.0), (2, 0.20, 7.0), (2, 0.26, 7.0), (3, 0.286, 6.92), (3, 0.38, 6.92))
    with Pool() as pool:
        runs = pool.starmap(B.mmm_check, [(*c, seed) for c in cases for seed in range(1, 31)])
    for j, (m, lam, Ts) in enumerate(cases):
        sims = runs[30 * j:30 * (j + 1)]
        mean, hw = B.ci(sims)
        ver.append(dict(m=m, lam=lam, Ts=Ts, rho=lam * Ts / m, sim=[mean, hw], theory=B.mmm_wait(m, lam, Ts)))
    res["verification"] = ver

    # 3. the current bank and the four alternatives, R days each (same customers in every alternative)
    sc = {}
    for key, cfg in B.SCENARIOS.items():
        r = B.replicate(key, R=R)
        waits = r.pop("all_waits")
        days = r.pop("day_waits")
        r["name"] = cfg["name"]
        r["hist"] = [sum(lo <= w < lo + 10 for w in waits) / len(waits) for lo in range(0, 150, 10)]
        r["hist"].append(sum(w >= 150 for w in waits) / len(waits))
        r["day_waits"] = days
        sc[key] = r
    res["scenarios"] = sc

    # 4. how many replications: the 95% half-width of the current wait with the first R days
    days = sc["Current"]["day_waits"]
    res["reps"] = [dict(R=k, mean=B.ci(days[:k])[0], hw=(B.T_CRIT.get(k) or {10: 2.2622, 20: 2.0930, 50: 2.0096}[k])
                        * statistics.stdev(days[:k]) / k ** 0.5) for k in (5, 10, 20, 30, 50, 100)]

    # 5. the steady-state formula next to the one-day simulation (types 1 and 2 at the counters, Ts = 6.92 min)
    lam = 1 / 3.89 + 1 / 34
    res["formula"] = [dict(m=m, lam=lam, Ts=6.92, rho=lam * 6.92 / m, Tw=B.mmm_wait(m, lam, 6.92)) for m in (2, 3, 4)]

    # 6. more customers: arrivals +10% and +20%
    res["growth"] = {key: {str(g): B.replicate(key, R=R, arrival_scale=g)["wait_Q2"] for g in (1.0, 1.1, 1.2)}
                     for key in ("Current", "I", "II", "IIIb", "IV")}

    # 7. the new counter's speed (the paper does not give it): alternative II with a slower new teller
    sp, busy = {}, {}
    keep = B.SCENARIOS["II"]["counters"][0]
    for mean in (6.92, 8.0, 10.0, 12.0):
        B.SCENARIOS["II"]["counters"][0] = ("Counter 1", mean, B.T_17, False)
        r = B.replicate("II", R=R)
        sp[str(mean)] = r["wait_Q2"]
        busy[str(mean)] = [100 * v for v in r["busy Counter 1"]]     # % of its 465 min shift, as in the paper's Table IV
    B.SCENARIOS["II"]["counters"][0] = keep
    res["new_counter_speed"], res["new_counter_busy"] = sp, busy

    # 7b. the same slower teller in every setup with a third counter, 1000 days (III.a serves customers exactly like IV)
    slow = {}
    for key in ("II", "IIIb", "IV"):
        slow[key] = {}
        for mean in (6.92, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0):
            c = list(B.SCENARIOS[key]["counters"])
            c[0] = ("Counter 1", mean, *c[0][2:])
            days = [B.simulate({**B.SCENARIOS[key], "counters": c}, s) for s in range(1, 1001)]
            slow[key][str(mean)] = [statistics.fmean(d["wait_Q2"] for d in days), 100 * statistics.fmean(d["busy Counter 1"] for d in days)]
    res["slow_teller"] = slow

    # 8. staffing against waiting: teller-hours paid per day and customer-hours spent waiting per day
    cost = {}
    for key, r in sc.items():
        at_counters = r["customers"][0] - r.get("served Table", (0, 0))[0]
        cost[key] = dict(teller_h=r["teller_min"][0] / 60, wait_h=r["wait_Q2"][0] * at_counters / 60)
    res["cost"] = cost

    res["days_current"] = sc["Current"]["day_waits"]
    for r in sc.values():
        r.pop("day_waits")
    OUT.write_text(json.dumps(res, indent=1))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
