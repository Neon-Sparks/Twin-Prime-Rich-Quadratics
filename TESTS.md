# Tests: twin-rich quadratics

Every test is written here **before** it is run, with its pass mark and my prediction. Results are added under it
afterwards, including the ones that fail. Normalisation throughout: the twin constant C2(A) compares with two random
odd numbers of the same size (C2 = 1), so the number of n < N with n^2 + n + A and n^2 + n + A + 2 both prime is
expected to be about 4 * C2(A) * sum 1/(ln f ln (f + 2)).

## Round 1 (6 December 2026): the tools, then the first run from 1 to 75 digits

What I saw before writing this: the processor-only checks (tests/test_cpu.py) and a small processor example
(A = 41: C2 = 2.070, 2,027 twin values for n < 100,000 against 1,954 predicted; best A below 200,000 by the product to
2 * 10^6: A = 46127, C2 = 5.189). Nothing has been run on the card yet.

**T1. Processor checks** (tests/test_cpu.py). PASS if all pass: w(p) = 2 + chi1 + chi2 against a direct count of roots
for every a mod p, p < 200; C2 = C(A) C(A+2) R; the pairing emulated in plain Python equals the direct list for three
layouts (sweep, forced, forced with a prime left out); every configuration from 13 to 150 digits is valid.
*Result (6 Dec, before T2): PASS (19 of 19 checks; the first version of the layout check compared against primes the
layout does not cover and had too few candidates; fixed before the final run, see "where I was wrong" below).*

**T2. Card self-test** (`python software/twin_gpu.py selftest`). PASS if, for four layouts, the card's survivors are
exactly the direct list, the card's first-pass scores match Python within 2e-3 in the log, the refined C2, C(A) and
C(A+2) to 2 * 10^5 match Python within 1e-9 relative, and C2 to 10^7 for A = 41, 9167, 46127 matches Python within
1e-8. Prediction: PASS (the sieve kernels are copied unchanged from the tested single-quadratic engine; the new parts
are the tables and the twinsum kernel).
*Result (6 Dec): PASS. Survivors identical in all four layouts (78, 190, 59, 138); worst score difference 4.2e-6 in
the log; refined constants equal to 9 decimals; C2 to 10^7: 2.0702593 (41), 4.8318605 (9167), 5.1908626 (46127), card
and Python the same.*

**T3. Run 1: every size from 1 to 75 digits** (`python software/twin_digits.py run 1 75 2`). Version 1 (all filters
strict, best class only). 1 to 12 digits: every odd A of that size; 13 to 19: sweeps; 20 to 75: forced progressions,
2 minutes a size, seeds 0, 1, 2, ... Checks:
- (i) Exhaustive sizes are right: for 1 to 6 digits the winner equals a plain-Python search over every odd A of that
  size using the product to 10^5 (tools/check_small.py). PASS if all six agree.
