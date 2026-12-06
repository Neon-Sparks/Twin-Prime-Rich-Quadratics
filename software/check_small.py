"""Test T3 (i): the exhaustive sizes 1 to 6 digits, recomputed in plain numpy on the processor (no card code).

For every odd A of the size, the twin constant to 10^4 is computed directly from the definition; the best 300 are then
taken to 10^5 and the winner is compared with the card's winner in results/twin_digits.json.

  python software/check_small.py [MAX_DIGITS]
"""
import json
import os
import sys

import numpy as np

import _paths
import twin_math as tm


def best_of_size(D):
    lo, hi = 10 ** (D - 1), 10 ** D
    A = np.arange(lo + (1 - lo % 2), hi, 2, dtype=np.int64)
    acc = np.zeros(len(A))
    for p in tm.small_primes(10 ** 4)[1:]:
        acc += tm.log_factor_table(p)[A % p]
    top = A[np.argsort(acc)[::-1][:300]]
    c = [(tm.constants(int(a), 10 ** 5)["C2"], int(a)) for a in top]
    return max(c)


def main(maxd=6):
    with open(os.path.join(_paths.RESULTS, "twin_digits.json"), encoding="utf-8") as f:
        card = json.load(f)["sizes"]
    ok = True
    for D in range(1, maxd + 1):
        c2, a = best_of_size(D)
        g = card.get(str(D), {}).get("best", [{}])[0].get("A")
        same = g == str(a)
        ok &= same
        print(f"{D} digits: processor winner A = {a} (C2 to 1e5 = {c2:.5f}); card winner {g} -> "
              f"{'same' if same else 'DIFFERENT'}")
    print("T3 (i)", "PASS" if ok else "FAIL")
    return ok


if __name__ == "__main__":
    sys.exit(0 if main(int(sys.argv[1]) if len(sys.argv) > 1 else 6) else 1)
