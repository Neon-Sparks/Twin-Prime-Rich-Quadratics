"""Graphics-card search for twin-rich quadratics: A such that n^2 + n + A and n^2 + n + A + 2 are often both prime.

The engine is the one from the single-quadratic project (prime-rich-quadratics, version 1), with the family changed:
  candidates   A = A0 + L*t, t = (M2*u1 + M1*u2) mod M, u1 and u2 from lists of admissible residues (Chinese remainder)
  admissible   at each group or filter prime p, A must be in the best class: w(p) = w_min(p) (twin_math.best_table);
               w_min is 0 for every odd prime except 3 and 5, where it is 1
  sieve        one bit vector per (filter prime, residue) over the sorted list U2; one thread per (u1, 64-bit word)
  score        sum of log((1 - w/p)/(1 - 1/p)^2) over the primes above the last filter prime and below 3000
  refine       the same sum over all odd primes to 10^6, 10^7, 10^8 (kernel twinsum, two Legendre symbols per prime),
               which also returns the single constants C(A) and C(A+2)

The layout (residue lists, tables, the value of each pairing) is built on the processor by `Layout`, which the
processor-only checks use; `Search` adds the graphics card. Nothing touches the card until a Search is made.

  python software/twin_gpu.py selftest      graphics-card checks against plain Python (needs the card)
"""
import math
import random
import sys
import time

import numpy as np

import _paths  # noqa: F401
import twin_math as tm

SCORE_P = 3000

_cp = None


def cupy():
    """Import CuPy on first use only, so that the processor-only parts never touch the graphics card."""
    global _cp
    if _cp is None:
        import warnings
        warnings.filterwarnings("ignore", message="CUDA path could not be detected")
        import cupy as cp
        _cp = cp
    return _cp


