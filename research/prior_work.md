# Prior work: twin prime values of n^2+n+A and n^2+n+A+2

Search done 6 Dec 2026 (web search, OEIS search, arXiv abstracts, MathWorld, Prime Puzzles).
Read-only; nothing downloaded on purpose, no sign-ins. Web text treated as data.

## Normalisation used here ("ours")

Bateman–Horn for a pair f1, f2 of quadratics: count(n < N) ~ C * sum 1/(ln f1 ln f2) ~ (C/4) li2(N),
where li2(N) = integral dt/(ln t)^2 and C includes the factor for p = 2.
"Ours" = C/4 (two random odd numbers = 1). Handy consequence: for a pair of quadratics,
**a published coefficient of li2(N) is already in our normalisation**.
Our reference points: A = 41 gives about 2.07; best A below 200,000 is A = 46127 (about 5.19).

## Sources

### 1. OEIS A087090 and A087091 (Zak Seidov, Aug 2003) — opened
- https://oeis.org/A087090 "Positive numbers k such that p=k^2+k+41 and p+2 are twin primes."
- https://oeis.org/A087091 same with p-2 (that is, n^2+n+39 and n^2+n+41).
- What they did: list the n for A = 41 only (b-file to 10,000 terms by Pierre Cami and Charles R Greathouse IV).
- No constant, no comparison between A values, no search over A.

### 2. Other OEIS twin-quadratic sequences — opened (titles/comments)
- A080149: k such that k^2+1 and k^2+3 both prime.
- A224481 (Michael G. Kaarhus, Apr 2013): x such that x^2-34 is the average of a twin prime pair
  (so x^2-35, x^2-33 both prime). Comment notes a family y = x^2 + c of "twin prime average"
  quadratics and residues of c mod 6; Greathouse remarks Bateman–Horn gives conjectured growth.
  No constant is computed and no reason given for choosing c = 34; no ranking of c.
- A214840 (Kaarhus): averages y of twin primes with y = x^2+x-2 (so n^2+n-3, n^2+n-1).
- A265006 / A088498 / A131530: twin pairs k^2+k-1, k^2+k+1 (and k^2-k variant).
- A161863, A161866: k^2+k+3 and k^2+k-3; k^2+k+7 and k^2+k-7 both prime.
- OEIS searches tried: "twin primes" + "k^2+k+"; "n^2+n+k" twin; "k^2 + k +" "are both prime";
  "Bateman-Horn" twin; Kaarhus twin. None returned a sequence of A values ranked by a twin
  constant or "best A by number of digits".

### 3. Shanks 1960 and Lal/Shanks 1967 (pairs of polynomial values) — values via MathWorld; AMS pages returned 403, papers NOT opened
- D. Shanks, "On the conjecture of Hardy & Littlewood concerning the number of primes of the form n^2+a",
  Math. Comp. 14 (1960) 321–332; corrigendum Math. Comp. 16 (1962) 513.
- M. Lal, "Primes of the form n^4+1", Math. Comp. 21 (1967) 245–247;
  D. Shanks, "Lal's constant and generalizations", Math. Comp. 21 (1967) 705–707.
- Summary page: https://mathworld.wolfram.com/LalsConstant.html
- What they did: constants for ONE fixed pair each:
  - R(N) = #pairs (n-1)^2+1, (n+1)^2+1 both prime ~ 0.48762 li2(N) (Shanks 1960).
    In our normalisation: about **0.488** (quadratic pair, so the li2 coefficient is ours).
  - S(N) = #pairs (n-1)^4+1, (n+1)^4+1 ~ 0.79220 li2(N) (Lal's constant). Quartic, so not directly
    comparable (would be C = 16 x 0.79220 = 12.68, C/4 = 3.17 on a degree-4 scale).
- No search over a family of pairs.
- Also seen but NOT opened: D. Shanks and M. Lal, "Bateman's constants reconsidered and the distribution
  of cubic residues", Math. Comp. 26 (1972) 265–285 (abstract focus is cubics n^3+a).

### 4. Aletheia-Zomlefer, Fukshansky, Garcia, "The Bateman–Horn conjecture: heuristics, history, and applications", Expo. Math. 38 (2020) 430–479, arXiv:1807.08899 — opened (ar5iv HTML, full text)
- Pairs/tuples worked out are linear only (t, t+k: Table 4; Green–Tao progressions).
- Single quadratics: t^2+t+41 constant C ≈ 6.63985 (stated as Q ~ 3.31993 Li(x)); a CRT construction
  t^2+t+k_100 with C ≈ 10.9945 (Q ~ 5.4972 Li(x)), not claimed optimal; ray 4n^2+4n-1 with C/2 ≈ 3.70.
  These are single-polynomial constants, not twin constants.
