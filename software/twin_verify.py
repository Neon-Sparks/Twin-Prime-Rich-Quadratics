"""Proven ranges and exact values for the best twin constants, built from the single-quadratic tools.

    C2(A) = C(A) * C(A+2) * R(A),   R(A) = product over odd p of 1 - (1 + chi1)(1 + chi2) / ((p - 1 - chi1)(p - 1 - chi2))

Every factor of R is at most 1 and at least 1 - 4/(p-2)^2, so R to 10^8 is within 5e-8 (relative) of the true R, from
above. C(A) and C(A+2) are single constants of n^2 + n + A and n^2 + n + A + 2, for which the earlier project has
  interval  te Riele and Williams (2003) formula (3-2) with T = 5 * 10^8: a proven range, assuming the Riemann
            hypothesis for L(s, chi_D) (reported proven, Lean, 20 November 2026)        (graphics card)
  exact     the class number formula with PARI's quadclassunit (assumes GRH), up to about 36 digits    (processor)
Both tools come from the earlier project and are kept here as software/bach_bound.py and software/certify.py; each
runs in its own process.

  python software/twin_verify.py interval      proven range for every best A (the card; run when no search is running)
  python software/twin_verify.py exact [MAXD]  exact C2 from two class numbers for every best A up to MAXD digits (36)
  python software/twin_verify.py finalists [MAXD] [--run v2]
                                               test T4: exact C2 for every finalist of each size up to MAXD; with
                                               --run v2, for run 2 at the sizes where it beat run 1
Results: results/twin_verified.json, keyed by A; results/twin_finalists.json and results/twin_finalists_v2.json.
"""
import datetime
import json
import math
import os
import subprocess
import sys

import _paths
import twin_math as tm

OUT = os.path.join(_paths.RESULTS, "twin_verified.json")
FINAL = os.path.join(_paths.RESULTS, "twin_finalists.json")
R_LIMIT = 10 ** 8

INTERVAL_HELPER = r'''
import json, sys
sys.path.insert(0, sys.argv[1])
import cupy as cp
import bach_bound as bb
T = 5 * 10 ** 8
primes = bb.primes_upto(10 ** 9)
primes = primes[primes < 2 * T]
pg = cp.asarray(primes)
w = bb.Weights(T, primes)
for a in json.loads(sys.stdin.read()):
    r = bb.interval(int(a), T, primes, pg, w)
    print(json.dumps({"A": str(a), "C_low": r["C_low"], "C_high": r["C_high"], "C_estimate": r["C_estimate"]}), flush=True)
'''

EXACT_HELPER = r'''
import json, sys
try:
    import ctypes
    k = ctypes.windll.kernel32
    k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)     # below normal: never slows a search
except Exception:
    pass
sys.path.insert(0, sys.argv[1])
from cypari import pari
pari.allocatemem(10 ** 9)
import certify
for a in json.loads(sys.stdin.read()):
    r = certify.certify(int(a), check_small=True)
    print(json.dumps({"A": str(a), "h": r["h"], "C_exact": r["C_class_number"], "seconds": r["seconds"]}), flush=True)
'''


def load():
    return json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}


def save(v):
    os.makedirs(_paths.RESULTS, exist_ok=True)
    with open(OUT + ".tmp", "w", encoding="utf-8") as f:
        json.dump(v, f, indent=1)
    os.replace(OUT + ".tmp", OUT)


def helper(code, values):
    """Run one of the helpers in its own process (bach_bound.py and certify.py in software/); one dict per value."""
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    here = os.path.dirname(os.path.abspath(__file__))
    p = subprocess.Popen([sys.executable, "-c", code, here], cwd=here, stdin=subprocess.PIPE,
                         stdout=subprocess.PIPE, text=True, env=env)
    p.stdin.write(json.dumps([str(v) for v in values]))
    p.stdin.close()
    for line in p.stdout:
        line = line.strip()
        if line.startswith("{"):
            yield json.loads(line)
    if p.wait() != 0:
        raise RuntimeError("helper failed")


def best_list(maxd=None):
    import twin_record as tr
    return [(D, b) for D, b in tr.build().items() if maxd is None or D <= maxd]


def interval():
    v = load()
    todo = [(D, b) for D, b in best_list() if "C2_low" not in v.get(b["A"], {})]
    if not todo:
        print("nothing to verify")
        return
    vals = []
    for _, b in todo:
        vals += [int(b["A"]), int(b["A"]) + 2]
    single = {r["A"]: r for r in helper(INTERVAL_HELPER, vals)}
    bad = 0
    for D, b in todo:
        a = int(b["A"])
        r = tm.constants(a, R_LIMIT)["R"]
        s1, s2 = single[str(a)], single[str(a + 2)]
        lo = s1["C_low"] * s2["C_low"] * r * math.exp(-tm.r_tail_bound(R_LIMIT))
        hi = s1["C_high"] * s2["C_high"] * r
        est = b["C2_1e8"]
        inside = lo <= est <= hi
        bad += not inside
        e = v.setdefault(b["A"], {})
        e.update(digits=D, C2_low=lo, C2_high=hi, C2_estimate_1e8=est, estimate_inside=inside,
                 half_width_percent=round(50 * (hi - lo) / ((hi + lo) / 2), 4), R_to_1e8=r,
                 single_A=[s1["C_low"], s1["C_high"]], single_A2=[s2["C_low"], s2["C_high"]],
                 method="C2 = C(A) C(A+2) R; C by te Riele and Williams (2003) formula (3-2), T = 5e8",
                 assumption="Riemann hypothesis for L(s, chi_D1) and L(s, chi_D2)", date=datetime.date.today().isoformat())
        save(v)
        print(f"{D:>3} digits: {lo:.5f} < C2 < {hi:.5f}  (estimate {est:.5f}{'' if inside else ' OUTSIDE'})", flush=True)
    print(f"DONE {len(todo)}; {bad} outside")