KERNELS = r'''
extern "C" __global__ void build_masks(const unsigned short* b, const unsigned char* allowed,
        const int* rowoff, const int* qs, int K, int n2, int W, long long total,
        unsigned long long* masks) {
    long long idx = (long long)blockIdx.x * blockDim.x + threadIdx.x;
    if (idx >= total) return;
    int row = (int)(idx / W), w = (int)(idx % W);
    int k = 0;
    while (k + 1 < K && rowoff[k + 1] <= row) k++;
    int a = row - rowoff[k], q = qs[k];
    const unsigned short* bk = b + (long long)k * n2;
    const unsigned char* al = allowed + rowoff[k];
    unsigned long long v = 0;
    int j0 = w * 64;
    for (int bit = 0; bit < 64; bit++) {
        int j = j0 + bit;
        if (j >= n2) break;
        int r = a + bk[j];
        if (r >= q) r -= q;
        if (al[r]) v |= 1ULL << bit;
    }
    masks[idx] = v;
}

extern "C" __global__ void sieve(const unsigned long long* masks, const int* rowoff, const int* qs,
        const int* Mq, const unsigned short* a1, const int* thr, int K, int W, long long total,
        unsigned int* counter, unsigned int cap, int* out_i, int* out_j) {
    long long idx = (long long)blockIdx.x * blockDim.x + threadIdx.x;
    if (idx >= total) return;
    int i = (int)(idx / W), w = (int)(idx % W);
    int t = thr[i], tw = t >> 6;
    const unsigned short* a = a1 + (long long)i * K;
    unsigned long long v = ~0ULL;
    if (w < tw) {
        for (int k = 0; k < K; k++) {
            v &= masks[(long long)(rowoff[k] + a[k]) * W + w];
            if (!v) return;
        }
    } else if (w > tw) {
        for (int k = 0; k < K; k++) {
            int r = (int)a[k] - Mq[k];
            if (r < 0) r += qs[k];
            v &= masks[(long long)(rowoff[k] + r) * W + w];
            if (!v) return;
        }
    } else {
        unsigned long long low = (1ULL << (t & 63)) - 1ULL;
        for (int k = 0; k < K; k++) {
            int r = (int)a[k] - Mq[k];
            if (r < 0) r += qs[k];
            unsigned long long x = masks[(long long)(rowoff[k] + a[k]) * W + w];
            unsigned long long y = masks[(long long)(rowoff[k] + r) * W + w];
            v &= (x & low) | (y & ~low);
            if (!v) return;
        }
    }
    unsigned int n = (unsigned int)__popcll(v);
    unsigned int pos = atomicAdd(counter, n);
    while (v) {
        int bit = __ffsll((long long)v) - 1;
        v &= v - 1;
        if (pos < cap) { out_i[pos] = i; out_j[pos] = w * 64 + bit; }
        pos++;
    }
}

extern "C" __global__ void score(const int* out_i, const int* out_j, const long long* u1,
        const long long* u2, const int* thr, const int* sp, const int* c32, const int* m1p,
        const int* m2p, const int* Mp, const int* toff, const float* tab, int nsp, float base,
        int n, float* out) {
    int s = blockIdx.x * blockDim.x + threadIdx.x;
    if (s >= n) return;
    int i = out_i[s], j = out_j[s];
    unsigned long long U1 = (unsigned long long)u1[i], U2 = (unsigned long long)u2[j];
    unsigned int l1 = (unsigned int)U1, h1 = (unsigned int)(U1 >> 32);
    unsigned int l2 = (unsigned int)U2, h2 = (unsigned int)(U2 >> 32);
    int wrap = j >= thr[i];
    float acc = base;
    for (int k = 0; k < nsp; k++) {
        unsigned int p = (unsigned int)sp[k];
        unsigned int r1 = (l1 % p + (h1 % p) * (unsigned int)c32[k]) % p;
        unsigned int r2 = (l2 % p + (h2 % p) * (unsigned int)c32[k]) % p;
        unsigned int a = (r1 * (unsigned int)m2p[k] + r2 * (unsigned int)m1p[k]
                          + (wrap ? p - (unsigned int)Mp[k] : 0u)) % p;
        acc += tab[toff[k] + a];
    }
    out[s] = acc;
}

__device__ int legendre(unsigned long long d, unsigned long long p) {
    if (d == 0) return 0;
    unsigned long long e = (p - 1) >> 1, x = d, r = 1;
    while (e) { if (e & 1) r = r * x % p; x = x * x % p; e >>= 1; }
    return (r == 1) ? 1 : -1;
}

// For each candidate and chunk of primes: sums of log twin factor, log single factor of A, of A + 2. p < 2^27.
extern "C" __global__ void twinsum(const long long* u1, const long long* u2, const unsigned char* wrap,
        const unsigned int* ps, const unsigned int* m1p, const unsigned int* m2p,
        const unsigned int* Mp, const unsigned int* A0p, const unsigned int* Lp,
        int ncand, int nchunk, int chunk, int nprimes, double* out) {
    long long t = (long long)blockIdx.x * blockDim.x + threadIdx.x;
    if (t >= (long long)ncand * nchunk) return;
    int c = (int)(t / nchunk), ch = (int)(t % nchunk);
    unsigned long long U1 = (unsigned long long)u1[c], U2 = (unsigned long long)u2[c];
    int wr = wrap[c];
    double tw = 0.0, s1 = 0.0, s2 = 0.0;
    int end = (ch + 1) * chunk;
    if (end > nprimes) end = nprimes;
    for (int k = ch * chunk; k < end; k++) {
        unsigned long long p = ps[k];
        unsigned long long tm = ((U1 % p) * m2p[k] + (U2 % p) * m1p[k] + (wr ? p - Mp[k] : 0ULL)) % p;
        unsigned long long a = (A0p[k] + (unsigned long long)Lp[k] * tm) % p;
        unsigned long long d1 = (1ULL + 4ULL * (p - a)) % p;
        unsigned long long d2 = (d1 + p - (8ULL % p)) % p;
        int c1 = legendre(d1, p), c2 = legendre(d2, p);
        double w = 2.0 + c1 + c2, pd = (double)p;
        if (w >= pd) tw += -1.0e6; else tw += log1p(-w / pd) - 2.0 * log1p(-1.0 / pd);
        s1 += log1p(-(double)c1 / (pd - 1.0));
        s2 += log1p(-(double)c2 / (pd - 1.0));
    }
    out[3 * t] = tw; out[3 * t + 1] = s1; out[3 * t + 2] = s2;
}

// Every odd A = base + 2k in a block, scored by table; keeps those above thr.
extern "C" __global__ void brute(const unsigned int* rbase, const unsigned int* ps, const int* toff,
        const float* tab, int nps, unsigned int n, float thr, unsigned int* counter, unsigned int cap,
        unsigned int* out_k, float* out_s) {
    unsigned int k = blockIdx.x * blockDim.x + threadIdx.x;
    if (k >= n) return;
    float acc = 0.0f;
    for (int j = 0; j < nps; j++) {
        unsigned int p = ps[j];
        unsigned int r = (unsigned int)(((unsigned long long)rbase[j] + 2ULL * k) % p);
        acc += tab[toff[j] + r];
        if (acc < -1.0e5f) return;
    }
    if (acc > thr) {
        unsigned int pos = atomicAdd(counter, 1u);
        if (pos < cap) { out_k[pos] = k; out_s[pos] = acc; }
    }
}
'''