- (ii) Refinement is stable: C2 to 10^6, 10^7 and 10^8 agree within 0.2% for every winner. (Twice the single
  project's 0.1%, because two characters each add their own error.)
- (iii) The count agrees: for every winner, twin values among n < 100,000 lie within 3 standard deviations of
  4 * C2 * sum (allowing at most 2 of the 75 sizes outside).
- (iv) Every size 1 to 75 has a winner with exactly that many digits.
PASS if (i) to (iv) hold.

Predictions (not pass/fail):
- 5 digits: 46127 (C2 about 5.19), if it is the best 5-digit A, which my processor search below 200,000 suggests.
- C2 rises with the number of digits, roughly as the product of two single constants: if C(A) and C(A+2) each reach
  about 5.0 to 5.8 at 20 to 75 digits, as single constants did, but they cannot both be at their best at once,
  I expect C2 of about 10 to 15 at 20 digits and 15 to 22 at 75 digits. Below the product of the two single bests.
- The winners will have C(A) and C(A+2) close to each other (balanced), not one large and one small.
- Time: about 15 minutes for 1 to 12 digits, a few minutes for 13 to 19, and 56 x 2 minutes plus refining for 20 to 75:
  about 2.5 hours in all.

*Result (6 Dec, run 08:42 to 10:56): PASS.*
- *(i) PASS (sizes 1 to 6 agree with the independent processor search).*
- *(ii) PASS: the largest spread among C2 to 10^6, 10^7 and 10^8 is 0.091% (31 digits).*
- *(iii) PASS: no size outside 3 standard deviations; the largest is +2.3 (10 digits); mean +0.05, spread 0.87.*
- *(iv) PASS: all 75 winners have the right number of digits.*
- *Predictions: 5 digits 46127 (C2 5.190): right. C2 11.87 at 20 digits and 16.08 at 75: inside the predicted
  10 to 15 and 15 to 22. Balanced winners: wrong; most winners have C(A) about twice C(A+2), and the split turned out
  to be decided by A mod 5 (see LOG.md), fixed by seed 0 from 29 digits. Time: 2 h 14 min against about 2.5 h.*

**T4. The finalists by exact value** (`python software/twin_verify.py finalists 36`; asked for by the user on
6 Dec after raising the truncation error). Each size keeps its best 5 candidates by the product to 10^8. For every
size up to 36 digits, each of the 5 gets its exact C2 = C(A) C(A+2) R, with C(A) and C(A+2) from class numbers (PARI
quadclassunit, assumes GRH) and R to 10^8 (within 5e-8). Reported, not pass/fail: whether the winner by the product to
10^8 is still the winner by exact value, at how many sizes the order of the 5 changes, and the largest relative
difference between the product to 10^8 and the exact value.
PASS mark (a check that the exact values are sane): every exact C2 lies within 0.5% of its product to 10^8.
Predictions: the winner stays the winner at every size; the order among the 5 changes at a few sizes at most (only
where two finalists are within about 0.05%); the largest difference is below 0.1%.
What this does not cover: a candidate dropped at an earlier stage (scored to 3,000, then 10^6, 10^7) that would have
overtaken the winner with more primes. The winners' values at 10^6, 10^7 and 10^8 (T3 ii) show how much one moves.
*Result so far (6 Dec, sizes 1 to 19; the rest follow as the run reaches them): PASS so far. The winner is the same by
exact value at all 11 sizes and the order of the finalists never changes (5 a size; 3 at 1 digit, where only 3 odd A
can give twins at all). Largest difference between the product to 10^8 and the exact value: 0.0101% (16 digits); sizes 12 to 19 also keep
their winner and their order.*
*Sizes 20 to 36 (6 Dec): winner kept and order unchanged at every size; largest difference 0.0104% (20 digits).
T4 complete for 1 to 36: PASS (every exact value within 0.5%; in fact within 0.011%). All three predictions held.
At 20 to 26 digits the 5 finalists were partly the same A found by several seeds (see "where I was wrong"), so those
sizes have 1 to 3 different finalists; from 27 digits, 5.*

**T5. Run 2: wider residue coverage, same budget** (`python software/twin_digits.py run 20 75 2 --v2`; written
6 Dec while run 1 was at 54 digits, after the forced residues were found fixed by seed 0 from 29 digits).
Same layouts and 2 minutes a size as run 1 from 20 to 75 digits, but the forced classes are chosen differently:
each size has its own order of the combinations (no combination repeated within a size); the class at 5 alternates
with the size and the seed (A = 2 mod 5 first at even sizes, A = 4 mod 5 first at odd sizes); the other forced classes
start from a different combination at each size. The forced residues are recorded with every finalist. Results go to
their own store ("runs"/"v2"), not over run 1. A size stops early once every combination is searched completely.
Checks:
- (i) Reproduces run 1 where run 1 was complete: at 20 to 25 digits run 1 searched all 2 to 8 combinations
  completely (checked from its seeds), and so will run 2, so the winner must be the same A. PASS if all six agree.
- (ii) The class at 5 follows the plan: from 30 digits (one combination a size) each winner's A mod 5 is the
  planned class. PASS if all agree.
- (iii) As T3 (ii): C2 to 10^6, 10^7 and 10^8 agree within 0.2% for every winner.
Reported, not pass/fail: at how many sizes from 26 to 75 run 2 beats run 1, the mean and spread of the differences,
and the split C(A)/C(A+2) against A mod 5.
Predictions: neither class at 5 has an advantage on average, so run 2 beats run 1 at about half the sizes from 26
to 75 (between 18 and 32 of the 50), with a mean difference within plus or minus 0.1. The split returns: winners with
A = 4 mod 5 have C(A)/C(A+2) below 1.5, those with A = 2 mod 5 above 1.5, at every size from 30 digits.
Time: about 2 minutes a size, under 2 hours (20 to 25 digits finish sooner).

**T5 result (6 Dec, 11:34 to 12:24; stopped by the user after 48 digits, so sizes 20 to 48, every size with its full
two minutes; log logs/run2_20to75.log). (i) PASS, (ii) PASS, (iii) PASS.**
- (i) 20 to 25 digits: every combination searched completely (8, 2, 2, 2, 4, 4), same winner as run 1 at all six.
- (ii) 30 to 48 digits: the winner's A mod 5 is the planned class at all 19 sizes (2 at even sizes, 4 at odd).
- (iii) C2 to 10^6, 10^7 and 10^8 agree within 0.064% for every winner (pass mark 0.2%).
- Reported: from 26 to 48 digits (23 sizes) run 2 is higher at 14, the same A at 1 (26), lower at 8. The prediction
  "18 to 32 of 50" scales to 8 to 15 of 23: inside. Mean difference +0.021 (predicted within plus or minus 0.1),
  spread 0.185, range -0.329 (42 digits) to +0.388 (46 digits). By class at 5: A = 4 mod 5 sizes mean +0.040 (11),
  A = 2 mod 5 sizes mean +0.003 (12): no advantage either way, as predicted.
- The split returns as predicted: from 30 to 48 digits every A = 2 mod 5 winner has C(A)/C(A+2) of 1.79 or more and
  every A = 4 mod 5 winner 1.32 or less.
- Run 2 is the new best at 14 sizes (27, 28, 29, 30, 32, 33, 36, 37, 38, 39, 41, 43, 46, 47); those A were given exact
  values (up to 36 digits), proven ranges and direct counts like the run 1 winners (results/twin_finalists_v2.json,
  results/twin_verified.json).

## Where I was wrong
- T1, first try: the layout test compared the first-pass score with the full product to 3000, but a layout scores only
  the primes it covers (group, filter and scoring primes), and its test layouts gave only 0 to 3 candidates. Not a
  fault in the engine; the test now compares with the primes the layout covers and uses layouts with 59 to 190
  candidates.
- Run 1, forced sizes: each seed picks one best-class residue per forced prime at random, but at 20 to 27 digits
  there are only 2 to 8 such combinations, so most seeds repeated a search already done (21 digits: 59 seeds over
  2 combinations). Not wrong results: every combination was almost certainly covered and each seed's search was
  complete, so 20 to 25 digits are complete within their layout. But the spare time was wasted, and the best-5 list
  held repeats of one A. Fixed for later runs: the list keeps 5 different A, and T4 summarises those sizes. A later
  run should enumerate the combinations and spend spare time on a looser layout.
