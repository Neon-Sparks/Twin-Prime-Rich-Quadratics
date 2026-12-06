"""Twin values of n^2 + n + A: the constant, the residue tables and the checks. Processor only (no graphics card).

For odd A the two values f(n) = n^2 + n + A and f(n) + 2 are always odd. For an odd prime p let
    chi1 = (D1 / p),  chi2 = (D2 / p),   D1 = 1 - 4A,  D2 = D1 - 8 = 1 - 4(A + 2)      (Legendre symbols, 0 if p | D)
f has 1 + chi1 roots mod p, f + 2 has 1 + chi2, and the two sets of roots never meet (their difference is 2), so
    w(p) = 2 + chi1 + chi2         n mod p for which p divides f(n) * (f(n) + 2).
The twin constant (Bateman–Horn, normalised so that two random odd numbers of the same size give 1) is
    C2(A) = product over odd p of (1 - w/p) / (1 - 1/p)^2,
and the number of n < N with both values prime is expected to be about 4 * C2(A) * sum 1/(ln f(n) * ln(f(n) + 2)).
w = p is possible only at p = 3 (then one of the two values is always divisible by 3, so C2 = 0).

The single constant of the earlier project is C(A) = product over odd p of (1 - chi1/(p - 1)), and
    C2(A) = C(A) * C(A + 2) * R(A),   R(A) = product over odd p of  1 - (1 + chi1)(1 + chi2) / ((p - 1 - chi1)(p - 1 - chi2)),
where R converges absolutely (each factor is 1 - O(1/p^2), and exactly 1 whenever chi1 or chi2 is -1). This is how
twin_verify.py turns the single-quadratic proven intervals and class numbers into twin ones.

  python software/twin_math.py A [A ...]     C2, C(A), C(A+2), R and a direct count for each A
"""
import math
import sys

import numpy as np

IMPOSSIBLE = -1.0e6          # log factor used for w >= p (C2 = 0): any sum containing it ranks last


# ------------------------------------------------------------------ primes ----------
def small_primes(limit):
    """Primes below limit, as a list of Python ints."""
    s = np.ones(max(limit, 2), bool)
    s[:2] = False
    for i in range(2, int(limit ** 0.5) + 1):
        if s[i]:
            s[i * i::i] = False
    return [int(p) for p in np.nonzero(s)[0]]


def primes_upto(limit):
    """Primes <= limit as a uint32 array (2 included)."""
    s = np.ones(limit + 1, bool)
    s[:2] = False
    s[4::2] = False
    for i in range(3, int(limit ** 0.5) + 1, 2):
        if s[i]:
            s[i * i::2 * i] = False
    return np.nonzero(s)[0].astype(np.uint32)


_ODD = {}


def odd_primes(limit):
    """Odd primes below limit (cached uint32 array)."""
    if limit not in _ODD:
        pr = primes_upto(limit)
        _ODD[limit] = pr[(pr > 2) & (pr < limit)]
    return _ODD[limit]