_mod = None
_fn = {}


def kernel(name):
    global _mod
    cp = cupy()
    if _mod is None:
        _mod = cp.RawModule(code=KERNELS)
    if name not in _fn:
        _fn[name] = _mod.get_function(name)
    return _fn[name]


def grid(total, block=256):
    return ((int(total) + block - 1) // block,), (block,)


def prod(xs):
    out = 1
    for x in xs:
        out *= x
    return out


# ------------------------------------------------------------------ the layout (processor) ----------
class Layout:
    """Everything about a search that does not need the card: residue lists, tables, values of pairings."""

    def __init__(self, g1, g2, masks, forced=(), g1_outer=(), seed=0, label="", choice=None):
        """choice: optional {forced prime: residue}, a best class for each forced prime (version 2 of the search);
        without it each forced prime gets a best class drawn at random from `seed` (version 1)."""
        self.label = label
        self.g1, self.g2, self.g1_outer = list(g1), list(g2), list(g1_outer)
        self.qs, self.forced = list(masks), list(forced)
        self.seed = seed
        self.L = prod(self.forced)
        self.A0 = 0
        rng = random.Random(seed)
        mod = 1
        self.choice = dict(choice) if choice else None
        for p in self.forced:                       # one best-class residue per forced prime, glued by CRT
            if self.choice:
                r = self.choice[p] % p
                assert self.best_a(p)[r], f"{r} is not a best class mod {p}"
            else:
                r = rng.choice([a for a in range(p) if self.best_a(p)[a]])
            self.A0 += mod * ((r - self.A0) * pow(mod, -1, p) % p)
            mod *= p
        self.M1 = prod(self.g1 + self.g1_outer)
        self.M2 = prod(self.g2)
        self.M = self.M1 * self.M2
        assert self.M1 < 2 ** 62 and self.M2 < 2 ** 40, (self.M1, self.M2)
        everything = self.forced + self.g1 + self.g1_outer + self.g2 + self.qs
        assert len(set(everything)) == len(everything), "a prime is used twice"
        top = max(everything)
        assert self.qs[-1] == top and top < 65536
        self.sp = [p for p in tm.small_primes(max(SCORE_P, top + 200)) if p > top]
        # every candidate is in the best class at each of these primes, so their factor is a known constant
        self.base = sum(float(tm.log_factor_table(p)[self.best_a(p)][0]) for p in everything if p > 2)
        t0 = time.perf_counter()
        self.u1_base = self.classes(self.g1, self.M1, self.M2)
        self.outer = self.classes(self.g1_outer, self.M1, self.M2) if self.g1_outer else np.zeros(1, np.int64)
        self.u2 = self.classes(self.g2, self.M2, self.M1)
        self.n_in, self.n2 = len(self.u1_base), len(self.u2)
        self.n1 = self.n_in * len(self.outer)
        self.pairings = self.n1 * self.n2
        self.W = (self.n2 + 63) // 64
        self.setup_s = time.perf_counter() - t0

    # the family: change these two to search another pair of quadratics
    def best_a(self, p):
        return tm.best_table(p)

    def logtab_a(self, p):
        return tm.log_factor_table(p).astype(np.float32)

    def a_of_t(self, p):
        return (self.A0 % p + (self.L % p) * np.arange(p, dtype=np.int64)) % p

    def ok(self, p):
        """Boolean over t mod p: is A = A0 + L*t in the best class at p?"""
        return self.best_a(p)[self.a_of_t(p)]

    def classes(self, group, m_this, m_other):
        inv_other = pow(m_other, -1, m_this)
        res = np.zeros(1, np.int64)
        for p in group:
            ok = np.nonzero(self.ok(p))[0]
            e = (m_this // p) * pow(m_this // p, -1, p)
            c = np.array([(int(a) * e * inv_other) % m_this for a in ok], np.int64)
            res = (res[:, None] + c[None, :]).ravel() % m_this
        return np.sort(res)

    def value(self, u1, u2, wrap):
        t = self.M2 * int(u1) + self.M1 * int(u2) - (self.M if wrap else 0)
        return self.A0 + self.L * t

    def split(self, a):
        t, rem = divmod(a - self.A0, self.L)
        assert rem == 0 and 0 <= t < self.M, "A is not on this progression"
        u1 = (t % self.M1) * pow(self.M2, -1, self.M1) % self.M1
        u2 = (t % self.M2) * pow(self.M1, -1, self.M2) % self.M2
        return u1, u2, int(self.M2 * u1 + self.M1 * u2 >= self.M)

    def brute(self):
        """Every A = A0 + L*t, 0 <= t < M, in the best class at all group and filter primes (plain numpy)."""
        t = np.arange(self.M, dtype=np.int64)
        for p in sorted(self.g1 + self.g1_outer + self.g2 + self.qs):
            t = t[self.ok(p)[t % p]]
        return [self.A0 + self.L * int(x) for x in t]

    def emulate(self):
        """The pairing and filtering done in plain Python, the card's job in miniature (for small layouts)."""
        out = []
        for c in self.outer:
            for b in self.u1_base:
                u1 = (int(b) + int(c)) % self.M1
                for u2 in self.u2:
                    wrap = self.M2 * u1 + self.M1 * int(u2) >= self.M
                    t = self.M2 * u1 + self.M1 * int(u2) - (self.M if wrap else 0)
                    if all(self.ok(q)[t % q] for q in self.qs):
                        out.append(self.A0 + self.L * t)
        return sorted(out)

    def score_py(self, a):
        return self.base + sum(float(tm.log_factor_table(p)[a % p]) for p in self.sp)


# ------------------------------------------------------------------ the card ----------
class Search(Layout):
    def __init__(self, *args, **kw):
        super().__init__(*args, **kw)
        cp = cupy()
        self.d_base, self.d_u2 = cp.asarray(self.u1_base), cp.asarray(self.u2)
        K = len(self.qs)
        qs = np.array(self.qs, np.int64)
        self.rowoff = np.concatenate([[0], np.cumsum(qs)[:-1]]).astype(np.int32)
        rows = int(qs.sum())
        self.d_qs = cp.asarray(qs.astype(np.int32))
        self.d_q64 = cp.asarray(qs)
        self.d_rowoff = cp.asarray(self.rowoff)
        self.d_Mq = cp.asarray(np.array([self.M % q for q in self.qs], np.int32))
        self.m2q = cp.asarray(np.array([self.M2 % q for q in self.qs], np.int64))
        m1q = cp.asarray(np.array([self.M1 % q for q in self.qs], np.int64))
        b = ((self.d_u2[None, :] % self.d_q64[:, None]) * m1q[:, None] % self.d_q64[:, None]).astype(cp.uint16)
        allowed = cp.asarray(np.concatenate([self.ok(q) for q in self.qs]).astype(np.uint8))
        self.masks = cp.zeros(rows * self.W, cp.uint64)
        total = rows * self.W
        kernel("build_masks")(*grid(total), (b, allowed, self.d_rowoff, self.d_qs, np.int32(K), np.int32(self.n2),
                                             np.int32(self.W), np.int64(total), self.masks))
        del b
        sp = np.array(self.sp, np.int64)
        self.d_sp = cp.asarray(sp.astype(np.int32))
        self.d_c32 = cp.asarray((2 ** 32 % sp).astype(np.int32))
        self.d_m1p = cp.asarray(np.array([self.M1 % p for p in self.sp], np.int32))
        self.d_m2p = cp.asarray(np.array([self.M2 % p for p in self.sp], np.int32))
        self.d_Mp = cp.asarray(np.array([self.M % p for p in self.sp], np.int32))
        self.d_toff = cp.asarray(np.concatenate([[0], np.cumsum(sp)[:-1]]).astype(np.int32))
        self.d_tab = cp.asarray(np.concatenate([self.logtab_a(p)[self.a_of_t(p)] for p in self.sp]))

    def thresholds(self, u1b):
        cp = cupy()
        x = (self.M1 - u1b)
        q0 = cp.floor(x.astype(cp.float64) * (float(self.M2) / float(self.M1))).astype(cp.int64)
        r = (x.astype(cp.uint64) * cp.uint64(self.M2)
             - q0.astype(cp.uint64) * cp.uint64(self.M1)).view(cp.int64)
        q0 = q0 - (r < 0).astype(cp.int64) + (r >= self.M1).astype(cp.int64)
        return cp.searchsorted(self.d_u2, q0 + 1, side="left").astype(cp.int32)

    def run(self, keep_top=300, keep_all=False, progress=True, cap=1 << 23, minutes=None, stop=None):
        """Sieve and score. `stop` is an optional function returning True to stop early (the panel's Stop)."""
        cp = cupy()
        K, W = len(self.qs), self.W
        batch = max(1, min(self.n_in, (1 << 30) // W, 1 << 20))
        counter = cp.zeros(1, cp.uint32)
        out_i, out_j = cp.empty(cap, cp.int32), cp.empty(cap, cp.int32)
        scores = cp.empty(cap, cp.float32)
        keep, kept = [], 0
        survivors = done_pairs = 0
        t0 = last = time.perf_counter()
        self.complete = True
        for c in self.outer:
            if (minutes is not None and time.perf_counter() - t0 > minutes * 60) or (stop and stop()):
                self.complete = False
                break
            for start in range(0, self.n_in, batch):
                u1b = (self.d_base[start:start + batch] + int(c)) % self.M1
                thrb = self.thresholds(u1b)
                n = len(u1b)
                a1 = ((u1b[:, None] % self.d_q64[None, :]) * self.m2q[None, :]
                      % self.d_q64[None, :]).astype(cp.uint16)
                counter[0] = 0
                total = n * W
                kernel("sieve")(*grid(total), (self.masks, self.d_rowoff, self.d_qs, self.d_Mq, a1, thrb,
                                               np.int32(K), np.int32(W), np.int64(total), counter,
                                               np.uint32(cap), out_i, out_j))
                ns = int(counter[0])
                if ns > cap:
                    raise RuntimeError(f"survivor buffer too small: {ns} > {cap}")
                survivors += ns
                done_pairs += n * self.n2
                if ns:
                    kernel("score")(*grid(ns), (out_i, out_j, u1b, self.d_u2, thrb, self.d_sp, self.d_c32,
                                                self.d_m1p, self.d_m2p, self.d_Mp, self.d_toff, self.d_tab,
                                                np.int32(len(self.sp)), np.float32(self.base), np.int32(ns), scores))
                    sc = scores[:ns]
                    sel = cp.arange(ns) if (keep_all or ns <= keep_top) else cp.argpartition(sc, ns - keep_top)[ns - keep_top:]
                    ii, jj = out_i[sel], out_j[sel]
                    keep.append((cp.asnumpy(u1b[ii]), cp.asnumpy(self.d_u2[jj]),
                                 cp.asnumpy(jj >= thrb[ii]).astype(np.uint8), cp.asnumpy(sc[sel])))
                    kept += len(ii)
                    if not keep_all and kept > 3_000_000:
                        cols = [np.concatenate(col) for col in zip(*keep)]
                        best = np.argsort(cols[3])[::-1][:300_000]
                        keep, kept = [tuple(col[best] for col in cols)], 300_000
                now = time.perf_counter()
                if progress and now - last > 20:
                    last = now
                    print(f"  {done_pairs / self.pairings:7.2%} of pairings  {survivors:,} survivors  {now - t0:.0f}s",
                          flush=True)
        self.sieve_s = time.perf_counter() - t0
        self.survivors, self.done_pairs = survivors, done_pairs
        if not keep:
            z = np.zeros(0, np.int64)
            return z, z, np.zeros(0, np.uint8), np.zeros(0, np.float32)
        return tuple(np.concatenate(col) for col in zip(*keep))

    def logsums(self, u1, u2, wrap, primes, chunk=512):
        """For each candidate: (log twin, log single A, log single A+2) summed over `primes` (odd, < 2^27)."""
        cp = cupy()
        ncand = len(u1)
        d_ps = cp.asarray(primes.astype(np.uint32))
        m1, m2 = tm.big_mod(self.M1, primes), tm.big_mod(self.M2, primes)
        mm = (m1 * m2 % primes.astype(np.uint64))
        args = [cp.asarray(x.astype(np.uint32)) for x in (m1, m2, mm, tm.big_mod(self.A0, primes), tm.big_mod(self.L, primes))]
        nchunk = (len(primes) + chunk - 1) // chunk
        u1, u2, wrap = np.asarray(u1, np.int64), np.asarray(u2, np.int64), np.asarray(wrap, np.uint8)
        step = max(1, int(1.0e8) // max(1, len(primes)))
        res = np.empty((ncand, 3))
        for lo in range(0, ncand, step):
            n = min(step, ncand - lo)
            out = cp.zeros(n * nchunk * 3, cp.float64)
            kernel("twinsum")(*grid(n * nchunk, 128), (
                cp.asarray(u1[lo:lo + n]), cp.asarray(u2[lo:lo + n]), cp.asarray(wrap[lo:lo + n]), d_ps, *args,
                np.int32(n), np.int32(nchunk), np.int32(chunk), np.int32(len(primes)), out))
            res[lo:lo + n] = cp.asnumpy(out.reshape(n, nchunk, 3).sum(axis=1))
        return res


def refiner():
    """A Search with L = 1 and M above 10^12, used for its exact products (logsums) on any A below 10^12."""
    return Search([17, 19, 23, 29, 31, 37], [2, 3, 5, 7, 11, 13], [41], label="refiner")


# ------------------------------------------------------------------ checks on the card ----------
def selftest():
    ok = True
    cases = [("sweep", Search([2, 3, 5, 7, 41], [37, 43], [47, 53], label="t1")),
             ("forced", Search([29], [17, 19, 23], [37, 41], forced=[2, 3, 5, 7, 11, 13], g1_outer=[31], seed=3,
                               label="t2")),
             ("forced, 5 left out", Search([29], [17, 19, 23], [5, 37, 41], forced=[2, 3, 7, 11, 13], g1_outer=[31],
                                           seed=4, label="t3")),
             ("bigger sweep", Search([2, 3, 5, 7, 11, 13, 53], [43, 47], [59, 61, 67], label="t4"))]
    for name, s in cases:
        u1, u2, wrap, sc = s.run(keep_all=True, progress=False)
        got = sorted(s.value(a, b, w) for a, b, w in zip(u1, u2, wrap))
        ref = s.brute()
        same = got == ref
        ok &= same
        print(f"[{name}] {s.pairings:,} pairings: card {len(got):,} survivors, plain numpy {len(ref):,} -> "
              f"{'identical' if same else 'MISMATCH'}")
        rng = np.random.default_rng(1)
        worst = 0.0
        for k in rng.choice(len(u1), size=min(200, len(u1)), replace=False):
            worst = max(worst, abs(s.score_py(s.value(u1[k], u2[k], wrap[k])) - float(sc[k])))
        good = worst < 2e-3
        ok &= good
        print(f"[{name}] card score vs Python on a sample: worst log difference {worst:.1e} -> {'ok' if good else 'MISMATCH'}")
        pr = tm.odd_primes(200_000)
        k = int(np.argmax(sc))
        a = s.value(u1[k], u2[k], wrap[k])
        lt, l1, l2 = s.logsums(u1[k:k + 1], u2[k:k + 1], wrap[k:k + 1], pr)[0]
        c = tm.constants(a, 200_000)
        good = (abs(math.exp(lt) - c["C2"]) < 1e-9 * c["C2"] and abs(math.exp(l1) - c["C_A"]) < 1e-9 * c["C_A"]
                and abs(math.exp(l2) - c["C_A2"]) < 1e-9 * c["C_A2"])
        ok &= good
        print(f"[{name}] refined constants of A = {a}: card C2 {math.exp(lt):.9f} vs Python {c['C2']:.9f} -> "
              f"{'ok' if good else 'MISMATCH'}")
    r = refiner()
    for a, want in ((41, None), (9167, None), (46127, None)):
        lt, _, _ = r.logsums(*[np.array([x]) for x in r.split(a)], tm.odd_primes(10 ** 7))[0]
        py = tm.constants(a, 10 ** 7)["C2"]
        good = abs(math.exp(lt) - py) < 1e-8 * py
        ok &= good
        print(f"A = {a}: C2 to 10^7, card {math.exp(lt):.7f}, Python {py:.7f} -> {'ok' if good else 'MISMATCH'}")
    print("SELFTEST", "PASS" if ok else "FAIL")
    return ok


if __name__ == "__main__":
    if sys.argv[1:2] == ["selftest"]:
        sys.exit(0 if selftest() else 1)
    print(__doc__)
