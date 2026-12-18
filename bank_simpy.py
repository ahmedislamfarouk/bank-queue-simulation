"""A second, independent model of the same bank, written with SimPy (process-based simulation).

bank_sim.py is hand-written and event-based: one loop pops the next event and updates every counter itself.
Here every customer stream, teller and the table is a SimPy process, and the line is a SimPy PriorityStore.
Nothing is shared with bank_sim.py except the input data from the paper, and the random streams use other seeds.
If both give the same waits within their confidence intervals, a coding mistake in one of them would have to be
repeated exactly in the other, which is unlikely.

Two small differences, both allowed by the paper's description:
  - when several tellers are free, the one that has been free longest takes the next customer (bank_sim: random)
  - a teller that breaks down while busy goes down as soon as it finishes that customer
"""
import random
import statistics

import simpy

import bank_sim as B          # only for the scenario table (input data) and the t-values, not the engine


def simulate(sc, seed, arrival_scale=1.0, mtbf=180.0, repair=12.0):
    env = simpy.Environment()
    ra, rs = random.Random(500_000 + seed), random.Random(900_000 + seed)
    q2 = simpy.PriorityStore(env)                 # items: (class, ticket time, number); class 0 = prime account
    q3 = simpy.Store(env)
    table_close = sc["table"]
    waits, n = [], [0]
    busy, served = {}, {}
    last = [0.0]

    def arrivals(typ):
        while True:
            gap = ra.uniform(29, 39) / arrival_scale if typ == 2 else \
                ra.expovariate(arrival_scale / (3.89 if typ == 1 else 29.62))
            if env.now + gap >= B.T_STOP:
                return
            yield env.timeout(gap)
            n[0] += 1
            if typ == 3 and table_close is not None and env.now < table_close:
                q3.put((env.now, n[0]))
            else:
                q2.put(((0 if typ == 2 else 1), env.now, n[0]))

    def table():
        while env.now < table_close:
            get = q3.get()
            res = yield get | env.timeout(table_close - env.now)
            if get not in res:
                get.cancel()
                break
            tk, _ = get.value
            yield env.timeout(rs.uniform(9.5, 10.5))
            last[0] = max(last[0], env.now)
        for tk, k in q3.items:                    # the table has closed: its line joins the counters
            q2.put((1, tk, k))
        q3.items.clear()

    class Teller:
        def __init__(self, name, mean, close, fails, stay):
            self.name, self.mean, self.fails = name, mean, fails
            self.close = None if (close is None or stay) else close   # when it stops taking new customers
            self.shift_close = close
            self.broken = False
            self.alarm = env.event()
            busy[name], served[name] = 0.0, 0

        def breakdowns(self):
            yield env.timeout(rs.expovariate(1 / mtbf))
            if self.shift_close is None or env.now < self.shift_close:
                self.broken = True
                self.alarm.succeed()

        def run(self):
            if self.fails:
                env.process(self.breakdowns())
            while True:
                if self.broken:                       # go down now, or right after the customer in hand
                    yield env.timeout(repair)
                    self.broken, self.alarm = False, env.event()
                    if self.shift_close is None or env.now < self.shift_close:
                        env.process(self.breakdowns())
                    continue
                if self.close is not None and env.now >= self.close:
                    return
                get = q2.get()
                wake = [get, self.alarm]
                if self.close is not None:
                    wake.append(env.timeout(self.close - env.now))
                yield env.any_of(wake)
                if not get.triggered:
                    get.cancel()
                    continue
                _, tk, _ = get.value
                waits.append(env.now - tk)
                s = rs.expovariate(1 / self.mean)
                busy[self.name] += s
                served[self.name] += 1
                yield env.timeout(s)
                last[0] = max(last[0], env.now)

    stay_last = sc["name"].startswith("IV")
    tellers = [Teller(name, mean, close, fails, stay_last and i == len(sc["counters"]) - 1)
               for i, (name, mean, close, fails) in enumerate(sc["counters"])]
    for typ in (1, 2, 3):
        env.process(arrivals(typ))
    if table_close is not None:
        env.process(table())
    for t in tellers:
        env.process(t.run())
    env.run()
    return dict(customers=n[0], wait_Q2=statistics.fmean(waits) if waits else 0.0, end=last[0],
                left_waiting=len(q2.items), busy=busy, served=served)


def replicate(key, R=100, **kw):
    days = [simulate(B.SCENARIOS[key], seed, **kw) for seed in range(1, R + 1)]
    return {k: B.ci([d[k] for d in days]) for k in ("customers", "wait_Q2", "end", "left_waiting")}


if __name__ == "__main__":
    for key in B.SCENARIOS:
        r = replicate(key)
        print(f"{key:8s} wait {r['wait_Q2'][0]:6.2f} ± {r['wait_Q2'][1]:5.2f}   customers {r['customers'][0]:6.1f}"
              f"   end {r['end'][0]:6.1f}   left in line {r['left_waiting'][0]:.1f}")
