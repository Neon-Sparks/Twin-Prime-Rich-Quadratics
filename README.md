# Twin-rich quadratics

Which A makes **n² + n + A** and **n² + n + A + 2** both prime most often, at each number of digits of A?

The score is the twin constant from the Bateman–Horn conjecture,

    C2(A) = product over odd primes p of (1 − w(p)/p) / (1 − 1/p)²,   w(p) = 2 + (D1/p) + (D2/p),  D1 = 1 − 4A,  D2 = D1 − 8,

where w(p) counts the n mod p for which p divides one of the two values. C2 = 1 means "as often as two random odd
numbers of the same size". The number of n < N with both values prime is expected to be about
4 · C2(A) · Σ 1/(ln f(n) · ln(f(n) + 2)). It is close to the product of the two single Hardy–Littlewood constants:
C2(A) = C(A) · C(A+2) · R(A), with R a little below 1.

This follows the earlier project on single quadratics, [prime-rich-quadratics](https://github.com/Neon-Sparks/prime-rich-quadratics),
and uses the same search method with the twin tables. Nothing like it was found in the sources checked
(research/prior_work.md).

## Status
Run 1 in progress (version 1, sizes 1 to 75 digits, 2 minutes a size from 20 digits). Results: results/twin_record.md,
graph: report/figures/twin_digits.png, findings: LOG.md, tests and predictions: TESTS.md.

## Programs (software/)
| program | what it does |
|---|---|
| twin_math.py | the constant, the residue tables, a direct count of twin values (processor only) |
| twin_gpu.py | the graphics-card search: residue lists paired by the Chinese remainder theorem, a bit-sliced sieve, scoring, refinement to 10^8; `selftest` |
| twin_digits.py | one size at a time: every odd A up to 12 digits, sweeps for 13 to 19, forced progressions from 20; `plan`, `run D1 D2 MINUTES [--seed S\|new]`, `count` |
| twin_record.py | the best result at each size over all runs, as a table and a graph |
| check_small.py | sizes 1 to 6 recomputed on the processor, independently of the card code |
| twin_verify.py | proven ranges (te Riele–Williams, assuming RH for the two L-functions) and exact values from two class numbers (PARI), built from the single-quadratic tools of the earlier project |

## Control panel
    python panel/server.py
opens a local page (127.0.0.1 only): start and stop searches, run the checks, see the results table, the graph and
the live log. One job at a time; it refuses card jobs while another search holds the card.

## Requirements
Python 3, numpy, CuPy with an NVIDIA card (tested on an RTX 4070), matplotlib for the graph, gmpy2 for the counts
(optional), cypari for exact values. twin_verify.py also needs the earlier project's folder (PRIMES_LAB, default A:\primes).

## Checks
    python tests/test_cpu.py              processor only
    python software/twin_gpu.py selftest  the card against plain Python
