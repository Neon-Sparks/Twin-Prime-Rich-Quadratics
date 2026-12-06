"""Processor-only checks (no graphics card): the twin formula, the residue layout and the pairing logic.

  python tests/test_cpu.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "software"))
import twin_math as tm  # noqa: E402
import twin_gpu as tg  # noqa: E402
import twin_digits as td  # noqa: E402

ok = True


def check(name, cond, detail=""):
    global ok
    ok &= bool(cond)
    print(f"[{'ok' if cond else 'FAIL'}] {name} {detail}")


# 1. w(p) = 2 + chi1 + chi2 against a direct count of roots, every a mod p, p < 200
bad = sum(tm.omega(a, p) != tm.omega_table(p)[a] for p in tm.small_primes(200)[1:] for a in range(p))
check("w(p) formula vs direct count, p < 200", bad == 0, f"({bad} mismatches)")

# 2. C2 = C(A) * C(A+2) * R, and the constant of A = 41 against an independent plain-Python product
for A in (41, 9167, 46127, 10 ** 30 + 7):
    c = tm.constants(A, 10 ** 6)
    check(f"C2 = C(A) C(A+2) R for A = {A}", abs(c["C2"] - c["C_A"] * c["C_A2"] * c["R"]) < 1e-9 * max(c["C2"], 1e-300))
s = 0.0
for p in tm.small_primes(10 ** 5)[1:]:
    w = tm.omega(41, p) if p < 50 else 2 + tm.legendre(1 - 164, p) + tm.legendre(1 - 172, p)
    s += math.log((1 - w / p) / (1 - 1 / p) ** 2)
check("C2(41) to 1e5: vectorised vs plain", abs(math.exp(s) - tm.constants(41, 10 ** 5)["C2"]) < 1e-9)

# 3. the layout: pairing + filtering in plain Python equals the direct list, for sweeps and forced progressions
cases = [("sweep", tg.Layout([2, 3, 5, 7, 41], [37, 43], [47, 53], label="c1")),
         ("forced", tg.Layout([29], [17, 19, 23], [37, 41], forced=[2, 3, 5, 7, 11, 13], g1_outer=[31], seed=3,
                              label="c2")),
         ("forced, 5 left out", tg.Layout([29], [17, 19, 23], [5, 37, 41], forced=[2, 3, 7, 11, 13], g1_outer=[31],
                                          seed=4, label="c3"))]
for name, L in cases:
    em, br = L.emulate(), L.brute()
    check(f"layout [{name}]: emulated pairing = direct list", em == br and len(br) > 20,
          f"({L.pairings:,} pairings, {len(em):,} candidates)")
    good = all(L.value(*L.split(a)) == a for a in br)
    check(f"layout [{name}]: split/value round trip", good)
    covered = [p for p in L.forced + L.g1 + L.g1_outer + L.g2 + L.qs + L.sp if p > 2]
    worst = max(abs(L.score_py(a) - sum(float(tm.log_factor_table(p)[a % p]) for p in covered)) for a in br)
    check(f"layout [{name}]: constant base is right (every candidate in the best class)", worst < 1e-9,
          f"(worst {worst:.1e})")
    odd = all(a % 2 == 1 for a in br) if 2 in L.forced + L.g1 + L.g2 else True
    check(f"layout [{name}]: every candidate odd", odd)

# 4. every configuration from 1 to 150 digits is valid for the engine (no card needed)
problems = []
for D in range(13, 151):
    c = td.config(D)
    try:
        lay_primes = c["forced"] + c["g1"] + c["outer"] + c["g2"] + c["masks"]
        assert len(set(lay_primes)) == len(lay_primes), "prime used twice"
        assert c["masks"][-1] == max(lay_primes), "last filter is not the largest prime"
        assert math.prod(c["g1"] + c["outer"]) < 2 ** 62 and math.prod(c["g2"]) < 2 ** 40, "group product too big"
        LM = math.prod(c["forced"]) * math.prod(c["g1"] + c["outer"] + c["g2"])
        assert LM > 10 ** (D - 1), "progression cannot reach D digits"
    except AssertionError as e:
        problems.append((D, str(e)))
check("configurations 13 to 150 digits", not problems, str(problems[:5]))

# 5. version 2: a chosen combination of forced classes gives exactly those residues, and the layout is still right
ch = {p: td.best_classes(p)[-1] for p in [2, 3, 5, 7, 11, 13]}
L = tg.Layout([29], [17, 19, 23], [37, 41], forced=[2, 3, 5, 7, 11, 13], g1_outer=[31], label="c4", choice=ch)
em, br = L.emulate(), L.brute()
check("version 2 layout: emulated pairing = direct list", em == br and len(br) > 20, f"({len(br):,} candidates)")
check("version 2 layout: every candidate has the chosen forced residues",
      all(a % p == r for a in br for p, r in ch.items()))

# 6. version 2 combinations: every one used once, none repeated, the class at 5 alternating as planned
bad = []
for D in range(20, 76):
    forced = td.config(D)["forced"]
    lists = {p: td.best_classes(p) for p in forced}
    total = math.prod(len(v) for v in lists.values())
    n = min(total, 3000)
    seen = set()
    for j in range(n):
        c, t = td.combo_choice(D, forced, j)
        if t != total or c is None or set(c) != set(forced) or any(c[p] not in lists[p] for p in forced):
            bad.append((D, j, "bad choice")); break
        if c[5] != lists[5][(j + D % 2) % 2]:
            bad.append((D, j, "class at 5")); break
        seen.add(tuple(sorted(c.items())))
    if len(seen) != n:
        bad.append((D, "repeat"))
    if total <= 3000 and td.combo_choice(D, forced, total)[0] is not None:
        bad.append((D, "does not stop"))
starts = {D: td.combo_choice(D, td.config(D)["forced"], 0)[0] for D in (40, 42)}
check("version 2 combinations, 20 to 75 digits: no repeats, all used, class at 5 as planned", not bad, str(bad[:4]))
check("version 2: the first combination differs between sizes (40 vs 42 digits)",
      {p: v for p, v in starts[40].items() if p in starts[42]} != {p: v for p, v in starts[42].items() if p in starts[40]})

print("CPU CHECKS", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
