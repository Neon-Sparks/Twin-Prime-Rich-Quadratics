# Findings log: twin-rich quadratics

What we find, in order, with dates. Tests and predictions are in TESTS.md; the full table is results/twin_record.md.

## 6 December 2026

**The question.** Which A makes n² + n + A and n² + n + A + 2 both prime most often, at each number of digits of A?
The score is the twin constant C2(A) from the Bateman–Horn conjecture (two random odd numbers of the same size = 1).
It is close to the product of the two single constants: C2 = C(A) · C(A+2) · R, with R a little below 1.

**Prior work** (research agent, research/prior_work.md). Nothing found in the sources checked on searching over A for
this pair, by digits or otherwise. Closest: OEIS A087090/A087091 (the n where n² + n + 41 and n² + n + 43 are both
prime, A = 41 only, no constant); Shanks 1960 for the different pair (n-1)² + 1, (n+1)² + 1 (about 0.488); the
Aletheia-Zomlefer, Fukshansky and Garcia survey (2020) gives constants for single quadratics and linear pairs only.

**Tools built and checked.** twin_math (the constant, residue tables, direct count), twin_gpu (the card search, the
single-quadratic engine with the twin tables), twin_digits (one size at a time), check_small, twin_record (table and
graph), twin_verify (proven ranges and exact values from the single-quadratic tools). T1 processor checks and T2 card
self-test pass.

**Things learned while building.**
- At 3 and 5 no A avoids both quadratics: the best possible is w = 1 (one bad residue). At 3 only one residue of A is
  best, at 7 only one, at 5 two. So every good A is fixed mod 3 and mod 7.
- Some A can never give twins: if w(3) = 3, one of the two values is always divisible by 3.
- About a quarter of the residues of A are "best" at a typical prime (for the single quadratic it was half), so the
  same sieve throws away candidates twice as fast.

**Run 1 (version 1, sizes 1 to 75, 2 minutes a size from 20 digits), first results: complete searches.**

| digits | best A | C2 | C(A) | C(A+2) |
|---|---|---|---|---|
| 1 | 5 | 0.876 | 0.94 | 1.12 |
| 2 | 41 | 2.070 | 3.32 | 0.63 |
| 3 | 809 | 3.746 | 2.35 | 1.62 |
| 4 | 9167 | 4.831 | 2.74 | 1.77 |
| 5 | 46127 | 5.190 | 3.09 | 1.70 |
| 6 | 388469 | 5.617 | 2.59 | 2.17 |
| 7 | 7685759 | 7.077 | 2.72 | 2.61 |
| 8 | 57616367 | 7.100 | 3.57 | 1.99 |
| 9 | 696774887 | 7.407 | 4.11 | 1.81 |
| 10 | 6569261507 | 8.283 | 4.19 | 1.98 |
| 11 | 61864771049 | 8.814 | 3.17 | 2.78 |

- Euler's 41 is the best 2-digit A for twins too.
- Sizes 1 to 6 agree with an independent processor search (T3 i, PASS).
- My prediction that the winners would be balanced is wrong so far: most winners pair a very rich A with a modest A + 2.

**Truncation check on the finalists (T4, asked for by the user).** For sizes 1 to 11, the 5 finalists of each size
were given exact constants (two class numbers each, PARI, GRH). The winner is the same at every size and the order of
the 5 never changes; the product to 10^8 is within 0.0092% of the exact value. Exact winners: 2 digits 2.0702226,
5 digits 5.1898978, 9 digits 7.4075107, 11 digits 8.8140505.
