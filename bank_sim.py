"""Discrete-event simulation of the bank in Madadi et al. (2013), "Modeling and Simulation of a Bank Queuing System".

Standard library only (random, math, heapq, statistics), like our earlier simulation notebooks.
Clock: minutes after 9:15 a.m. (t = 0 is 9:15, t = 435 is 16:30, t = 465 is 17:00).

Model (paper sections II, IV, V and VI):
  arrivals   type 1 (deposit, Western Union, account opening): exponential, mean 3.89 min
             type 2 (prime account): uniform 34 +- 5 min, served before everyone else in Q2 (non-preemptive)
             type 3 (information): exponential, mean 29.62 min; goes to the service table (Q3) while it is open,
             otherwise joins Q2 and is treated like type 1
  ticket machine stops at 16:30 (t = 435): no arrivals after that
  counters   counter 2: exponential service, mean 6.7 min, closes at 17:00, breaks down for 12 min, about every 180 min
             counter 3: exponential service, mean 7.14 min, stays open until the bank is empty
  table      uniform 10 +- 0.5 min, open 9:15 to 12:15
  no interruption of a service: a counter that fails while busy goes down when its customer leaves
  waiting time = from taking the ticket until being called
"""
import heapq
import math
import random
import statistics

T_STOP = 435.0          # 16:30: the ticket machine stops
T_17 = 465.0            # 17:00
T_RUN = 600.0           # the paper's run length (to 19:15)
T_CRIT = {5: 2.7764, 30: 2.0452, 100: 1.9842}   # Student t, 95%, R - 1 degrees of freedom


class Counter:
    def __init__(self, name, mean, close=None, fails=False):
        self.name, self.mean, self.close, self.fails = name, mean, close, fails
        self.busy = False
        self.down = False
        self.fail_pending = False
        self.busy_time = self.down_time = 0.0
        self.served = 0
        self.last_end = 0.0

    def is_open(self, now):
        return self.close is None or now < self.close


# ---- the scenarios: the current bank and the paper's four alternatives ---------------------------------------------
BASE = dict(name="Current", counters=[("Counter 2", 6.7, T_17, True), ("Counter 3", 7.14, None, False)],
            table=180.0)
SCENARIOS = {
    "Current": BASE,
    "I":    dict(name="I: training", counters=[("Counter 2", 6.2, T_17, True), ("Counter 3", 6.5, None, False)],
                 table=180.0),
    "II":   dict(name="II: new counter", counters=[("Counter 1", 6.92, T_17, False), ("Counter 2", 6.7, T_17, True),
                                                   ("Counter 3", 7.14, None, False)], table=180.0),
    "IIIa": dict(name="III.a: counter, no table", counters=[("Counter 1", 6.92, T_17, False), ("Counter 2", 6.7, T_17, True),
                                                            ("Counter 3", 7.14, None, False)], table=None),
    "IIIb": dict(name="III.b: counter to 13:00, no table", counters=[("Counter 1", 6.92, 225.0, False),
                                                                     ("Counter 2", 6.7, T_17, True),
                                                                     ("Counter 3", 7.14, None, False)], table=None),
    "IV":   dict(name="IV: counter, no table, all to 17:00", counters=[("Counter 1", 6.92, T_17, False),
                                                                       ("Counter 2", 6.7, T_17, True),
                                                                       ("Counter 3", 7.14, T_17, False)], table=None),
}
# The paper gives no service time for the new counter 1; we use the mean of the two measured counters,
# (6.7 + 7.14) / 2 = 6.92 min. In IV every counter is staffed 9:15-17:00; customers still inside at 17:00 are served
# by counter 3 (the bank "operates until all the customers in the bank are served", section II).