def exact(maxd=36):
    v = load()
    todo = [(D, b) for D, b in best_list(maxd) if "C2_exact" not in v.get(b["A"], {})]
    if not todo:
        print("nothing to do")
        return
    vals = []
    for _, b in todo:
        vals += [int(b["A"]), int(b["A"]) + 2]
    got = {}
    for r in helper(EXACT_HELPER, vals):
        got[r["A"]] = r
        a = int(r["A"])
        for D, b in todo:                         # finish a size as soon as both of its class numbers are in
            x = int(b["A"])
            if str(x) in got and str(x + 2) in got and "C2_exact" not in v.get(b["A"], {}):
                rr = tm.constants(x, R_LIMIT)["R"]
                c2 = got[str(x)]["C_exact"] * got[str(x + 2)]["C_exact"] * rr
                e = v.setdefault(b["A"], {})
                e.update(digits=D, C2_exact=c2, h_A=got[str(x)]["h"], h_A2=got[str(x + 2)]["h"],
                         exact_method="class numbers (PARI quadclassunit, GRH) of D1 = 1-4A and D2 = D1-8, times R to 1e8")
                if "C2_low" in e:
                    e["exact_inside"] = e["C2_low"] <= c2 <= e["C2_high"]
                save(v)
                print(f"{D:>3} digits: C2 = {c2:.7f} exact (h = {got[str(x)]['h']:,} and {got[str(x + 2)]['h']:,})",
                      flush=True)
        del a
    print("DONE")


def _summarise(D, entry, sizes):
    """Once every different finalist of a size has its exact value: is the winner, and the order, the same?"""
    fs = entry["finalists"]
    if "winner_same" in entry or len(fs) < len({e["A"] for e in sizes[D]["best"]}):
        return
    by8 = sorted(fs, key=lambda e: -e["C2_1e8"])
    byx = sorted(fs, key=lambda e: -e["C2_exact"])
    entry.update(winner_same=by8[0]["A"] == byx[0]["A"],
                 order_same=[e["A"] for e in by8] == [e["A"] for e in byx],
                 largest_rel_diff=max(abs(e["rel_diff"]) for e in fs),
                 exact_winner=byx[0]["A"], exact_winner_C2=byx[0]["C2_exact"])
    print(f"{D:>3} digits: winner {'kept' if entry['winner_same'] else 'CHANGED to ' + byx[0]['A']}"
          f" (exact C2 {byx[0]['C2_exact']:.7f}); order of {len(fs)} "
          f"{'same' if entry['order_same'] else 'changed'}; largest difference "
          f"{100 * entry['largest_rel_diff']:.4f}%", flush=True)


def _save_final(res, path=None):
    path = path or FINAL
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1)
    os.replace(path + ".tmp", path)


def finalists(maxd=36, run=None):
    """Test T4: exact C2 for each size's finalists (up to 5 different A), so near-ties are settled.
    run=None: the main run (results/twin_finalists.json). run="v2": run 2, only at sizes where it beat the main run
    (results/twin_finalists_v2.json)."""
    import twin_digits as td
    d = td.load()
    path = FINAL if run is None else FINAL.replace(".json", f"_{run}.json")
    if run is None:
        sizes = d.get("sizes", {})
    else:
        main, store = d.get("sizes", {}), d.get("runs", {}).get(run, {})
        sizes = {D: r for D, r in store.items() if r.get("best") and D in main and main[D].get("best")
                 and r["best"][0]["C2_1e8"] > main[D]["best"][0]["C2_1e8"] + 1e-12}
    res = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    todo = []
    for D, rec in sorted(sizes.items(), key=lambda kv: int(kv[0])):
        if int(D) > maxd or not rec.get("best"):
            continue
        done = {e["A"] for e in res.get(D, {}).get("finalists", []) if "C2_exact" in e}
        for b in rec["best"]:
            if b["A"] not in done and b["A"] not in {t["A"] for _, t in todo}:
                todo.append((D, b))
    if todo:
        vals = []
        for _, b in todo:
            vals += [int(b["A"]), int(b["A"]) + 2]
        got = {}
        for r in helper(EXACT_HELPER, vals):
            got[r["A"]] = r
            for D, b in todo:
                x = int(b["A"])
                entry = res.setdefault(D, {"finalists": []})
                if str(x) in got and str(x + 2) in got and b["A"] not in {e["A"] for e in entry["finalists"]}:
                    rr = tm.constants(x, R_LIMIT)["R"]
                    c2 = got[str(x)]["C_exact"] * got[str(x + 2)]["C_exact"] * rr
                    entry["finalists"].append({"A": b["A"], "C2_1e8": b["C2_1e8"], "C2_exact": c2,
                                               "h_A": got[str(x)]["h"], "h_A2": got[str(x + 2)]["h"],
                                               "rel_diff": (b["C2_1e8"] - c2) / c2})
                    _summarise(D, entry, sizes)
                    _save_final(res, path)
    for D in sorted(res, key=int):                     # sizes whose finalists were all in already
        if D in sizes and int(D) <= maxd:
            _summarise(D, res[D], sizes)
    _save_final(res, path)
    print("DONE")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["interval"]:
        interval()
    elif a[:1] == ["finalists"]:
        run = a[a.index("--run") + 1] if "--run" in a else None
        a = [x for i, x in enumerate(a) if x != "--run" and (i == 0 or a[i - 1] != "--run")]
        finalists(int(a[1]) if len(a) > 1 else 36, run)
    elif a[:1] == ["exact"]:
        exact(int(a[1]) if len(a) > 1 else 36)
    else:
        print(__doc__)
