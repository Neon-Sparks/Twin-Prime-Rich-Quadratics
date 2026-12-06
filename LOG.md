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

**Why C(A) and C(A+2) settle at about 5.2 and 2.7 from 29 digits (asked 6 Dec).** This is the search setup, not a
property of the best A. At 3 and 5 every good A has one of D1, D2 divisible by p (w = 1). At 3 there is only one
best class, A = 2 mod 3, and it always gives the bonus (factor 1.5) to C(A). At 5 there are two best classes:
A = 2 mod 5 gives the bonus (1.25) to C(A), A = 4 mod 5 gives it to C(A+2). C2 is the same either way, because the
factor in C2 depends only on w. So A mod 5 decides only how C2 is split: C(A)/C(A+2) is 1.55 to 2.27 at all 39
sizes with A = 2 mod 5, and 1.01 to 1.45 at all 11 sizes with A = 4 mod 5. From 30 digits, 2 minutes covers only
seed 0, and seed 0 always picks A = 2 mod 5 (also 6 mod 11, 3 mod 13), so every winner from 29 digits has the
lopsided split. So the steady split of about 5.2 and 2.7 from 29 digits is a result of the fixed seed, not a
property of the best twin-rich quadratics. (With A = 4 mod 5 and everything else the same, the same A would read
about C(A) 4.16 and C(A+2) 3.375, with the same C2: the bouncing pattern seen below 29 digits.)

**Same local factor is not the same search result.** The two best classes at 5 give exactly the same factor in C2,
and by the Chinese remainder theorem the other primes are independent of the choice, so neither class has an
advantage *on average*. But a search with a fixed setup, a finite range of D-digit numbers and 2 minutes sees one
particular set of candidates, and a different set (another class at 5, other classes at 11, 13, ...) can hold a
better or worse best A at a given size. So fixing the residues does not bias the expected C2, but it can change the
maximum actually found at each size, in the same way that running another seed can. The rising C2 curve is a real
finding; its size-to-size details carry this search noise.

Run 2 (planned, T5 in TESTS.md): a different first combination for each size, the class at 5 alternating with the
size, the other forced classes varied, the same 2 minutes, forced residues recorded with each winner, and the
results compared with run 1.


**Run 1 finished (6 Dec, 08:42 to 10:56; T3 PASS).** All 75 sizes have a winner with the right number of digits.
Selected sizes (all of them: results/twin_record.md):

| digits | best A | C2 | C(A) | C(A+2) |
|---|---|---|---|---|
| 12 | 767570509787 | 9.203 | 4.36 | 2.11 |
| 15 | 344183445805007 | 10.007 | 4.47 | 2.24 |
| 19 | 4191279680562035219 | 11.639 | 3.69 | 3.15 |
| 20 | 79460340723241278959 | 11.874 | 3.79 | 3.13 |
| 25 | 5634805804355721122390069 | 13.287 | 4.07 | 3.27 |
| 30 | 353272255129221089340280320527 | 13.568 | 5.24 | 2.59 |
| 35 | 51862444578647080321997614286464547 | 13.925 | 5.19 | 2.69 |
| 40 | 1373395119225718146556904785904541726017 | 14.299 | 5.34 | 2.68 |
| 45 | 299967652740030274695914040701165967993071567 | 14.607 | 5.30 | 2.76 |
| 50 | 41337499043627760512217139656702302067517604357807 | 14.625 | 5.25 | 2.79 |
| 55 | 5969027265674988892446148382154456230544245730363539387 | 15.071 | 5.28 | 2.86 |
| 60 | 599677607683233036713176262371554696038225589029819596775507 | 15.719 | 5.36 | 2.93 |
| 65 | 54158916448308527230231425543277552259376213297795692349054140897 | 15.330 | 5.39 | 2.84 |
| 70 | 1962011926151331030416380572760168827872313521770898708848932996413597 | 15.446 | 5.36 | 2.88 |
| 73 | 4280555524670724459990819787706298991115620266085624626128372194739163257 | 16.056 | 5.46 | 2.94 |
| 75 | 272805277993475872145599122263155682350764676226115733023779362527855186407 | 16.083 | 5.48 | 2.93 |

- C2 rises fast to 12 digits (9.20), then slowly: 11.87 at 20, 14.30 at 40, 15.72 at 60, 16.08 at 75 (the largest).
  From about 30 digits each size gets one two-minute progression and the curve zigzags by a few tenths.
- The best C(A) of any winner is 5.48 (75 digits), against about 5.8 for the best single quadratics of that size:
  only about a quarter of the classes are best for the pair at each prime, against half for one quadratic.
- Direct count of twin values for n < 100,000 (T3 iii): every size within 3 standard deviations, largest +2.3
  (10 digits), mean +0.05, spread 0.87. Exact check of the finalists up to 36 digits (T4): winner and order never
  change, largest difference 0.0104%.
- Paper written from these results (paper/), with the repository at github.com/Neon-Sparks/Twin-Prime-Rich-Quadratics.

**Run 2 (6 Dec, 11:34 to 12:24; T5 PASS; stopped by the user after 48 digits).** Same budget as run 1 (two minutes
a size) but each size takes its own order of the forced residue combinations, and the class at 5 alternates.
- 20 to 25 digits: identical to run 1 (both searched every combination there), which confirms those sizes.
- 26 to 48 digits: run 2 higher at 14 of 23 sizes, lower at 8, mean +0.02, spread 0.18. The best value is now the
  higher of the two runs; run 2 gave 14 new best values, up to +0.39 (46 digits: 14.771).
- So from about 28 digits the values are best-found samples, not maxima: a two-minute search covers one or a few of
  the 128 (30 digits) to 6.6 billion (45 digits) combinations, and a different start moves the result by about
  plus or minus 0.2. This is the "identical local factor, different finite-search outcome" point above, measured.
- Neither class at 5 wins on average (A = 4 mod 5 sizes +0.04, A = 2 mod 5 sizes +0.00), and the split of C2
  between C(A) and C(A+2) follows the class at every size.

**Why the best A end in 7 or 9, and what that does and does not show.** A must be odd (n^2 + n is even). At p = 5,
w(5) is 2, 2, 1, 4, 1 for A = 0, 1, 2, 3, 4 mod 5, so classes 2 and 4 are the only ones with w = 1; for odd A these
are exactly the A ending in 7 (A = 2 mod 5) and 9 (A = 4 mod 5). That the classes 2 and 4 maximise the factor at 5
(1.25 against 0.9375, a ratio of 4/3) is proven. That the best A for the whole C2 is in one of them is only
observed: the other primes can make up for a worse class at 5, and at small sizes they do. The complete searches
give A = 5 (class 0) at 1 digit and A = 41 (class 1) at 2 digits, and at 3 digits the fifth best A is in class 1;
from 4 to 12 digits all five finalists of every size are in class 2 or 4. From 20 digits the search forces class 2
or 4 at 5, so it could not find a winner in another class there even if one existed.