# ------------------------------------------------------------------ one prime at a time ----------
def legendre(d, p):
    d %= p
    if d == 0:
        return 0
    return 1 if pow(d, (p - 1) // 2, p) == 1 else -1


def omega(a, p):
    """Number of n mod p with p | f(n)(f(n)+2), f = n^2 + n + a (direct count; used to check the formula)."""
    return sum(1 for n in range(p) if ((n * n + n + a) * (n * n + n + a + 2)) % p == 0)


def chi_tables(p):
    """(chi1, chi2) over a mod p, as int arrays."""
    r = np.arange(p, dtype=np.int64)
    sq = np.zeros(p, bool)
    sq[(r * r) % p] = True
    d1 = (1 - 4 * r) % p
    d2 = (d1 - 8) % p
    leg = lambda d: np.where(d == 0, 0, np.where(sq[d], 1, -1))  # noqa: E731
    return leg(d1), leg(d2)


def omega_table(p):
    """w over a mod p. p = 2: 0 for odd a, 2 for even a (both values even)."""
    if p == 2:
        return np.array([2, 0])
    c1, c2 = chi_tables(p)
    return 2 + c1 + c2


def w_min(p):
    w = omega_table(p)
    return int(w.min())


def best_table(p):
    """Boolean over a mod p: a gives the smallest possible w at p (the 'best class'). p = 2: odd a."""
    w = omega_table(p)
    return w == w.min()


def log_factor_table(p):
    """log((1 - w/p) / (1 - 1/p)^2) over a mod p, float64; IMPOSSIBLE where w >= p. p = 2 gives 0 for odd a
    (the factor for 2 is left out of C2, which compares with random odd numbers)."""
    if p == 2:
        return np.array([IMPOSSIBLE, 0.0])
    w = omega_table(p).astype(np.float64)
    out = np.full(p, IMPOSSIBLE)
    ok = w < p
    out[ok] = np.log1p(-w[ok] / p) - 2 * math.log1p(-1 / p)
    return out


# ------------------------------------------------------------------ whole products ----------
def big_mod(value, primes):
    """value mod p for a Python int of any size and a uint32 array of primes (< 2^31)."""
    p = primes.astype(np.uint64)
    acc = np.zeros(len(p), np.uint64)
    power = np.ones(len(p), np.uint64)
    two32 = np.uint64(2 ** 32) % p
    v = int(value)
    neg = v < 0
    v = abs(v)
    while v:
        acc = (acc + np.uint64(v & 0xFFFFFFFF) % p * power) % p
        power = power * two32 % p
        v >>= 32
    if neg:
        acc = (p - acc) % p
    return acc


def legendre_vec(d, p):
    """Legendre symbols for uint64 arrays d (already reduced mod p) and p (odd primes < 2^31)."""
    e = (p - 1) >> np.uint64(1)
    x = d.copy()
    r = np.ones_like(p)
    while np.any(e):
        odd = (e & np.uint64(1)).astype(bool)
        r = np.where(odd, r * x % p, r)
        x = x * x % p
        e = e >> np.uint64(1)
    return np.where(d == 0, 0, np.where(r == 1, 1, -1)).astype(np.int64)


def chis(A, limit):
    """(primes, chi1, chi2) over the odd primes below limit, for D1 = 1 - 4A and D2 = D1 - 8."""
    pr = odd_primes(limit)
    p = pr.astype(np.uint64)
    d1 = big_mod(1 - 4 * int(A), pr)
    d2 = big_mod(1 - 4 * (int(A) + 2), pr)
    return pr, legendre_vec(d1, p), legendre_vec(d2, p)


def constants(A, limit=10 ** 7):
    """Products over the odd primes below limit: twin C2, single C(A), single C(A+2) and R."""
    pr, c1, c2 = chis(A, limit)
    p = pr.astype(np.float64)
    w = 2 + c1 + c2
    if np.any(w >= p):
        twin = 0.0
    else:
        twin = math.exp(float(np.sum(np.log1p(-w / p) - 2 * np.log1p(-1 / p))))
    s1 = math.exp(float(np.sum(np.log1p(-c1 / (p - 1)))))
    s2 = math.exp(float(np.sum(np.log1p(-c2 / (p - 1)))))
    with np.errstate(divide="ignore", invalid="ignore"):
        lr = np.log1p(-(1 + c1) * (1 + c2) / ((p - 1 - c1) * (p - 1 - c2)))
    rr = 0.0 if not np.all(np.isfinite(lr)) else math.exp(float(np.sum(lr)))
    return {"C2": twin, "C_A": s1, "C_A2": s2, "R": rr, "primes_below": limit}


def r_tail_bound(limit):
    """Upper bound on |log| of the factors of R left out above `limit`: each is at least 1 - 4/(p-2)^2, so the sum is
    below 4 * 1.05 * sum_{n > limit} 1/n^2 / ... ; we use 5/limit, generous (the true value is ~ 4/(limit ln limit))."""
    return 5.0 / limit


# ------------------------------------------------------------------ direct count ----------
MR12 = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def is_prime(n):
    """BPSW via gmpy2 when available (no known counterexample; exact below 2^64), else Miller–Rabin with 12 bases
    (exact below 3.3e24)."""
    try:
        import gmpy2
        return bool(gmpy2.is_strong_bpsw_prp(gmpy2.mpz(n))) if n > 37 else n in MR12
    except ImportError:
        pass
    if n < 2:
        return False
    for p in MR12:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in MR12:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def count_twins(A, n_max=100_000, n_min=1):
    """(twin pairs found, expected sum) for n_min <= n < n_max; expected count = 4 * C2 * expected sum."""
    A = int(A)
    found, s = 0, 0.0
    for n in range(n_min, n_max):
        f = n * n + n + A
        s += 1.0 / (math.log(f) * math.log(f + 2))
        if is_prime(f) and is_prime(f + 2):
            found += 1
    return found, s


def count_job(job):
    a, n_max = job
    c, s = count_twins(a, n_max)
    return a, c, s


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        A = int(arg)
        c = constants(A)
        found, s = count_twins(A)
        pred = 4 * c["C2"] * s
        print(f"A = {A}: C2 = {c['C2']:.5f}  (C(A) = {c['C_A']:.5f}, C(A+2) = {c['C_A2']:.5f}, R = {c['R']:.5f})  "
              f"twin values n < 100,000: {found:,}, predicted {pred:,.0f}, random odd pairs {4 * s:,.0f}")
