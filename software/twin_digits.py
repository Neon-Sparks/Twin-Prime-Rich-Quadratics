"""The best twin-rich n^2 + n + A for every number of digits of A (version 1: all filters strict, best class only).

  2 to 12 digits   every odd A of that size scored on the card (nothing left out), then refined
  13 to 19 digits  a sweep: every A below a primorial in the best class at all its primes (L = 1)
  20 and up        forced progressions: A = A0 + L*t is in the best class at every prime up to p0 by construction;
                   the card searches t for a fixed time, one seed after another
Each kept candidate is refined with the product over the odd primes to 10^6, 10^7 and 10^8; the single constants
C(A) and C(A+2) are recorded too. Pass/fail marks for every run: TESTS.md.

  python software/twin_digits.py plan [D1 D2]                 the configuration of each size (processor only)
  python software/twin_digits.py run D1 D2 [MINUTES] [--seed S|new] [--v2]
        sizes D1..D2, MINUTES per size from 20 digits (default 2). Without --seed the results go to "sizes" and
        sizes already done are skipped; with --seed they go to "runs"/seedS (S = a number, or new for a fresh one).
        --v2 (version 2, from 20 digits): the forced classes go through every combination in a per-size order, the
        class at 5 alternating, with no repeats; results go to "runs"/v2 and each finalist records its forced residues
  python software/twin_digits.py count [N]                    direct count of twin values, n < N (default 100,000)
Results: results/twin_digits.json; every run also gets a line in results/runs_ledger.txt.
"""
import datetime
import functools
import itertools
import json
import math
import os
import random
import sys
import time
from multiprocessing import Pool

import numpy as np

import _paths
import twin_math as tm

OUT = os.path.join(_paths.RESULTS, "twin_digits.json")
LEDGER = os.path.join(_paths.RESULTS, "runs_ledger.txt")
STOP_FILE = os.path.join(_paths.RESULTS, "STOP")         # the panel's Stop button creates this file
LOCK_FILE = os.path.join(_paths.RESULTS, "RUNNING")      # holds the process id while a search uses the card
RATE = 4.0e11                       # pairings a second, measured for the single-quadratic engine (lower end)
SURVIVOR_TARGET = 3e7
N2_TARGET = (2e5, 4e6)              # length of the list U2 (the bit-vector side)
PAIRS_LOG10 = 13                    # aim for about 10^13 pairings a seed (half a minute of card time)
SCORE_TO = 3000

_COUNTS = {}


def count_best(p):
    """Number of best-class residues of A mod p."""
    if p not in _COUNTS:
        _COUNTS[p] = int(tm.best_table(p).sum())
    return _COUNTS[p]


def frac(p):
    return count_best(p) / p


# ------------------------------------------------------------------ results file ----------
def load():
    if os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as f:
            return json.load(f)
    return {"sizes": {}}


def save(d):
    os.makedirs(_paths.RESULTS, exist_ok=True)
    tmp = OUT + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=1)
    for _try in range(120):          # Windows refuses the swap while another program is reading the file
        try:
            os.replace(tmp, OUT)
            return
        except PermissionError:
            time.sleep(0.5)
    os.replace(tmp, OUT)


