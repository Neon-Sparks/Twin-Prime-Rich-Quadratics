# Twin-prime-rich quadratics

[![DOI](https://img.shields.io/badge/DOI-10.6084%2Fm9.figshare.35259961-blue)](https://doi.org/10.6084/m9.figshare.35259961)


Which A makes **n² + n + A** and **n² + n + A + 2** both prime most often, for each number of digits of A?

For odd A both values are always odd. How often they are prime *together* is measured, in the long run, by their
**twin constant C2(A)** from the Bateman–Horn conjecture: on average the pair gives C2 times as many twin values
(both prime) as two random odd numbers of the same size would. Euler's A = 41 has C2 = 2.07. This project searches,
size by size from 1 to 75 digits, for the A with the largest C2, using an NVIDIA graphics card, and keeps every
result with the seed that found it, so anyone can repeat it.

**The paper:** [`paper/Twin_rich_quadratics_paper.pdf`](paper/Twin_rich_quadratics_paper.pdf) (Word version:
[`paper/Twin_rich_quadratics_paper.docx`](paper/Twin_rich_quadratics_paper.docx)) explains the constant, how the
search works, how every number was checked, and gives the full table.

## Results (6 December 2026)

The full table is [`results/twin_record.md`](results/twin_record.md): the best A at every size from 1 to 75 digits
over both runs, its C2, the two single constants, a proven range, the direct count and which run found it.

<!-- table:start -->
| digits | best A | C2 | C(A) | C(A+2) | proven range | twin values n < 100,000 (predicted) |
|---|---|---|---|---|---|---|
| 1 | 5 | 0.8762406 | 0.9422 | 1.1207 | 0.8761 – 0.8764 | 863 (829) |
| 2 | 41 | 2.0702226 | 3.3198 | 0.6281 | 2.0699 – 2.0706 | 2,027 (1,954) |
| 5 | 46127 | 5.1898978 | 3.0924 | 1.6995 | 5.1883 – 5.1915 | 4,829 (4,864) |
| 10 | 6569261507 | 8.2832200 | 4.1877 | 1.9791 | 8.2787 – 8.2879 | 6,463 (6,281) |
| 12 | 767570509787 | 9.2030794 | 4.3604 | 2.1137 | 9.1971 – 9.2091 | 4,886 (4,914) |
| 15 | 344183445805007 | 10.0064691 | 4.4725 | 2.2394 | 9.9988 – 10.0142 | 3,481 (3,572) |
| 20 | 79460340723241278959 | 11.8754435 | 3.7949 | 3.1307 | 11.8631 – 11.8873 | 2,280 (2,262) |
| 25 | 5634805804355721122390069 | 13.2879234 | 4.0660 | 3.2697 | 13.2712 – 13.3043 | 1,580 (1,636) |
| 30 | 352118317243169962233102636167 | 13.7962768 | 5.1634 | 2.6740 | 13.7761 – 13.8165 | 1,244 (1,192) |
| 35 | 51862444578647080321997614286464547 | 13.9244916 | 5.1871 | 2.6856 | 13.9007 – 13.9482 | 854 (872) |
| 40 | 1373395119225718146556904785904541726017 | 14.29890 | 5.3378 | 2.6797 | 14.2709 – 14.3256 | 691 (704) |
| 45 | 299967652740030274695914040701165967993071567 | 14.60717 | 5.3011 | 2.7562 | 14.5757 – 14.6388 | 529 (557) |
| 50 | 41337499043627760512217139656702302067517604357807 | 14.62495 | 5.2466 | 2.7886 | 14.5899 – 14.6600 | 474 (448) |
| 55 | 5969027265674988892446148382154456230544245730363539387 | 15.07068 | 5.2800 | 2.8553 | 15.0316 – 15.1111 | 369 (379) |
| 60 | 599677607683233036713176262371554696038225589029819596775507 | 15.71851 | 5.3640 | 2.9311 | 15.6734 – 15.7636 | 354 (332) |
| 65 | 54158916448308527230231425543277552259376213297795692349054140897 | 15.33000 | 5.3935 | 2.8434 | 15.2834 – 15.3784 | 268 (276) |
| 70 | 1962011926151331030416380572760168827872313521770898708848932996413597 | 15.44594 | 5.3603 | 2.8826 | 15.3946 – 15.4968 | 220 (243) |
| 75 | 272805277993475872145599122263155682350764676226115733023779362527855186407 | **16.08270** | 5.4822 | 2.9347 | 16.0252 – 16.1393 | 231 (219) |
<!-- table:end -->

Up to 12 digits every odd A of that size was examined; above, each size had two minutes of search, so the values
are the best found, not proven maxima. Run 1 covered 1 to 75 digits; run 2 (20 to 48 digits, a different order of
the forced residue classes at each size) reproduced the complete sizes 20 to 25 and raised the best value at 14 sizes,
by up to 0.39. The two runs differ by about ±0.2 where neither is complete, so above about 28 digits the values are
good samples rather than maxima. Values with seven decimals (up to 36 digits) are exact, from two class
numbers; the others are the product over primes below 10⁸, good to about four decimals.

![The best twin constant found at each size of A, with the two single constants](report/figures/twin_digits.png)

![Run 2 against run 1, size by size](report/figures/fig_run2.png)

**Why the best A end in 7 or 9.** A is odd (n² + n is always even), and at the prime 5 only A ≡ 2 or 4 (mod 5) let
just one n in five spoil the pair; odd numbers in those classes end in 7 and 9. That these classes are best *at 5* is
proven; that the best A for the whole C2 lies in one of them is only observed (Euler's 41, in class 1, wins at 2
digits because other primes make up for it), and from 20 digits the search only looks in those classes.

The best 5-digit pair, as an example:

    n² + n + 46127  and  n² + n + 46129        C2 = 5.19

## How it works, in short

* **The constant.** For each odd prime p, w(p) = 2 + (D₁/p) + (D₂/p) counts the n mod p that make one of the two
  values divisible by p (D₁ = 1 − 4A, D₂ = D₁ − 8). Then C2(A) = ∏ (1 − w(p)/p)/(1 − 1/p)² over odd p. It splits
  into the two single Hardy–Littlewood constants: C2 = C(A) · C(A + 2) · R, with R a quickly converging correction.
* **The search.** Good A lie in the "best" residue classes (smallest w) at as many small primes as possible. The
  program forces those classes at the first primes, pairs two lists of residues through the Chinese remainder theorem
  and filters the pairs with a bit-sliced sieve on the graphics card (about 10¹² pairs a second), then scores the
  survivors and refines the best with every prime up to 10⁸.
* **The checks.** Processor and card self-tests; an independent search for 1 to 6 digits; exact values from class
  numbers for the 5 finalists of every size up to 36 digits (the winner never changes); a proven range for every
  best value (assuming the Riemann hypothesis for the two L-functions); and a direct count of twin values for
  n < 100,000, which agrees with the prediction at every size.

Every test was written down, with its pass mark and a prediction, before it was run: [`TESTS.md`](TESTS.md).
What was found, in order: [`LOG.md`](LOG.md). Earlier work checked: [`research/prior_work.md`](research/prior_work.md).

## Running it

    pip install -r requirements.txt
    python tests/test_cpu.py                         processor checks (no card needed)
    python software/twin_gpu.py selftest             the card against plain Python
    python software/twin_digits.py plan 1 75         how each size will be searched
    python software/twin_digits.py run 1 75 2        sizes 1 to 75, two minutes a size from 20 digits
    python software/twin_digits.py run 20 75 2 --v2  run 2: each size takes the forced classes in its own order
    python software/twin_digits.py count             direct count of twin values for every best A
    python software/twin_verify.py finalists 36      exact values for the finalists (needs cypari)
    python software/twin_verify.py finalists 36 --run v2   the same for run 2's new best sizes
    python software/twin_verify.py interval          proven ranges for every best value (card)
    python software/twin_record.py                   rebuild the table and the graph

The first `interval` run sieves the primes below 10⁹ once and keeps them in `results/` (about 200 MB).

### Control panel

    python panel/server.py

opens a page on this computer only (http://127.0.0.1:8790): start and stop searches, run the checks, and watch the
log, the live table (run 1 and run 2 side by side) and the graphs, which redraw by themselves after each size. It
also follows a search started from the command line. It runs one job at a time and will not start a card job while a search holds the
card.

## Programs

| program | what it does |
|---|---|
| `software/twin_math.py` | the constant, residue tables, C(A), C(A+2) and R, direct counts (processor only) |
| `software/twin_gpu.py` | the card search: residue lists paired by the Chinese remainder theorem, bit-sliced sieve, scoring, refinement; `selftest` |
| `software/twin_digits.py` | one size at a time: every odd A up to 12 digits, sweeps for 13 to 19, forced progressions from 20; `plan`, `run`, `count` |
| `software/twin_verify.py` | exact values (`exact`, `finalists`) and proven ranges (`interval`) |
| `software/certify.py`, `software/bach_bound.py` | the single-constant tools these use (from the earlier project) |
| `software/twin_record.py`, `software/twin_figures.py` | the table, the README table and the figures |
| `software/check_small.py` | sizes 1 to 6 recomputed on the processor, independently of the card code |
| `panel/` | the control panel |
| `report/build_twin_paper.js` | builds the paper from the result files (`npm install docx`) |

## Related

The same question for a single quadratic n² + n + A, from 2 to 150 digits:
[prime-rich-quadratics](https://github.com/Neon-Sparks/prime-rich-quadratics). This project reuses its search engine
with the twin tables.

## Licence and credits

GPL-3.0 (see `LICENSE`). The programs, computations and text were produced with the help of an AI system (Claude,
Anthropic) under the author's direction. Not reviewed by a specialist; corrections are welcome as issues.