def simulate(sc, seed, arrival_scale=1.0, mtbf=180.0, repair=12.0, grid=15.0, trace=None):
    """One working day of scenario sc. Returns a dict of the day's outputs.

    trace: if a list is given, a snapshot of the bank is appended after every event (used by demo.py only).

    Separate random streams for arrivals and for services (common random numbers): with the same seed every
    alternative sees exactly the same customers, so differences between alternatives are not luck of the draw.
    """
    ra, rs = random.Random(seed), random.Random(10_000 + seed)
    counters = [Counter(*c) for c in sc["counters"]]
    if sc["name"].startswith("IV"):
        counters[-1].close, counters[-1].stay = T_17, True      # staffed to 17:00, then only clears the bank
    table_close = sc["table"]
    table = dict(busy=False, busy_time=0.0, served=0, last_end=0.0)
    q2, q2p, q3 = [], [], []                      # FIFO lists of (ticket time, type); q2p = priority (type 2)
    ev, seq = [], 0

    def push(t, kind, data=None):
        nonlocal seq
        seq += 1
        heapq.heappush(ev, (t, seq, kind, data))

    means = {1: 3.89 / arrival_scale, 3: 29.62 / arrival_scale}
    def next_gap(typ):
        if typ == 2:
            return ra.uniform(29, 39) / arrival_scale
        return ra.expovariate(1 / means[typ])

    for typ in (1, 2, 3):
        push(next_gap(typ), "arr", typ)
    for i, c in enumerate(counters):
        if c.fails:
            push(rs.expovariate(1 / mtbf), "fail", i)
        if c.close is not None:
            push(c.close, "close", i)

    waits = {"Q2": [], "Q3": []}
    n_by_type = {1: 0, 2: 0, 3: 0}
    q_area, last_t, now = 0.0, 0.0, 0.0
    profile = [0.0] * (int(T_RUN // grid) + 1)    # Q2 length seen at 9:15, 9:30, ...
    gi = 0

    def q2len():
        return len(q2) + len(q2p)

    def can_serve(c):
        if c.busy or c.down:
            return False
        if c.is_open(now):
            return True
        return getattr(c, "stay", False) or c.close is None

    def start_counter(i):
        c = counters[i]
        if not can_serve(c) or not (q2 or q2p):
            return
        if c.fail_pending:                        # it failed while serving: go down now that it is free
            c.fail_pending, c.down = False, True
            push(now + repair, "repair", i)
            c.down_time += repair
            return
        tk, typ = (q2p if q2p else q2).pop(0)
        waits["Q2"].append(now - tk)
        s = rs.expovariate(1 / c.mean)
        c.busy, c.busy_time, c.served = True, c.busy_time + s, c.served + 1
        push(now + s, "dep", i)

    def start_table():
        if table["busy"] or not q3 or now >= table_close:
            return
        tk, _ = q3.pop(0)
        waits["Q3"].append(now - tk)
        s = rs.uniform(9.5, 10.5)
        table["busy"], table["busy_time"], table["served"] = True, table["busy_time"] + s, table["served"] + 1
        push(now + s, "tdep")

    def dispatch():
        free = [i for i, c in enumerate(counters) if can_serve(c)]
        rs.shuffle(free)                          # a free teller is picked at random, as in a real branch
        for i in free:
            start_counter(i)
        start_table()

    while ev:
        t, _, kind, data = heapq.heappop(ev)
        while gi < len(profile) and gi * grid <= t:
            profile[gi] = q2len()
            gi += 1
        q_area += q2len() * (t - last_t)
        last_t = now = t
        if kind == "arr":
            typ = data
            n_by_type[typ] += 1
            if typ == 3 and table_close is not None and now < table_close:
                q3.append((now, 3))
            elif typ == 2:
                q2p.append((now, 2))
            else:
                q2.append((now, typ))
            nxt = now + next_gap(typ)
            if nxt < T_STOP:
                push(nxt, "arr", typ)
        elif kind == "dep":
            c = counters[data]
            c.busy, c.last_end = False, now
        elif kind == "tdep":
            table["busy"], table["last_end"] = False, now
        elif kind == "fail":
            c = counters[data]
            if c.is_open(now):
                if c.busy:
                    c.fail_pending = True
                else:
                    c.down = True
                    c.down_time += repair
                    push(now + repair, "repair", data)
        elif kind == "repair":
            c = counters[data]
            c.down = False
            if c.is_open(now):
                push(now + rs.expovariate(1 / mtbf), "fail", data)
        elif kind == "close":
            pass
        if table_close is not None and now >= table_close and q3 and not table["busy"]:
            q2.extend(q3)                         # the table has closed: its line moves to the counters
            q2.sort()
            q3.clear()
        dispatch()
        if trace is not None:
            state = ["down" if c.down else "busy" if c.busy else "idle" if can_serve(c) else "closed" for c in counters]
            tstate = None if table_close is None else ("busy" if table["busy"] else "idle" if now < table_close else "closed")
            w = waits["Q2"]
            trace.append((now, q2len(), len(q3), state, tstate, len(w) + len(waits["Q3"]),
                          statistics.fmean(w) if w else 0.0))

    end = max([c.last_end for c in counters] + [table["last_end"]])   # the last customer leaves
    horizon = max(T_RUN, end)
    w2 = waits["Q2"]
    out = dict(customers=sum(n_by_type.values()), n_by_type=n_by_type, end=end,
               wait_Q2=statistics.fmean(w2) if w2 else 0.0,
               wait_Q3=statistics.fmean(waits["Q3"]) if waits["Q3"] else 0.0,
               len_Q2=q_area / horizon,
               over15=sum(w > 15 for w in w2) / len(w2) if w2 else 0.0,
               over30=sum(w > 30 for w in w2) / len(w2) if w2 else 0.0,
               max_wait=max(w2) if w2 else 0.0,
               profile=profile, waits=w2)
    for c in counters:
        shift = (c.close if c.close is not None else 0.0)
        shift = max(shift, c.last_end) if (c.close is None or getattr(c, "stay", False)) else c.close
        out[f"busy {c.name}"] = c.busy_time / shift
        out[f"down {c.name}"] = c.down_time / shift
        out[f"shift {c.name}"] = shift
        out[f"served {c.name}"] = c.served
    if table_close is not None:
        out["busy Table"] = table["busy_time"] / table_close
        out["served Table"] = table["served"]
    out["teller_min"] = sum(out[f"shift {c.name}"] for c in counters) + (table_close or 0.0)
    return out


def ci(xs):
    """Mean and 95% half-width, mean +- t * s / sqrt(R) (Student t, R - 1 d.f.)."""
    R = len(xs)
    m = statistics.fmean(xs)
    t = T_CRIT.get(R) or 1.96
    return m, t * statistics.stdev(xs) / math.sqrt(R)


def replicate(key, R=100, **kw):
    """R independent days (seeds 1..R) of scenario key; every scalar output as (mean, half-width)."""
    days = [simulate(SCENARIOS[key], seed, **kw) for seed in range(1, R + 1)]
    keys = [k for k, v in days[0].items() if isinstance(v, float) or (isinstance(v, int) and not isinstance(v, bool))]
    res = {k: ci([d[k] for d in days]) for k in keys}
    res["profile"] = [statistics.fmean(d["profile"][j] for d in days) for j in range(len(days[0]["profile"]))]
    res["all_waits"] = [w for d in days for w in d["waits"]]
    res["day_waits"] = [d["wait_Q2"] for d in days]
    return res


# ---- verification: the same engine against an exact formula --------------------------------------------------------
def erlang_c(m, rho_hat):
    """Probability that an arrival waits in M/M/m (Erlang-C), rho_hat = lambda * Ts."""
    rho = rho_hat / m
    top = rho_hat ** m / math.factorial(m)
    return top / (top + (1 - rho) * sum(rho_hat ** k / math.factorial(k) for k in range(m)))


def mmm_wait(m, lam, Ts):
    """Mean wait in queue of M/M/m: Tw = Ec * Ts / (m (1 - rho))."""
    rho = lam * Ts / m
    return erlang_c(m, lam * Ts) * Ts / (m * (1 - rho))


def mmm_check(m, lam, Ts, seed, n=60_000, warm=5_000):
    """Plain M/M/m with the same event loop (no shifts, no priority, no breakdowns): mean wait of jobs warm..n."""
    rng = random.Random(seed)
    ev, free, q, waits, seq = [], m, [], [], 0
    heapq.heappush(ev, (rng.expovariate(lam), 0, "arr"))
    k = 0
    while k < n:
        t, _, kind = heapq.heappop(ev)
        if kind == "arr":
            k += 1
            q.append((t, k))
            seq += 1
            heapq.heappush(ev, (t + rng.expovariate(lam), seq, "arr"))
        else:
            free += 1
        while free and q:
            tk, j = q.pop(0)
            if j > warm:
                waits.append(t - tk)
            free -= 1
            seq += 1
            heapq.heappush(ev, (t + rng.expovariate(1 / Ts), seq, "dep"))
    return statistics.fmean(waits)


# ---- chi-squared test of Table I (paper section VI) -----------------------------------------------------------------
TABLE_I = [(0, 1, 26), (1, 2, 11), (2, 3, 18), (3, 4, 12), (4, 5, 11), (5, 6, 9), (6, 7, 10), (7, None, 13)]


def chi_squared(mean=3.89, cells=TABLE_I):
    """Observed counts per class against an exponential with the given mean. Returns rows and the total."""
    n = sum(o for *_, o in cells)
    F = lambda x: 1 - math.exp(-x / mean)
    rows = []
    for a, b, o in cells:
        p = (1.0 if b is None else F(b)) - F(a)
        e = n * p
        rows.append(dict(cls=f"{a}-{b}" if b is not None else f">{a}", p=p, expected=e, observed=o, chi=(o - e) ** 2 / e))
    return rows, sum(r["chi"] for r in rows), n
