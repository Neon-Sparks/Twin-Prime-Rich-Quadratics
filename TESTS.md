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

## Where I was wrong
- T1, first try: the layout test compared the first-pass score with the full product to 3000, but a layout scores only
  the primes it covers (group, filter and scoring primes), and its test layouts gave only 0 to 3 candidates. Not a
  fault in the engine; the test now compares with the primes the layout covers and uses layouts with 59 to 190
  candidates.