def ledger(line):
    os.makedirs(_paths.RESULTS, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    with open(LEDGER, "a", encoding="utf-8") as f:
        f.write(f"{stamp}  {line}\n")


def new_seed():
    return random.SystemRandom().randrange(10 ** 8, 10 ** 9)


def stop_requested():
    return os.path.exists(STOP_FILE)


# ------------------------------------------------------------------ configurations (processor only) ----------
def split_groups(primes):
    """Split the group primes into g2 (the bit-vector side, list length in N2_TARGET, product < 2^40) and the rest."""
    g2, n2 = [], 1
    for p in sorted(primes, reverse=True):
        c = count_best(p)
        if n2 >= N2_TARGET[0] or n2 * c > N2_TARGET[1] or math.prod(g2 + [p]) >= 2 ** 40:
            continue
        g2.append(p)
        n2 *= c
    return sorted(g2), [p for p in primes if p not in g2], n2


def pick_masks(after, est, first=()):
    """Filter primes from `after` (all above the group primes) until the expected survivors fall below the target.
    At least one is always taken from `after`, because the engine scores only the primes above the last filter."""
    masks, taken = list(first), 0
    for p in after:
        if len(masks) >= 22 or (est < SURVIVOR_TARGET and taken >= 1):
            break
        taken += 1
        masks.append(p)
        est *= frac(p)
    return masks, est


def sweep_config(D):
    ps = tm.small_primes(5000)
    k = next(i for i in range(1, len(ps)) if math.prod(ps[:i + 1]) >= 10 ** D)
    grp = ps[:k + 1]
    g2, g1, n2 = split_groups(grp)
    M1 = math.prod(g1)
    assert M1 < 2 ** 62, "sweep too large for the engine"
    pairs = math.prod(count_best(p) for p in grp)
    masks, est = pick_masks(ps[k + 1:], pairs)
    return dict(kind="sweep", primorial_of=grp[-1], g1=g1, g2=g2, outer=[], forced=[], masks=masks,
                n2=n2, pairings=pairs, est_survivors=est, share_with_D_digits=0.9 * 10 ** D / math.prod(grp))


def forced_config(D, minutes=2.0):
    """Forced primes up to p0 (one may be left out and used as a filter instead) and groups, chosen so that L*M is
    close to 10^D and the list U2 has a good length."""
    ps = tm.small_primes(6000)
    best = None
    for i, p0 in enumerate(ps):
        if i < 2:
            continue                                     # 2, 3 and 5 at least are forced
        forced, rest = ps[:i + 1], ps[i + 1:]
        L = math.prod(forced)
        if math.log10(L) > D + 3:
            break
        for n_g, r in itertools.product(range(5, 15), [None] + forced[3:]):
            groups = rest[:n_g]
            LM = L * math.prod(groups) // (r or 1)
            lg = math.log10(LM)
            if lg < D - 0.5:
                continue
            g2, g1, n2 = split_groups(groups)
            if len(g1) < 2 or not (N2_TARGET[0] / 4 <= n2 <= N2_TARGET[1]) or math.prod(g1) >= 2 ** 62:
                continue
            pairs = math.prod(count_best(p) for p in groups)
            share = 0.9 * 10 ** D / LM if lg >= D else (LM - 10 ** (D - 1)) / LM
            # enough pairings a seed to keep the card busy for a while (up to ~1e13, about half a minute)
            key = (min(round(share, 1), 0.8), min(round(math.log10(pairs)), PAIRS_LOG10), r is None, -(r or 0))
            if best is None or key > best[0]:
                best = (key, dict(p0=p0, left_out=r, groups=groups, g2=g2, g1_all=g1, n2=n2, share=share,
                                  log10_LM=lg))
    c = best[1]
    g1_all = sorted(c["g1_all"], reverse=True)          # inner: the largest primes until ~2000 classes;
    inner, n_in = [], 1                                  # outer: the rest, looped over (lets a run stop on time)
    for p in g1_all:
        if n_in >= 2000 and len(inner) < len(g1_all) - 1:
            break
        inner.append(p)
        n_in *= count_best(p)
    outer = sorted(p for p in g1_all if p not in inner)
    inner = sorted(inner)
    if not outer:
        inner, outer = inner[:-1], inner[-1:]
    forced = [p for p in ps if p <= c["p0"] and p != c["left_out"]]
    pairs = math.prod(count_best(p) for p in c["groups"])
    doable = min(pairs, RATE * minutes * 60)
    first = [c["left_out"]] if c["left_out"] else []
    est = doable * (frac(c["left_out"]) if c["left_out"] else 1)
    masks, est = pick_masks([p for p in ps if p > max(c["groups"])], est, first)
    return dict(kind="forced", p0=c["p0"], left_out=c["left_out"], forced=forced, g1=inner, outer=outer, g2=c["g2"],
                masks=masks, n2=c["n2"], pairings=pairs, est_survivors=est, share_with_D_digits=c["share"],
                log10_LM=c["log10_LM"])


def config(D, minutes=2.0):
    if D <= 12:
        return dict(kind="every odd A", count=(10 ** D - 10 ** (D - 1)) // 2)
    return sweep_config(D) if D <= 19 else forced_config(D, minutes)


def plan(D1=2, D2=150):
    for D in range(D1, D2 + 1):
        c = config(D)
        if c["kind"] == "every odd A":
            print(f"{D:>3}: every odd A ({c['count']:.2e} values)")
        elif c["kind"] == "sweep":
            print(f"{D:>3}: sweep below {c['primorial_of']}#; U2 {c['n2']:,}; {c['pairings']:.2e} pairings; "
                  f"{len(c['masks'])} filters to {c['masks'][-1]}; share with {D} digits {c['share_with_D_digits']:.2f}")
        else:
            print(f"{D:>3}: forced to {c['p0']}" + (f" (left out {c['left_out']})" if c["left_out"] else "")
                  + f"; groups {c['g2']} | {c['g1']} | outer {c['outer']}; U2 {c['n2']:,}; {c['pairings']:.2e} pairings"
                  f" a seed; {len(c['masks'])} filters to {c['masks'][-1]}; share {c['share_with_D_digits']:.2f}")


@functools.lru_cache(maxsize=None)
def best_classes(p):
    t = tm.best_table(p)
    return tuple(a for a in range(p) if t[a])


@functools.lru_cache(maxsize=None)
def _start(D, t_o):
    return random.Random(f"v2-{D}").randrange(t_o)


def combo_choice(D, forced, j):
    """Version 2: the j-th combination of best classes at the forced primes for size D, or None once all are used.
    The class at 5 alternates with j (A = 2 mod 5 first at even D, 4 mod 5 first at odd D); the other forced
    classes run through every combination from a starting point that depends on D. No combination repeats."""
    lists = {p: best_classes(p) for p in forced}
    n5 = len(lists[5])
    others = [p for p in forced if p != 5 and len(lists[p]) > 1]
    t_o = math.prod(len(lists[p]) for p in others)
    total = n5 * t_o
    if j >= total:
        return None, total
    ch = {p: lists[p][0] for p in forced if len(lists[p]) == 1}
    ch[5] = lists[5][(j + D % 2) % n5]
    k = (j // n5 + _start(D, t_o)) % t_o
    for p in others:
        k, i = divmod(k, len(lists[p]))
        ch[p] = lists[p][i]
    return ch, total


# ------------------------------------------------------------------ the card ----------
def build(D, minutes, seed=0, choice=None):
    import twin_gpu as tg
    c = config(D, minutes)
    s = tg.Search(c["g1"], c["g2"], c["masks"], forced=c["forced"], g1_outer=c["outer"], seed=seed,
                  label=f"digits{D}", choice=choice)
    s.forced_primes = list(c["forced"])
    s.cfg = {k: v for k, v in c.items() if k not in ("forced",)}
    return s


def brute_size(D, keep=20000):
    import twin_gpu as tg
    cp = tg.cupy()
    lo, hi = 10 ** (D - 1), 10 ** D
    lo += 1 - lo % 2
    total = (hi - lo + 1) // 2
    ps = [p for p in tm.small_primes(SCORE_TO) if p > 2]
    d_ps = cp.asarray(np.array(ps, np.uint32))
    d_off = cp.asarray(np.concatenate([[0], np.cumsum(ps)[:-1]]).astype(np.int32))
    d_tab = cp.asarray(np.concatenate([tm.log_factor_table(p).astype(np.float32) for p in ps]))
    chunk, cap = 1 << 27, 1 << 22
    counter = cp.zeros(1, cp.uint32)
    out_k, out_s = cp.empty(cap, cp.uint32), cp.empty(cap, cp.float32)
    best_a, best_s = np.zeros(0, np.int64), np.zeros(0, np.float32)
    thr = -1e9
    t0 = time.perf_counter()
    for start in range(0, total, chunk):
        if stop_requested():
            break
        n = min(chunk, total - start)
        base = lo + 2 * start
        rbase = cp.asarray(np.array([base % p for p in ps], np.uint32))
        while True:
            counter[0] = 0
            tg.kernel("brute")(((n + 255) // 256,), (256,), (rbase, d_ps, d_off, d_tab, np.int32(len(ps)), np.uint32(n),
                                                            np.float32(thr), counter, np.uint32(cap), out_k, out_s))
            m = int(counter[0])
            if m <= cap:
                break
            thr = float(cp.sort(out_s)[-keep])
        if m:
            a = base + 2 * cp.asnumpy(out_k[:m]).astype(np.int64)
            best_a = np.concatenate([best_a, a])
            best_s = np.concatenate([best_s, cp.asnumpy(out_s[:m])])
            if len(best_s) > keep:
                o = np.argsort(best_s)[::-1][:keep]
                best_a, best_s = best_a[o], best_s[o]
                thr = float(best_s[-1])
    o = np.argsort(best_s)[::-1]
    return [int(x) for x in best_a[o]], time.perf_counter() - t0, total


_PR = None


def primes_1e8():
    global _PR
    if _PR is None:
        _PR = tm.odd_primes(10 ** 8)
    return _PR


def refine(s, cands, final=5):
    """cands: (u1, u2, wrap) in first-pass order. The best `final` with C2 to 10^6, 10^7, 10^8 (and C(A), C(A+2))."""
    odd = primes_1e8()
    i6, i7 = int(np.searchsorted(odd, 10 ** 6)), int(np.searchsorted(odd, 10 ** 7))
    u1 = np.array([c[0] for c in cands], np.int64)
    u2 = np.array([c[1] for c in cands], np.int64)
    wr = np.array([c[2] for c in cands], np.uint8)
    l6 = s.logsums(u1, u2, wr, odd[:i6])
    top = np.argsort(l6[:, 0])[::-1][:400]
    l7 = l6[top] + s.logsums(u1[top], u2[top], wr[top], odd[i6:i7])
    top2 = np.argsort(l7[:, 0])[::-1][:40]
    sel = top[top2]
    l8 = l7[top2] + s.logsums(u1[sel], u2[sel], wr[sel], odd[i7:])
    out = []
    for k in np.argsort(l8[:, 0])[::-1][:final]:
        idx = sel[k]
        a = s.value(u1[idx], u2[idx], wr[idx])
        w = [int(tm.omega_table(p)[a % p]) for p in tm.small_primes(60)[1:]]
        out.append({"A": str(a), "digits": len(str(a)), "C2_1e6": float(np.exp(l6[idx, 0])),
                    "C2_1e7": float(np.exp(l7[top2[k], 0])), "C2_1e8": float(np.exp(l8[k, 0])),
                    "C_A_1e8": float(np.exp(l8[k, 1])), "C_A2_1e8": float(np.exp(l8[k, 2])),
                    "w_at_3_to_59": w})
    return out


def digits_filter(s, kept, D, limit=20000):
    u1, u2, wr, sc = kept
    lo, hi = 10 ** (D - 1), 10 ** D
    out = []
    for k in np.argsort(sc)[::-1]:
        a = s.value(u1[k], u2[k], wr[k])
        if lo <= a < hi:
            out.append((int(u1[k]), int(u2[k]), int(wr[k])))
            if len(out) >= limit:
                break
    return out


def run_size(D, minutes, d, store, seed0=0, v2=False):
    import twin_gpu as tg
    t0 = time.perf_counter()
    if D <= 12:
        cands, secs, total = brute_size(D)
        r = tg.refiner()
        best = refine(r, [r.split(a) for a in cands]) if cands else []
        rec = {"method": "every odd A of this size", "candidates_scored": total, "card_seconds": round(secs, 1),
               "complete": not stop_requested()}
    elif D <= 19:
        s = build(D, minutes)
        kept = s.run(keep_all=True, progress=False, cap=1 << 25, stop=stop_requested)
        cands = digits_filter(s, kept, D)
        best = refine(s, cands) if cands else []
        rec = {"method": "sweep", "config": s.cfg, "pairings_total": s.pairings, "pairings_done": s.done_pairs,
               "complete": s.complete, "survivors": s.survivors, "with_D_digits_refined": len(cands),
               "card_seconds": round(s.sieve_s, 1)}
    else:
        end = time.perf_counter() + minutes * 60
        best, seeds, pdone, surv, card = [], 0, 0, 0, 0.0
        forced = config(D, minutes)["forced"]
        total, all_done = None, False
        while True:
            left = (end - time.perf_counter()) / 60
            if (seeds and left <= 0.05) or stop_requested():
                break
            choice = None
            if v2:
                choice, total = combo_choice(D, forced, seeds)
                if choice is None:
                    all_done = True                       # every combination searched completely
                    break
            s = build(D, max(left, 0.05), seed=seed0 + seeds, choice=choice)
            kept = s.run(keep_top=300, progress=False, cap=1 << 25, minutes=max(left, 0.05), stop=stop_requested)
            cands = digits_filter(s, kept, D)
            for b in (refine(s, cands) if cands else []):
                b["seed"] = seed0 + seeds
                b["forced_residues"] = {str(p): int(b["A"]) % p for p in forced}
                best.append(b)
            seeds += 1
            pdone, surv, card = pdone + s.done_pairs, surv + s.survivors, card + s.sieve_s
            if not s.complete:
                break
        best.sort(key=lambda b: -b["C2_1e8"])
        seen = set()                                   # seeds can repeat a combination (few at 20-27 digits),
        best = [b for b in best if not (b["A"] in seen or seen.add(b["A"]))][:5]   # so keep 5 different A
        rec = {"method": "forced", "config": s.cfg, "seeds": seeds, "first_seed": seed0, "pairings_done": pdone,
               "last_seed_complete": s.complete, "survivors": surv, "card_seconds": round(card, 1),
               "version": 2 if v2 else 1}
        if v2:
            rec.update(combinations=total, every_combination_complete=all_done)
    rec.update(best=best, total_seconds=round(time.perf_counter() - t0, 1))
    store[str(D)] = rec
    save(d)
    b = best[0] if best else None
    print(f"{D:>3} digits: " + (f"C2 = {b['C2_1e8']:.5f}  (C(A) {b['C_A_1e8']:.4f}, C(A+2) {b['C_A2_1e8']:.4f})  "
                               f"A = {b['A']}" if b else "nothing found") + f"   [{rec['method']}, {rec['total_seconds']:.0f}s]",
          flush=True)
    return rec


def run(D1, D2, minutes, seed=None, v2=False):
    if os.path.exists(STOP_FILE):
        os.remove(STOP_FILE)
    os.makedirs(_paths.RESULTS, exist_ok=True)
    with open(LOCK_FILE, "w") as f:
        f.write(str(os.getpid()))
    try:
        _run(D1, D2, minutes, seed, v2)
    finally:
        if os.path.exists(LOCK_FILE):
            os.remove(LOCK_FILE)


def _run(D1, D2, minutes, seed=None, v2=False):
    d = load()
    ver = 2 if v2 else 1
    if v2:
        tag = "v2" if seed is None else f"v2seed{seed}"
        store = d.setdefault("runs", {}).setdefault(tag, {})
    elif seed is None:
        store, tag = d["sizes"], "main"
    else:
        tag = f"seed{seed}"
        store = d.setdefault("runs", {}).setdefault(tag, {})
    d.setdefault("run_settings", {})[tag] = dict(minutes=minutes, seed=seed or 0, sizes=[D1, D2], version=ver)
    save(d)
    ledger(f"version {ver}  run {tag}  sizes {D1}-{D2}  minutes={minutes}  first seed {seed or 0}")
    print(f"version {ver}, run {tag}: sizes {D1} to {D2}, {minutes} min a size from 20 digits", flush=True)
    for D in range(D1, D2 + 1):
        if stop_requested():
            print("stopped (Stop pressed)", flush=True)
            ledger(f"run {tag}: stopped by the user before {D} digits")
            break
        if str(D) in store:
            continue
        run_size(D, minutes, d, store, seed0=seed or 0, v2=v2)
    else:
        ledger(f"run {tag}: finished sizes {D1}-{D2}")


# ------------------------------------------------------------------ direct count ----------
def count(n_max=100_000):
    d = load()
    recs = [r for r in d["sizes"].values() if r.get("best")]       # every run's best A at each size
    recs += [r for store in d.get("runs", {}).values() for r in store.values() if r.get("best")]
    jobs = sorted({(int(r["best"][0]["A"]), n_max) for r in recs})
    with Pool(max(1, (os.cpu_count() or 2) - 1)) as pool:
        res = {a: (c, s) for a, c, s in pool.imap_unordered(tm.count_job, jobs)}
    for r in recs:
        b = r["best"][0]
        c, s = res[int(b["A"])]
        exp = 4 * b["C2_1e8"] * s
        b.update(twins_n_below=n_max, twins_found=c, twins_expected=round(exp, 1),
                 C2_from_count=c / (4 * s), count_z=(c - exp) / math.sqrt(exp))
    save(d)
    print(f"counted {len(jobs)} sizes")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["plan"]:
        plan(*(int(x) for x in a[1:3])) if len(a) >= 3 else plan()
    elif a[:1] == ["run"] and len(a) >= 3:
        sd, v2 = None, "--v2" in a
        if v2:
            a.remove("--v2")
        if "--seed" in a:
            i = a.index("--seed")
            sd = a[i + 1]
            del a[i:i + 2]
            sd = new_seed() if sd == "new" else int(sd)
        run(int(a[1]), int(a[2]), float(a[3]) if len(a) > 3 else 2.0, seed=sd, v2=v2)
    elif a[:1] == ["count"]:
        count(int(a[1]) if len(a) > 1 else 100_000)
    else:
        print(__doc__)