- No pair of quadratics, no search over A for pairs.

### 5. Prime Puzzles & Problems, Problem 44 "Twin-primes producing polynomials race" — opened
- https://www.primepuzzles.net/problems/prob_044.htm (C. Rivera; undated contributions).
- Goal: quadratic f(x) with f(x)-1, f(x)+1 both prime for ALL x = 0..k (consecutive run), not density.
- Beiler/Gazsi 30(2x-27)(x-15) (claimed x = 1..20, false at x = 14, 15); J. K. Andersen: k = 15 with
  4515x^2-67725x+603900 and 12483x^2-187245x+834960; S. S. Gupta: mod-10 pruning; also OEIS A303550.
- Different question (runs, general ax^2+bx+c), no Bateman–Horn constants.

### 6. Single-quadratic background (the one-polynomial version) — known to the project, not re-opened in full
- Fung & Williams, Math. Comp. 55 (1990); Jacobson 1995 thesis; Jacobson & Williams,
  "New quadratic polynomials with high densities of prime values", Math. Comp. 72 (2003) 499–519
  (https://www.ams.org/journals/mcom/2003-72-241/S0025-5718-02-01418-7/); OEIS A331940.
  Search-result snippets mention only the single constant C(Delta); no pair/twin version seen.

### 7. Other items checked, not relevant to the twin-pair search
- Blanco-Chacón, McGuire, Robinson, "Primes of the form n^2+n+p have density 1", arXiv:1707.06014
  (twin primes appear as the parameter p, not as twin values). Abstract/snippets only.
- N. A. Carella, "Twin primes in quadratic arithmetic progressions", arXiv:1710.07827 (claims a proof for
  n^2+1, n^2+3; no tables or coefficient search per abstract). Abstract only.
- van de Bult & Korevaar, "Mean value one of prime-pair constants", arXiv:0806.1667 (pairs p, p^k+2r;
  averages of constants, not maximisation). Abstract only.
- I. Rivin, "Some experiments on Bateman-Horn", arXiv:1508.07821 (prime-rich single polynomials up to
  degree 8 per a search snippet; whether pairs are treated is NOT verified — only the one-line abstract opened).
- DeBenedetto & Rouse, "A 60,000 digit prime number of the form x^2+x+41", arXiv:1207.7291 (single).
- arXiv:2508.02821 (Heegner-number quadratics; single constants, small examples). Snippet only.
- Ettahri, Ramaré, Surel, arXiv:1908.06808 (fast Euler products; method could compute such constants).
- MathWorld "Prime-Generating Polynomial": no twin or pair material.
- K. Conrad, "Hardy–Littlewood constants" survey: NOT opened (found only his function-field note).
- No MathOverflow / Math StackExchange thread or seqfan post on twin values of n^2+n+A was found by web
  search (seqfan archive not searched directly). No GPU or sieve search for twin-rich quadratics found.

## Published values to compare against (our normalisation, C/4)

| Pair | Source | Value |
|---|---|---|
| (n-1)^2+1, (n+1)^2+1 | Shanks 1960 (via MathWorld) | 0.488 |
| n^2+n+41, n^2+n+43 | none published (OEIS A087090 lists n only) | ours: about 2.07 |
| any n^2+n+A, n^2+n+A+2 ranked by constant | not found | ours: A = 46127, about 5.19 (below 200,000) |

## Has a by-digit search for twin-rich n^2+n+A been done?

**Not found in the sources checked.** Confidence: moderate-to-high that nothing prominent exists
(OEIS, the main Bateman–Horn survey, MathWorld, Prime Puzzles, arXiv keyword searches all show only
(a) lists of n for the single case A = 41, (b) constants for single fixed pairs such as Shanks' 0.48762,
or (c) consecutive-run races). Lower confidence for paywalled or older literature I could not open
(Shanks–Lal 1972, Conrad's survey, Jacobson's thesis, Rivin 2015 full text) and for mailing-list archives.
The single-polynomial version (best A by size for n^2+n+A) is well studied (Jacobson–Williams 2003, A331940);
the twin version was "partly" touched only in the sense that individual pairs have been listed or had their
constant computed, never a search over A.
