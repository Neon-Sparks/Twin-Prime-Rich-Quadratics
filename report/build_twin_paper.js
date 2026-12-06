// Builds the paper on the twin-rich quadratics project as a Word file. Every number is read from the result files
// (results/twin_record.json, results/twin_digits.json, results/twin_finalists.json, results/twin_finalists_v2.json) except
// the few from the test record
// (TESTS.md), which are marked where they appear.
//   node report/build_twin_paper.js        (needs the docx package: npm install docx, or set NODE_PATH)
// Output: paper/Twin_rich_quadratics_paper.docx  (the PDF is made from it with LibreOffice)
const fs = require("fs");
const path = require("path");
const docx = require("docx");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, Table, TableRow, TableCell, WidthType, ShadingType, BorderStyle,
  AlignmentType, ImageRun, LevelFormat, Footer, PageNumber, XmlComponent, VerticalAlign,
  Math: OMath, MathRun, MathFraction, MathSubScript, MathSuperScript, MathSum,
  MathRoundBrackets, createMathNAryProperties, createMathSubScriptElement, createMathSuperScriptElement, createMathBase,
} = docx;

const ROOT = path.join(__dirname, "..");
const RES = path.join(ROOT, "results");
const FIG = path.join(ROOT, "report", "figures");
const OUTDIR = path.join(ROOT, "paper");
const J = (f) => JSON.parse(fs.readFileSync(path.join(RES, f), "utf8"));
const rec = J("twin_record.json");
const digitsAll = J("twin_digits.json");
const runs1 = digitsAll.sizes;
const runs2 = (digitsAll.runs || {}).v2 || {};
const fin = J("twin_finalists.json");
const fin2 = fs.existsSync(path.join(RES, "twin_finalists_v2.json")) ? J("twin_finalists_v2.json") : {};
const REPO = "https://github.com/Neon-Sparks/Twin-Prime-Rich-Quadratics";

const FONT = "Cambria", MONO = "Consolas", INK = "000000", INK2 = "444444", RULE = "999999";
const CONTENT = 9026; // A4, 1-inch margins (DXA)

// ---------------------------------------------------------------- numbers from the results ----------
const sizes = Object.keys(rec).map(Number).sort((a, b) => a - b);
const B = (D) => rec[String(D)];
const R1 = (D) => runs1[String(D)];
const fromRun2 = (D) => String(B(D).found_by || "").includes("v2");
const F = (D) => (fromRun2(D) ? fin2[String(D)] : fin[String(D)]);
const exactOf = (D) => (F(D) && F(D).winner_same && F(D).exact_winner === B(D).A ? F(D).exact_winner_C2 : null);
const hOf = (D) => { const f = F(D); if (!f) return null; const e = f.finalists.find((x) => x.A === B(D).A); return e ? [e.h_A, e.h_A2] : null; };
const C2 = (D) => (exactOf(D) !== null ? exactOf(D) : B(D).C2_1e8);
const exactSizes = sizes.filter((D) => exactOf(D) !== null);
const finSizes = Object.keys(fin).map(Number).filter((D) => fin[String(D)].winner_same !== undefined).sort((a, b) => a - b);
const finKept = finSizes.filter((D) => F(D).winner_same).length;
const finOrder = finSizes.filter((D) => F(D).order_same).length;
const finDiff = Math.max(...finSizes.map((D) => F(D).largest_rel_diff));
const finCount = finSizes.reduce((a, D) => a + F(D).finalists.length, 0);
const verified = sizes.filter((D) => B(D).verified && B(D).verified.C2_low !== undefined);
const outside = verified.filter((D) => !B(D).verified.estimate_inside).length;
const hw = (D) => B(D).verified.half_width_percent;
const widest = verified.length ? Math.max(...verified.map(hw)) : NaN;
const exactOutside = verified.filter((D) => exactOf(D) !== null && !(B(D).verified.C2_low <= exactOf(D) && exactOf(D) <= B(D).verified.C2_high)).length;
const counted = sizes.filter((D) => B(D).twins_found !== undefined);
const zmax = counted.reduce((a, D) => (Math.abs(B(D).count_z) > Math.abs(B(a).count_z) ? D : a), counted[0]);
const zout = counted.filter((D) => Math.abs(B(D).count_z) > 3).length;
const zmean = counted.reduce((a, D) => a + B(D).count_z, 0) / counted.length;
const zsd = Math.sqrt(counted.reduce((a, D) => a + (B(D).count_z - zmean) ** 2, 0) / counted.length);
const spread = (D) => { const b = B(D); const v = [b.C2_1e6, b.C2_1e7, b.C2_1e8]; return (Math.max(...v) - Math.min(...v)) / b.C2_1e8; };
const worstSpreadD = sizes.reduce((a, D) => (spread(D) > spread(a) ? D : a), sizes[0]);
const maxD = sizes.reduce((mx, D) => (C2(D) > C2(mx) ? D : mx), sizes[0]);
// the split of C2 among run 1's winners (Figure 3), and run 2 against run 1 (Section 5.4)
const W1 = (D) => R1(D).best[0], W2 = (D) => runs2[String(D)].best[0];
const mod5of = (b) => Number(BigInt(b.A) % 5n);
const ratioOf = (b) => b.C_A_1e8 / b.C_A2_1e8;
const r2 = sizes.filter((D) => mod5of(W1(D)) === 2), r4 = sizes.filter((D) => mod5of(W1(D)) === 4);
const rng = (a) => [Math.min(...a), Math.max(...a)];
const r2r = rng(r2.map((D) => ratioOf(W1(D)))), r4r = rng(r4.map((D) => ratioOf(W1(D))));
const run2Sizes = Object.keys(runs2).map(Number).sort((a, b) => a - b);
const run2Last = Math.max(...run2Sizes);
const cmpSizes = run2Sizes.filter((D) => D >= 26);
const dif = (D) => W2(D).C2_1e8 - W1(D).C2_1e8;
const higher = cmpSizes.filter((D) => dif(D) > 1e-9), lower = cmpSizes.filter((D) => dif(D) < -1e-9);
const sameA = run2Sizes.filter((D) => W2(D).A === W1(D).A);
const dmean = cmpSizes.reduce((a, D) => a + dif(D), 0) / cmpSizes.length;
const dsd = Math.sqrt(cmpSizes.reduce((a, D) => a + (dif(D) - dmean) ** 2, 0) / (cmpSizes.length - 1));
const dmaxD = cmpSizes.reduce((a, D) => (dif(D) > dif(a) ? D : a), cmpSizes[0]);
const dminD = cmpSizes.reduce((a, D) => (dif(D) < dif(a) ? D : a), cmpSizes[0]);
const meanOf = (a) => a.reduce((s, D) => s + dif(D), 0) / a.length;
const c4 = cmpSizes.filter((D) => mod5of(W2(D)) === 4), c2 = cmpSizes.filter((D) => mod5of(W2(D)) === 2);
const s30 = run2Sizes.filter((D) => D >= 30);
const q2 = rng(s30.filter((D) => mod5of(W2(D)) === 2).map((D) => ratioOf(W2(D))));
const q4 = rng(s30.filter((D) => mod5of(W2(D)) === 4).map((D) => ratioOf(W2(D))));
const newBest = sizes.filter(fromRun2);
const fin2Sizes = Object.keys(fin2).map(Number).filter((D) => fin2[String(D)].winner_same !== undefined).sort((a, b) => a - b);
const fin2Kept = fin2Sizes.filter((D) => fin2[String(D)].winner_same).length;
const fin2Diff = fin2Sizes.length ? Math.max(...fin2Sizes.map((D) => fin2[String(D)].largest_rel_diff)) : 0;
const fin2Count = fin2Sizes.reduce((a, D) => a + fin2[String(D)].finalists.length, 0);
const run2Minutes = 50; // run 2: 11:34 to 12:24 on 6 December 2026, stopped by the author after 48 digits (results/runs_ledger.txt)
const maxCA = sizes.reduce((a, D) => (B(D).C_A_1e8 > B(a).C_A_1e8 ? D : a), sizes[0]);
const f4 = (x) => x.toFixed(4), f5 = (x) => x.toFixed(5), f7 = (x) => x.toFixed(7);
const sci = (x, d = 2) => { const e = Math.floor(Math.log10(x)); return `${(x / 10 ** e).toFixed(d)} × 10^{${e}}`; };
const gb = (n) => Number(n).toLocaleString("en-GB");
const andList = (a) => (a.length > 1 ? a.slice(0, -1).join(", ") + " and " + a[a.length - 1] : String(a[0]));
const showC2 = (D) => (exactOf(D) !== null ? f7(exactOf(D)) : f5(B(D).C2_1e8)) + (fromRun2(D) ? "†" : "");
const rate = (D) => (R1(D).pairings_done || R1(D).pairings_total) / R1(D).card_seconds;
const forcedSizes = sizes.filter((D) => R1(D).method === "forced");
const rates = forcedSizes.filter((D) => R1(D).card_seconds > 60).map(rate);
const oneSeed = forcedSizes.filter((D) => R1(D).seeds === 1);
const brute12 = R1(12);
const runMinutes = 134; // run 1: 08:42 to 10:56 on 6 December 2026 (results/runs_ledger.txt)

// ---------------------------------------------------------------- text helpers ----------
function runs(text, base = {}) {
  const out = [];
  const re = /(\*\*[^*]+\*\*|__[^_]+__|`[^`]+`|\^\{[^}]+\}|_\{[^}]+\})/g;
  let last = 0, mt;
  while ((mt = re.exec(text))) {
    if (mt.index > last) out.push(new TextRun({ text: text.slice(last, mt.index), ...base }));
    const t = mt[0];
    if (t.startsWith("**")) out.push(...runs(t.slice(2, -2), { ...base, bold: true }));
    else if (t.startsWith("__")) out.push(...runs(t.slice(2, -2), { ...base, italics: true }));
    else if (t.startsWith("`")) out.push(new TextRun({ text: t.slice(1, -1), ...base, font: MONO, size: (base.size || 22) - 3 }));
    else if (t.startsWith("^{")) out.push(new TextRun({ text: t.slice(2, -1), ...base, superScript: true }));
    else out.push(new TextRun({ text: t.slice(2, -1), ...base, subScript: true }));
    last = re.lastIndex;
  }
  if (last < text.length) out.push(new TextRun({ text: text.slice(last), ...base }));
  return out;
}
const SPC = { after: 130, line: 280 };
const p = (text, o = {}) => new Paragraph({ children: runs(text, o.run || {}), alignment: AlignmentType.JUSTIFIED, spacing: SPC, ...o.para });
const sec = (text) => new Paragraph({ heading: HeadingLevel.HEADING_1, children: runs(text) });
const sub = (text) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: runs(text) });
const bullets = (items) => items.map((t) => new Paragraph({ numbering: { reference: "bullets", level: 0 }, children: runs(t), alignment: AlignmentType.JUSTIFIED, spacing: { after: 70, line: 280 } }));
const labelled = (label, text) => new Paragraph({ children: [new TextRun({ text: label + ". ", bold: true }), ...runs(text, { italics: true })], alignment: AlignmentType.JUSTIFIED, spacing: { before: 120, after: 130, line: 280 } });
const proof = (text) => new Paragraph({ children: [new TextRun({ text: "Proof. ", italics: true }), ...runs(text + " □")], alignment: AlignmentType.JUSTIFIED, spacing: SPC });

// ---- equations (Office Math) ----
const m = (t) => new MathRun(t);
const fr = (a, b) => new MathFraction({ numerator: [].concat(a), denominator: [].concat(b) });
const sb = (base, s) => new MathSubScript({ children: [].concat(base), subScript: [].concat(s) });
const sp = (base, s) => new MathSuperScript({ children: [].concat(base), superScript: [].concat(s) });
const br = (x) => new MathRoundBrackets({ children: [].concat(x) });
const sum = (s, body) => new MathSum({ children: [].concat(body), subScript: [].concat(s) });
class MathProd extends XmlComponent {
  constructor({ children, subScript }) {
    super("m:nary");
    this.root.push(createMathNAryProperties({ accent: "∏", hasSuperScript: false, hasSubScript: true, limitLocationVal: "undOvr" }));
    this.root.push(createMathSubScriptElement({ children: subScript }));
    this.root.push(createMathSuperScriptElement({ children: [] }));
    this.root.push(createMathBase({ children }));
  }
}
const prod = (s, body) => new MathProd({ children: [].concat(body), subScript: [].concat(s) });
const chi = (i) => sb(m("χ"), m(String(i)));
let eqN = 0;
const EQ = {};
class MathPara extends XmlComponent {
  constructor(child) { super("m:oMathPara"); this.root.push(child); }
}
const NOB = { style: BorderStyle.NONE, size: 0, color: "FFFFFF" };
const NOBS = { top: NOB, bottom: NOB, left: NOB, right: NOB, insideHorizontal: NOB, insideVertical: NOB };
function eq(key, parts) {
  eqN += 1; EQ[key] = eqN;
  const wn = 800, we = CONTENT - 2 * wn;
  const c = (w, children) => new TableCell({ borders: NOBS, width: { size: w, type: WidthType.DXA }, verticalAlign: VerticalAlign.CENTER, children });
  return new Table({ width: { size: CONTENT, type: WidthType.DXA }, columnWidths: [wn, we, wn], borders: NOBS,
    rows: [new TableRow({ cantSplit: true, children: [
      c(wn, [new Paragraph({ children: [] })]),
      c(we, [new Paragraph({ spacing: { before: 60, after: 60 }, children: [new MathPara(new OMath({ children: parts }))] })]),
      c(wn, [new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun(`(${eqN})`)] })]),
    ] })] });
}
const E = (k) => `(${EQ[k]})`;

// ---- figures and tables ----
let figN = 0, tabN = 0;
function figure(file, wpx, hpx, caption) {
  figN += 1;
  const w = 600, h = Math.round((w * hpx) / wpx);
  return [
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 160, after: 80 }, keepNext: true,
      children: [new ImageRun({ type: "png", data: fs.readFileSync(path.join(FIG, file)), transformation: { width: w, height: h },
        altText: { title: `Figure ${figN}`, description: caption, name: `figure${figN}` } })] }),
    new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { after: 220, line: 260 }, children: [new TextRun({ text: `Figure ${figN}. `, bold: true, size: 20 }), ...runs(caption, { size: 20 })] }),
  ];
}
const border = { style: BorderStyle.SINGLE, size: 4, color: RULE };
const borders = { top: border, bottom: border, left: border, right: border };
function table(caption, head, rows, widths, opts = {}) {
  tabN += 1;
  const sz = opts.size || 18, tw = widths.reduce((a, b) => a + b, 0);
  const al = (i) => (opts.align && opts.align[i]) || AlignmentType.LEFT;
  const font = (i) => (opts.mono && opts.mono.includes(i) ? { font: MONO } : {});
  const cell = (t, i, isHead) => new TableCell({
    borders, width: { size: widths[i], type: WidthType.DXA }, margins: { top: 40, bottom: 40, left: 80, right: 80 },
    shading: isHead ? { fill: "E8E8E8", type: ShadingType.CLEAR, color: "auto" } : undefined,
    children: [new Paragraph({ alignment: isHead ? AlignmentType.LEFT : al(i), children: runs(String(t), { size: sz, bold: isHead, ...(isHead ? {} : font(i)) }) })],
  });
  return [
    new Paragraph({ spacing: { before: 160, after: 80 }, keepNext: true, alignment: AlignmentType.JUSTIFIED, children: [new TextRun({ text: `Table ${tabN}. `, bold: true, size: 20 }), ...runs(caption, { size: 20 })] }),
    new Table({ width: { size: tw, type: WidthType.DXA }, columnWidths: widths,
      rows: [new TableRow({ tableHeader: true, children: head.map((t, i) => cell(t, i, true)) }), ...rows.map((r) => new TableRow({ cantSplit: true, children: r.map((t, i) => cell(t, i, false)) }))] }),
    new Paragraph({ spacing: { after: 160 }, children: [] }),
  ];
}
const R = AlignmentType.RIGHT, L = AlignmentType.LEFT;
function code(lines) {
  return lines.map((t, i) => new Paragraph({ spacing: { after: i === lines.length - 1 ? 160 : 0, line: 250 }, indent: { left: 400 },
    children: [new TextRun({ text: t, font: MONO, size: 17 })] }));
}

// ---------------------------------------------------------------- references ----------
const REFS = [
  ["hl", "G. H. Hardy and J. E. Littlewood, Some problems of ‘Partitio numerorum’ III: on the expression of a number as a sum of primes, Acta Math. 44 (1923), 1–70."],
  ["bh", "P. T. Bateman and R. A. Horn, A heuristic asymptotic formula concerning the distribution of prime numbers, Math. Comp. 16 (1962), 363–367."],
  ["azfg", "S. L. Aletheia-Zomlefer, L. Fukshansky and S. R. Garcia, The Bateman–Horn conjecture: heuristics, history, and applications, Expo. Math. 38 (2020), 430–479."],
  ["shanks", "D. Shanks, On the conjecture of Hardy & Littlewood concerning the number of primes of the form n² + a, Math. Comp. 14 (1960), 321–332."],
  ["oeis", "OEIS Foundation Inc., The On-Line Encyclopedia of Integer Sequences, sequences A087090 and A331940."],
  ["fw", "K. S. Fung and H. C. Williams, Quadratic polynomials which have a high density of prime values, Math. Comp. 55 (1990), 345–353."],
  ["jw", "M. J. Jacobson Jr. and H. C. Williams, New quadratic polynomials with high densities of prime values, Math. Comp. 72 (2003), 499–519."],
  ["prq", "M. Christopher, Quadratic polynomials n² + n + A with large Hardy–Littlewood constants: a GPU search for every number of digits of A from 2 to 150, preprint, 2026, https://github.com/Neon-Sparks/prime-rich-quadratics."],
  ["bern", "D. J. Bernstein, Doubly focused enumeration of locally square polynomial values, in: High Primes and Misdemeanours, Fields Inst. Commun. 41, Amer. Math. Soc., 2004, 69–76."],
  ["ekn", "A.-S. Elsenhans, J. Klüners and F. Nicolae, Imaginary quadratic number fields with class groups of small exponent, arXiv:1803.02056, 2018."],
  ["trw", "H. te Riele and H. C. Williams, New computations concerning the Cohen–Lenstra heuristics, Experiment. Math. 12 (2003), 99–113."],
  ["bach", "E. Bach, Improved approximations for Euler products, in: Number Theory (Halifax, NS, 1994), CMS Conf. Proc. 15, Amer. Math. Soc., 1995, 13–28."],
  ["cohen", "H. Cohen, A Course in Computational Algebraic Number Theory, Graduate Texts in Mathematics 138, Springer, 1993."],
  ["pari", "The PARI Group, PARI/GP, Université de Bordeaux (function quadclassunit)."],
  ["bpsw", "R. Baillie and S. S. Wagstaff Jr., Lucas pseudoprimes, Math. Comp. 35 (1980), 1391–1417."],
];
const cite = (...ks) => "[" + ks.map((k) => REFS.findIndex((r) => r[0] === k) + 1).join(", ") + "]";

// ---------------------------------------------------------------- tables ----------
const localRows = [3, 5, 7, 11, 13].map((q) => {
  const ws = [];
  for (let a = 0; a < q; a++) {
    const leg = (x) => { x = ((x % q) + q) % q; if (x === 0) return 0; let r = 1, b = x, e = (q - 1) / 2; while (e) { if (e & 1) r = (r * b) % q; b = (b * b) % q; e >>= 1; } return r === 1 ? 1 : -1; };
    const d1 = 1 - 4 * a, d2 = d1 - 8;
    ws.push(2 + leg(d1) + leg(d2));
  }
  const wmin = Math.min(...ws);
  const best = ws.map((w, a) => [w, a]).filter(([w]) => w === wmin).map(([, a]) => a);
  const imp = ws.map((w, a) => [w, a]).filter(([w]) => w >= q).map(([, a]) => a);
  return [q, ws.join(", "), wmin, best.join(", "), imp.length ? imp.join(", ") : "—"];
});
const cfgSel = [12, 13, 16, 19, 20, 25, 30, 40, 50, 60, 75];
const cfgRows = cfgSel.map((D) => {
  const r = R1(D), c = r.config || {};
  if (r.method.startsWith("every")) return [D, "every odd A", "—", "—", sci(r.candidates_scored), "—", "—", sci(r.candidates_scored / r.card_seconds)];
  const sweep = r.method === "sweep";
  const filt = `${c.masks.length}; ${c.masks[c.masks.length - 1]}`;
  return [D, sweep ? `sweep below ${c.primorial_of}#` : `forced, p₀ = ${c.p0}` + (c.left_out ? `, r = ${c.left_out}` : ""), filt,
    sci(c.pairings), sci(r.pairings_done || r.pairings_total), sweep ? "—" : `${r.seeds}${r.last_seed_complete ? "" : "*"}`,
    sci(r.survivors), r.card_seconds >= 1 ? sci(rate(D)) : "under 1 s"];
});
const sel = [2, 5, 10, 12, 15, 19, 20, 25, 30, 36, 40, 50, 60, 70, 75].map((D) => {
  const v = B(D).verified;
  return [D, showC2(D), f4(B(D).C_A_1e8), f4(B(D).C_A2_1e8), v ? `±${hw(D).toFixed(2)}%` : "—", (R1(D).method.startsWith("every") ? "every odd A" : R1(D).method) + (fromRun2(D) ? ", run 2" : "")];
});
const appRows = sizes.map((D) => {
  const b = B(D), v = b.verified, h = hOf(D);
  return [D, showC2(D), f4(b.C_A_1e8), f4(b.C_A2_1e8), v ? `${v.C2_low.toFixed(4)} – ${v.C2_high.toFixed(4)}` : "—",
    h ? `${gb(h[0])}; ${gb(h[1])}` : "—", b.twins_found !== undefined ? `${gb(b.twins_found)} (${gb(Math.round(b.twins_expected))})` : "—"];
});
const aRows = sizes.map((D) => [D, B(D).A]);

// ---------------------------------------------------------------- body ----------
const T1 = "Pairs of quadratic polynomials n² + n + A and n² + n + A + 2 with large twin-prime constants: a GPU search for every number of digits of A from 1 to 75";
const c41 = B(2), c5 = B(5);
const body = [
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 480, after: 240 }, children: [new TextRun({ text: T1, bold: true, size: 32 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 80 }, children: [new TextRun({ text: "Malcolm Christopher", size: 24 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 80 }, children: [new TextRun({ text: "6 December 2026 · preprint, not peer reviewed", size: 20, color: INK2 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 320 }, children: [new TextRun({ text: `Software and data: ${REPO}`, size: 20, color: INK2 })] }),
  new Paragraph({ alignment: AlignmentType.JUSTIFIED, indent: { left: 500, right: 500 }, spacing: { after: 120, line: 270 },
    children: [new TextRun({ text: "Abstract. ", bold: true, size: 20 }), ...runs(
      `For odd A > 0 the values of f(n) = n² + n + A and f(n) + 2 are odd, and the Bateman–Horn conjecture predicts that both are prime for about 4·C₂(A)·Σ 1/(ln f(n) ln(f(n) + 2)) values of n < N, where the twin constant C₂(A) is an Euler product and equals 1 for two random odd numbers of the same size. We ask which A of a given number of digits d makes C₂(A) largest, and answer it as far as we could for every d from 1 to 75. Euler's A = 41 is the best two-digit value, with C₂ = ${f5(C2(2))}. For d ≤ 12 every odd A of that size is examined; for 13 ≤ d ≤ 19 we sweep every A below a primorial that lies in the best residue class at each of its primes, and for d ≥ 20 we search arithmetic progressions on which those classes are forced. Candidates come from pairing two lists of residues by the Chinese remainder theorem and filtering them with a bit-sliced sieve on a consumer GPU at about ${sci(Math.min(...rates), 1)} to ${sci(Math.max(...rates), 1)} pairings per second. The best value found rises from ${f4(C2(10))} at 10 digits and ${f4(C2(20))} at 20 to ${f4(C2(maxD))} at ${maxD} digits. A second run, which takes the forced residue classes in a different order at each size and was stopped at ${run2Last} digits, reproduces the complete sizes 20 to 25 and raises the best value at ${newBest.length} sizes, by up to ${dif(dmaxD).toFixed(2)}; it shows that above about 28 digits a two-minute search returns a sample of the attainable values rather than the maximum. Each best value has a proven interval, valid under the Riemann hypothesis for the two Dirichlet L-functions involved; for d ≤ 36 the exact value is computed from two class numbers, and for every size the number of twin values below n = 100,000 agrees with the prediction. We found no earlier search of this kind. Above 12 digits the searches are not exhaustive, and the values are lower bounds for the true maxima.`, { size: 20 })] }),
  new Paragraph({ alignment: AlignmentType.JUSTIFIED, indent: { left: 500, right: 500 }, spacing: { after: 300, line: 270 },
    children: [new TextRun({ text: "Keywords: ", bold: true, size: 20 }), ...runs("twin primes; prime-producing polynomials; Bateman–Horn conjecture; class numbers; sieving; GPU computation. ", { size: 20 }),
      new TextRun({ text: "MSC 2020: ", bold: true, size: 20 }), ...runs("11N32, 11N36, 11Y16, 11R29.", { size: 20 })] }),

  // 1
  sec("1. Introduction"),
  p(`Euler's polynomial n² + n + 41 takes prime values unusually often. Its values and those of n² + n + 43 are also both prime unusually often; the n for which this happens are listed in OEIS A087090 ${cite("oeis")}. How often a pair of polynomials is expected to be prime together is described by the conjecture of Bateman and Horn ${cite("bh")}, which extends the conjectures of Hardy and Littlewood ${cite("hl")}: the number of n < N at which both are prime is asymptotically a constant times a simple integral, and the constant is an Euler product that records how many residues modulo each prime p make one of the values divisible by p ${cite("azfg")}.`),
  p("For the pair f(n) = n² + n + A and f(n) + 2 = n² + n + A + 2 with A odd and positive, both values are odd for every n, and we normalise the constant so that it equals 1 for two random odd numbers of the same size (Section 2). We call it the __twin constant__ C₂(A). A large C₂(A) means that the two quadratics jointly avoid many small prime divisors, and so give twin primes — pairs of primes that differ by 2 — far more often than random numbers would."),
  p(`For a single quadratic n² + n + A the analogous question, which A of a given size has the largest Hardy–Littlewood constant, has been studied for decades ${cite("fw", "jw")}, and the author recently searched every size from 2 to 150 digits ${cite("prq")}. For the twin pair we found no such search. A literature check (OEIS, the survey ${cite("azfg")}, MathWorld, arXiv and Prime Puzzles) turned up only lists of n for A = 41, constants for single fixed pairs such as Shanks' pair (n − 1)² + 1, (n + 1)² + 1 ${cite("shanks")}, and races for runs of consecutive twin values. To our knowledge the values below are the first of their kind.`),
  p("This paper reports the largest C₂(A) we could find for every number of decimal digits d of A from 1 to 75. Our contributions are:"),
  ...bullets([
    "the decomposition C₂ = C(A) · C(A + 2) · R into the two single constants and a rapidly converging correction R, which gives exact values from class numbers and proven intervals from known bounds for single constants (Section 2);",
    "an adaptation of a GPU search engine built for single quadratics to the twin pair, in which only the residue tables change (Section 3);",
    `a table of the best values found for 1 ≤ d ≤ 75, exhaustive for d ≤ 12, with a proven interval at every size, exact values for d ≤ 36 and a direct count of twin values for every entry (Sections 4 and 5);`,
    "an account of how the search settings shaped one visible feature of the results, the split of C₂ between the two quadratics, and a second run that measures how far a two-minute search is from the maximum (Sections 5.3 and 5.4).",
  ]),
  p("We do not claim new mathematics. The constant, the class number formula, the verification methods and the idea of forcing values to avoid small primes are known; what is new is the question, the implementation and the numbers. The Bateman–Horn conjecture is unproven, so C₂(A) is a prediction of density rather than a theorem about it; Section 4.5 checks the prediction directly."),

  // 2
  sec("2. The twin constant"),
  sub("2.1. Definition"),
  p("Let A be a positive odd integer, f(n) = n² + n + A and g(n) = f(n) + 2. Their discriminants are D₁ = 1 − 4A and D₂ = 1 − 4(A + 2) = D₁ − 8, both negative and ≡ 5 (mod 8). For an odd prime p write χ_{i}(p) = (D_{i}/p) for the Legendre symbol, and let w(p) be the number of residues n mod p for which p divides f(n)g(n). Since f(n) ≡ 0 (mod p) is equivalent to (2n + 1)² ≡ D₁ (mod p), f has 1 + χ₁(p) roots modulo p, and g has 1 + χ₂(p). The two never share a root, because f ≡ g (mod p) would need 2 ≡ 0. Hence"),
  eq("w", [m("w"), br(m("p")), m(" = 2 + "), chi(1), br(m("p")), m(" + "), chi(2), br(m("p")), m(",    p odd")]),
  p("and w(2) = 0, since n² + n is always even and A is odd. The Bateman–Horn conjecture predicts that the number of n with 1 ≤ n < N for which f(n) and g(n) are both prime is"),
  eq("count", [sb(m("π"), m("A")), br(m("N")), m("  ∼  4 "), sb(m("C"), m("2")), br(m("A")), m(" "), sum([m("1≤n<N")], [fr(m("1"), [m("ln f"), br(m("n")), m(" · ln g"), br(m("n"))])])]),
  p("as N → ∞, with"),
  eq("C2", [sb(m("C"), m("2")), br(m("A")), m(" = "), prod([m("p>2")], [fr([m("1 − w"), br(m("p")), m("/p")], sp(br([m("1 − 1/p")]), m("2")))])]),
  p(`The factor 4 = (1 − 0/2)/(1 − 1/2)² is the contribution of p = 2: two random odd numbers near x are both prime with probability about 4/(ln x)², so ${E("count")} says that the pair gives C₂(A) times as many twin values as two random odd numbers of the same size. A prime with w(p) = 0 contributes the factor (p/(p − 1))², with w(p) = 1 the factor p/(p − 1), and with w(p) = 2 the factor p(p − 2)/(p − 1)² < 1. If w(p) = p for some p, one of the two values is always divisible by p and the pair gives at most finitely many twin primes; we then set C₂(A) = 0.`),
  sub("2.2. The small primes"),
  p("The factors at small primes decide the most. Table 1 lists w(p) for every residue of A modulo p for the first odd primes. At p = 3 and p = 5 no residue makes w(p) = 0: for each A, one of D₁, D₂ is a non-zero square or divisible by p. The best possible is w = 1, attained by the single class A ≡ 2 (mod 3) and the two classes A ≡ 2, 4 (mod 5). The class A ≡ 1 (mod 3) gives w(3) = 3, so for such A one of f(n), g(n) is always divisible by 3. At every prime p ≥ 7 the best is w(p) = 0, which needs both D₁ and D₂ to be non-residues; this happens for about a quarter of the residues of A, against half for a single quadratic. Good values of A are therefore fixed modulo 3 and 7, and each further prime keeps about a quarter of the remaining candidates. For odd A the two best classes at 5 are exactly the A whose last decimal digit is 7 (A ≡ 2 mod 5) or 9 (A ≡ 4 mod 5); Section 5.5 discusses what this does and does not imply."),
  ...table("w(p) for A ≡ 0, 1, …, p − 1 (mod p), the smallest value, the residues attaining it (the best classes) and the residues for which w(p) = p (no twins possible).",
    ["p", "w(p) for A ≡ 0, 1, …, p − 1", "min", "best classes", "w = p"], localRows, [500, 4026, 700, 2300, 1500], { align: [L, L, R, L, L] }),
  sub("2.3. Splitting into single constants"),
  p(`For a single quadratic n² + n + A the Hardy–Littlewood constant, normalised in the same way, is C(A) = ∏_{p>2} (1 − χ₁(p)/(p − 1)) ${cite("prq")}, and C(A + 2) is the same with χ₂. Comparing the factors at p gives`),
  eq("split", [sb(m("C"), m("2")), br(m("A")), m(" = C"), br(m("A")), m(" · C"), br(m("A + 2")), m(" · R"), br(m("A"))]),
  eq("R", [m("R"), br(m("A")), m(" = "), prod([m("p>2")], [br([m("1 − "), fr([m("(1 + χ₁)(1 + χ₂)")], [m("(p − 1 − χ₁)(p − 1 − χ₂)")])])])]),
  p("where χ₁ and χ₂ stand for χ₁(p) and χ₂(p). Indeed the factor of C₂ at p is p(p − 2 − χ₁ − χ₂)/(p − 1)², that of C(A)C(A + 2) is (p − 1 − χ₁)(p − 1 − χ₂)/(p − 1)², and the difference of the two numerators is (1 + χ₁)(1 + χ₂). Every factor of R is at most 1 and at least 1 − 4/(p − 2)², so R converges absolutely, and truncating it at 10⁸ changes it by less than 5 × 10^{−8} relative. The split shows what the twin condition costs: C₂ can only be large when both single constants are large, but the residues of A that make C(A) large and those that make C(A + 2) large are not the same."),
  sub("2.4. Exact values from class numbers"),
  p(`Each single constant has an exact expression through Dirichlet's class number formula ${cite("cohen", "prq")}. With h(D) the class number of the discriminant D < −4 and L(1, χ_{D}) = π h(D)/|D|^{1/2},`),
  eq("exact", [m("C"), br(m("A")), m(" = "), fr(m("2"), [m("3 L"), br([m("1, "), sb(m("χ"), sb(m("D"), m("1")))])]), m(" "), prod([m("p>2")], fr([m("1 − "), chi(1), m("/"), br(m("p − 1"))], [m("1 − "), chi(1), m("/p")]))]),
  p(`and the same for C(A + 2) with D₂. The products in ${E("exact")} converge like Σ p^{−2}, so the primes below 10⁷ give them to better than 10^{−8}. Together with ${E("split")} this gives C₂(A) from two class numbers to about seven decimal places. The plain product ${E("C2")}, by contrast, converges slowly; truncated at 10⁸ it is accurate to about three or four decimal places.`),

  // 3
  sec("3. The search"),
  p(`A search at size d produces candidates A whose two quadratics avoid many small primes, scores them by a truncated product, and refines the best. The engine is the one built for single quadratics ${cite("prq")}; for the twin pair only the tables change, as described in Section 3.6. Three methods are used: every odd A for d ≤ 12, sweeps below a primorial for 13 ≤ d ≤ 19, and forced progressions for d ≥ 20. All computations ran on one NVIDIA GeForce RTX 4070 graphics card, with Python and CuPy.`),
  sub("3.1. Every odd A, d ≤ 12"),
  p(`Every odd A in [10^{d−1}, 10^{d}) is scored on the GPU by Σ log((1 − w(p)/p)/(1 − 1/p)²) over the odd primes below 3,000, with one table per prime indexed by A mod p, and the 20,000 best are kept. At d = 12 this covers ${sci(brute12.candidates_scored, 1)} values in ${Math.round(brute12.card_seconds)} seconds, ${sci(brute12.candidates_scored / brute12.card_seconds, 1)} values per second. Every A is examined, but the choice of the 20,000 rests on the primes below 3,000; an A outside them would have to gain more from the primes above 3,000 than the gap to the winner, and the independent check of Section 4.2 found no such case for d ≤ 6.`),
  sub("3.2. Best classes and their pairing"),
  p("For d ≥ 13 the candidates lie on an arithmetic progression A = A₀ + Lt, with L = 1 and A₀ = 0 (sweeps) or L the product of the primes up to a bound p₀ and A₀ in a best class modulo each of them (forced progressions). For a prime q ∤ L, whether A₀ + Lt lies in a best class modulo q depends only on t mod q; we call those residues of t __admissible__. Let M = M₁M₂ with M₁, M₂ products of disjoint sets of primes not dividing L (the two __groups__). By the Chinese remainder theorem every t mod M is"),
  eq("crt", [m("t ≡ "), sb(m("M"), m("2")), sb(m("u"), m("1")), m(" + "), sb(m("M"), m("1")), sb(m("u"), m("2")), m("   "), br([m("mod M")]), m(",    "), m("0 ≤ "), sb(m("u"), m("1")), m(" < "), sb(m("M"), m("1")), m(",  0 ≤ "), sb(m("u"), m("2")), m(" < "), sb(m("M"), m("2"))]),
  p(`and t is admissible at every prime of M exactly when u₁ lies in a list U₁ of admissible residues modulo M₁ and u₂ in a sorted list U₂ modulo M₂. Each pair (u₁, u₂), a __pairing__, gives one candidate. Joining residue lists in this way is well known; Bernstein's doubly focused enumeration ${cite("bern")} and the search of Elsenhans, Klüners and Nicolae for imaginary quadratic fields without small split primes ${cite("ekn")}, which combines residue lists with 64-bit vector sieving, are the closest precedents.`),
  sub("3.3. The bit-sliced sieve"),
  p("Each pairing is tested against K further __filter__ primes q₁ < … < q_{K}, taken after the groups until the expected number of survivors falls below 3 × 10⁷. Modulo q, t ≡ (M₂u₁ − εM) + M₁u₂, where ε ∈ {0, 1} records whether M₂u₁ + M₁u₂ ≥ M. For each filter prime q and residue a mod q a bit vector over U₂ is precomputed whose j-th bit is set when a + M₁u₂^{(j)} is admissible modulo q. For fixed u₁ the survivors among 64 consecutive entries of U₂ are the bitwise AND of one 64-bit word from each filter prime's table; because U₂ is sorted, ε changes once along U₂, at an index computed exactly. One GPU thread handles one pair (u₁, word), and the loop over the filter primes stops as soon as the word is zero."),
  sub("3.4. Sweeps and forced progressions"),
  p("For 13 ≤ d ≤ 19 we take L = 1 and M the smallest primorial with M ≥ 10^{d}, so that every A < M in the best class at each prime of M is enumerated (a __sweep__); those with exactly d digits are kept. For d ≥ 20 we choose p₀, the two groups and possibly one prime r ≤ p₀ moved from L to the filters, so that LM is close to 10^{d} and a large share of the progression has d digits. The starting point A₀ is fixed by a __seed__: for each prime p | L one of its best classes is drawn by a pseudo-random generator initialised with the seed, and the classes are joined by the Chinese remainder theorem. A run uses the seeds 0, 1, 2, … in turn until its two minutes per size are spent. Table 2 shows the configurations and measured throughput."),
  p("The second run (version 2 of the search, option --v2) uses the same configurations and time but chooses the classes differently. The combinations of best classes at the forced primes are numbered, and each size takes them in its own order, starting from a point drawn from the size; no combination is repeated within a size, and a size stops early once every combination has been searched completely. The class at 5 alternates: A ≡ 2 (mod 5) first at even sizes and A ≡ 4 at odd sizes. The forced residues are stored with every finalist, and the results are kept apart from those of the first run."),
  ...table(`Configurations and throughput of run 1, two minutes per size for d ≥ 20. Filters: number of filter primes and the largest. Pairings per seed: |U₁ × U₂| for one progression. Seeds: progressions searched (* the last one partly). Rate: pairings (for 12 digits, values of A) tested per second of GPU time. Source: results/twin_digits.json.`,
    ["d", "method", "filters", "pairings per seed", "pairings tested", "seeds", "survivors", "rate (s⁻¹)"],
    cfgRows, [450, 1650, 850, 1300, 1300, 650, 1300, 1526], { size: 16, align: [L, L, L, R, R, R, R, R] }),
  p(`Where a size used more than a minute of GPU time, the rate was ${sci(Math.min(...rates), 1)} to ${sci(Math.max(...rates), 1)} pairings per second. At 20 to 27 digits a progression is exhausted within seconds and several seeds are searched; at ${oneSeed.length} of the ${forcedSizes.length} forced sizes, from ${Math.min(...oneSeed)} digits up, a single progression is not exhausted in two minutes.`),
  sub("3.5. Scoring and refinement"),
  p(`Each survivor is scored on the GPU by the sum of the logarithms of the factors of ${E("C2")} over the primes above the last filter prime and below 3,000, from (u₁, u₂, ε) by table look-up. The best 300 survivors of each batch are kept; of these, up to 20,000 with exactly d digits are rescored by the exact sum over all odd primes below 10⁶, the best 400 are extended to 10⁷ and the best 40 to 10⁸, with χ₁(p) and χ₂(p) evaluated by Euler's criterion. The same pass gives C(A) and C(A + 2) to 10⁸. The 5 best by the product to 10⁸ are kept as the __finalists__ of the size, and the first of them is the reported value.`),
  sub("3.6. From single quadratics to the twin pair"),
  p(`The engine of ${cite("prq")} sees the family only through three tables: for each prime p, the best classes of A mod p, the logarithm of the local factor for each residue, and the admissible residues of t. For the twin pair the best classes are those minimising ${E("w")}, the factor is that of ${E("C2")}, and a residue with w(p) = p gets the value −10⁶, so that any candidate containing it ranks last. Because a typical prime keeps a quarter of the classes rather than half, the same filters remove candidates about twice as fast, and fewer filter primes are needed. The refinement kernel evaluates both Legendre symbols and returns the logarithms of C₂, C(A) and C(A + 2) in one pass.`),
  sub("3.7. The programs and the control panel"),
  p("The software is a small set of Python programs (Table 3). A local control panel, a web page served by the Python standard library on the computer's own address (127.0.0.1), starts runs and checks, shows the log, the live table of the current run and the graph, and has a Stop button. The panel offers only fixed actions with checked parameters, refuses requests from other pages, and will not start a second job on the graphics card while a search is running, which it detects through a lock file holding the search's process number."),
  ...table("The programs (folder software/ unless noted).", ["program", "what it does"], [
    ["twin_math.py", "the twin constant, the residue tables, C(A), C(A + 2) and R to any bound, and direct counts of twin values (processor only)"],
    ["twin_gpu.py", "the GPU kernels (masks, sieve, scoring, refinement, every-A scoring) and the search layouts; a self-test"],
    ["twin_digits.py", "one size at a time: chooses the method and configuration, runs the search, refines, records the finalists with their seeds"],
    ["twin_verify.py", "exact values from class numbers (certify.py, PARI) and proven intervals (bach_bound.py) for the best values and the finalists"],
    ["twin_record.py, twin_figures.py", "the table of best values and the figures"],
    ["check_small.py", "an independent processor search over every odd A of 1 to 6 digits"],
    ["tests/test_cpu.py", "processor checks of the formulas, the layouts and every configuration up to 150 digits"],
    ["panel/server.py, panel/index.html", "the control panel"],
  ], [2700, CONTENT - 2700], { size: 17, mono: [0] }),
  p("A run is started, for example, with"),
  ...code(["python software/twin_digits.py run 1 75 2        # sizes 1 to 75, two minutes a size from 20 digits",
    "python software/twin_digits.py run 20 75 2 --v2   # the second run (version 2 order of the classes)",
    "python software/twin_verify.py finalists 36       # exact values for the finalists up to 36 digits",
    "python software/twin_verify.py interval           # proven intervals for every best value",
    "python panel/server.py                            # the control panel, http://127.0.0.1:8790"]),
  p("Every run is listed in a ledger with its settings, and every finalist is stored with the seed of the progression that produced it, so a search can be repeated exactly."),

  // 4
  sec("4. Verification"),
  p("The numbers in this paper are checked in six independent ways. Before each experiment a pass mark and a prediction were written in a test log (TESTS.md in the repository), and the outcomes, including wrong predictions, were added afterwards."),
  sub("4.1. The programs"),
  p("The processor checks confirm formula " + E("w") + " against a direct count of roots for every residue modulo every prime below 200, the identity " + E("split") + ", and, for three layouts (a sweep, a forced progression, and one with a prime moved to the filters), that a plain Python emulation of the pairing and filtering gives exactly the list obtained by testing every t directly. The GPU self-test runs four layouts on the card and requires that the survivors are identical to the direct list, that the first-pass scores agree with Python to within 2 × 10^{−3} in the logarithm (the worst difference was 4.2 × 10^{−6}), and that the refined constants agree to nine decimal places."),
  sub("4.2. An independent search for d ≤ 6"),
  p("A separate processor program computes the product to 10⁴ for every odd A of 1 to 6 digits, extends the best 300 to 10⁵, and compares the winner with that of the GPU search. All six agree."),
  sub("4.3. Stability of the refinement"),
  p(`For every best value the products to 10⁶, 10⁷ and 10⁸ agree to within ${(100 * spread(worstSpreadD)).toFixed(3)}% (largest at ${worstSpreadD} digits), against a pass mark of 0.2%.`),
  sub("4.4. Exact values for d ≤ 36"),
  p(`For each size up to 36 digits all finalists (${finCount} values of A in all; fewer than five at a few sizes where only that many distinct values were found) were given exact values by ${E("split")} and ${E("exact")}: the two class numbers h(D₁) and h(D₂) were computed with PARI's quadclassunit ${cite("pari")}, which assumes the generalised Riemann hypothesis, and R was taken to 10⁸. This settles the effect of truncating the product on the ranking. At all ${finSizes.length} sizes the best value by the product to 10⁸ is also the best by exact value, the order of the finalists is unchanged at ${finOrder} of ${finSizes.length}, and the product to 10⁸ differs from the exact value by at most ${(100 * finDiff).toFixed(4)}%. The exact values are given in Appendix A. ${fin2Sizes.length ? `The same check was made for the ${fin2Sizes.length} sizes up to 36 digits at which the second run found a better value (${fin2Count} finalists): the winner is kept at ${fin2Kept} of ${fin2Sizes.length}, and the largest difference is ${(100 * fin2Diff).toFixed(4)}%. ` : ""}What this check cannot cover is a candidate dropped at an earlier stage of the refinement; Section 4.3 shows how little the values move between 10⁶ and 10⁸.`),
  sub("4.5. A proven interval at every size"),
  p(`For a single constant, te Riele and Williams ${cite("trw")}, refining a method of Bach ${cite("bach")}, bound |ln L(1, χ) − Σ_{i<T} a_{i} ln B(T + i, χ)| explicitly, where B(x, χ) = ∏_{q<x} q/(q − χ(q)) and the a_{i} are fixed weights, under the Riemann hypothesis for L(s, χ). We apply their formula (3-2) with T = 5 × 10⁸, using all primes below 10⁹, to C(A) and to C(A + 2) separately, exactly as in ${cite("prq")}, and combine the two intervals by ${E("split")}:`),
  eq("interval", [sb(m("C"), m("low")), br(m("A")), sb(m("C"), m("low")), br(m("A + 2")), m(" R "), sp(m("e"), m("−5×10⁻⁸")), m("  ≤  "), sb(m("C"), m("2")), br(m("A")), m("  ≤  "), sb(m("C"), m("high")), br(m("A")), sb(m("C"), m("high")), br(m("A + 2")), m(" R")]),
  p(`with R the product to 10⁸, which is an upper bound for the full product. The assumption is the Riemann hypothesis for L(s, χ_{D₁}) and L(s, χ_{D₂}). A computer-checked (Lean) proof of the Riemann hypothesis for Dirichlet L-functions was reported on 20 November 2026 but has not yet appeared in a refereed account, so we state the intervals as conditional. ${verified.length === sizes.length ? `All ${verified.length} best values were verified` : `${verified.length} of the ${sizes.length} best values were verified`}; ${outside === 0 ? "every" : `${verified.length - outside}`} estimate lies inside its interval${exactSizes.length ? `, and ${exactOutside === 0 ? "every" : "not every"} exact value of Section 4.4 lies inside its interval` : ""}. The half-width is ${verified.length ? `${hw(20).toFixed(2)}% at 20 digits, ${hw(50).toFixed(2)}% at 50 and ${hw(75).toFixed(2)}% at 75 (largest ${widest.toFixed(2)}%)` : "given in Appendix A"}. The intervals are about twice as wide as for a single constant, because two are multiplied.`),
  sub("4.6. A direct count"),
  p(`Formula ${E("count")} is a conjecture, so we also counted, for the best A of every size, the n with 1 ≤ n < 100,000 for which f(n) and f(n) + 2 are both prime, using the BPSW test ${cite("bpsw")} as implemented in gmpy2. Below 2⁶⁴ the test is known to be exact, which covers every value for d ≤ 19; above, the counts are of probable primes, and no composite number passing the test is known. The prediction is 4 · C₂(A) · Σ 1/(ln f(n) ln(f(n) + 2)) over the same n, and the count should lie within about √(prediction) of it. At ${counted.length - zout} of the ${counted.length} sizes the count is within three standard deviations (the pass mark allowed two outside); the largest deviation is ${B(zmax).count_z >= 0 ? "+" : "−"}${Math.abs(B(zmax).count_z).toFixed(1)} standard deviations, at ${zmax} digits, and the mean and spread of the deviations are ${zmean.toFixed(2)} and ${zsd.toFixed(2)}, as expected for counts that follow ${E("count")}. For Euler's A = 41 there are ${gb(c41.twins_found)} twin values against ${gb(Math.round(c41.twins_expected))} predicted; for the best 75-digit A there are ${gb(B(75).twins_found)} against ${gb(Math.round(B(75).twins_expected))}.`),
  ...figure("fig_count.png", 1300, 832, "Twin values counted for 1 ≤ n < 100,000 (points) against the number predicted by the twin constant (line) for the best A of every size, and the difference in standard deviations (lower panel)."),

  // 5
  sec("5. Results"),
  sub("5.1. The best value at each size"),
  ...figure("twin_digits.png", 1430, 806,
    "The largest twin constant C₂ found for each number of digits of A over both runs (filled: every odd A of that size examined; open: the best found in the time given), with the two single constants C(A) and C(A + 2) of the same A."),
  p(`Figure 2 and Table 4 summarise the results; Appendix A lists every size and Appendix B every A. C₂ rises quickly at first, from ${f4(C2(1))} at one digit and ${f4(C2(2))} at two (Euler's 41) to ${f4(C2(12))} at 12 digits, and then slowly: ${f4(C2(20))} at 20, ${f4(C2(40))} at 40, ${f4(C2(60))} at 60 and ${f4(C2(75))} at 75. The largest value found is ${f4(C2(maxD))}, at ${maxD} digits. Each entry is the better of the two runs (marked † in Appendix A where it comes from the second). From about 30 digits the sequence is not monotone, because each size is a separate two-minute search: from one size to the next the value can fall even though the true maximum rises.`),
  ...table("The best C₂ at selected sizes. Values with seven decimals are exact (Section 4.4); the others are the product to 10⁸. Interval: half-width of the proven interval of Section 4.5. † and \"run 2\": found by the second run.", ["d", "C₂", "C(A)", "C(A+2)", "interval", "method"], sel, [600, 1500, 1200, 1200, 1300, CONTENT - 5800], { align: [L, R, R, R, R, L] }),
  p(`The best 5-digit value is A = ${c5.A}, with C₂ = ${f7(C2(5))}. Its quadratics n² + n + ${c5.A} and n² + n + ${Number(c5.A) + 2} give ${gb(c5.twins_found)} twin values for n < 100,000, against ${gb(Math.round(c5.twins_expected / C2(5)))} expected for two random odd numbers of the same size.`),
  sub("5.2. Comparison with the single constants"),
  p(`The best single constants found for n² + n + A grow from about 5.1 at 15 digits to about 5.8 at 75 ${cite("prq")}, so the product of two of them would exceed 30. The best twin constants are about half of that: at ${maxCA} digits the best A has C(A) = ${f4(B(maxCA).C_A_1e8)}, the largest single constant among all winners, and C(A + 2) = ${f4(B(maxCA).C_A2_1e8)}. The reason is the one noted in Section 2.2: at each prime p ≥ 7 only about a quarter of the classes of A are best for the pair, against half for one quadratic, so a twin-rich A cannot be chosen as freely.`),
  sub("5.3. The split between the two quadratics"),
  p(`Most winners have C(A) close to twice C(A + 2). This is decided by A mod 5. At p = 3 the only best class, A ≡ 2 (mod 3), makes D₂ divisible by 3 and D₁ a non-residue; the factor 3/2 then appears in C(A) and the factor 1 in C(A + 2). At p = 5 the class A ≡ 2 gives the factor 5/4 to C(A), and the class A ≡ 4 gives it to C(A + 2). Both classes have w(5) = 1 and the same factor in C₂, so A mod 5 changes only the split. Among the winners of the first run, C(A)/C(A + 2) lies between ${r2r[0].toFixed(2)} and ${r2r[1].toFixed(2)} at the ${r2.length} sizes with A ≡ 2 (mod 5), and between ${r4r[0].toFixed(2)} and ${r4r[1].toFixed(2)} at the ${r4.length} sizes with A ≡ 4 (Figure 3).`),
  ...figure("fig_split_mod5.png", 1300, 598, "C(A)/C(A + 2) for the best A of each size in the first run, by A mod 5. From 29 digits every winner has A ≡ 2 (mod 5), because only the first seed is searched and it always draws that class."),
  p(`The steady ratio of about 1.9 from 29 digits is a consequence of the search settings, not a property of the best twin-rich quadratics. From ${Math.min(...oneSeed)} digits a run of two minutes searches only seed 0, and seed 0 draws the same best classes at every size with the same forced primes: A ≡ 2 (mod 5), 6 (mod 11) and 3 (mod 13). With A ≡ 4 (mod 5) and everything else the same, a winner with C(A) ≈ 5.2 and C(A + 2) ≈ 2.7 would instead read about 4.16 and 3.38, with the same C₂ — the alternating pattern seen below 29 digits.`),
  p("Identical local factors do not mean identical search results. Neither best class at 5 is better on average, and by the Chinese remainder theorem the classes at the other primes are independent of it; but a search with fixed settings, a finite range of d-digit numbers and two minutes examines one particular set of candidates, and another set (another class at 5, other classes at 11 or 13) may hold a better or worse best A at a given size. Fixing the classes therefore does not bias the expected C₂, but it can change the maximum found at each size, in the same way that running another seed can. The second run (Section 5.4) was designed to test this."),
  p("A related effect occurred at 20 to 27 digits, where the forced primes have only 2 to 8 combinations of best classes. Seeds are drawn at random, so many seeds repeated a combination already searched (59 seeds over 2 combinations at 21 digits). This did not make the results wrong — at 20 to 25 digits every combination was searched completely, so those sizes are complete within their configuration — but the spare time was not used to widen the search."),

  sub("5.4. A second run"),
  p(`The second run (Section 3.4) took ${run2Minutes} minutes for sizes 20 to ${run2Last}, when it was stopped by the author; every size it reached had its full two minutes. Its pass marks were written in advance (test T5 in TESTS.md) and all three were met. At 20 to 25 digits, where both runs searched every combination of classes completely, it found the same winners (${sameA.filter((D) => D <= 25).length} of 6). From 30 digits the class at 5 of every winner is the planned one, and the products to 10⁶, 10⁷ and 10⁸ agree as in Section 4.3.`),
  p(`From 26 to ${run2Last} digits (${cmpSizes.length} sizes) the second run is higher at ${higher.length}, lower at ${lower.length} and finds the same A at ${cmpSizes.length - higher.length - lower.length}. The mean difference is ${dmean >= 0 ? "+" : "−"}${Math.abs(dmean).toFixed(3)} with a standard deviation of ${dsd.toFixed(3)}, from ${dif(dminD).toFixed(3).replace("-", "−")} at ${dminD} digits to +${dif(dmaxD).toFixed(3)} at ${dmaxD} (Figure 4). Neither class at 5 has the advantage: the sizes won with A ≡ 4 (mod 5) differ by ${meanOf(c4) >= 0 ? "+" : "−"}${Math.abs(meanOf(c4)).toFixed(3)} on average and those with A ≡ 2 by ${meanOf(c2) >= 0 ? "+" : "−"}${Math.abs(meanOf(c2)).toFixed(3)}. The split returns as Section 5.3 predicted: from 30 digits C(A)/C(A + 2) lies between ${q2[0].toFixed(2)} and ${q2[1].toFixed(2)} for the winners with A ≡ 2 (mod 5) and between ${q4[0].toFixed(2)} and ${q4[1].toFixed(2)} for those with A ≡ 4.`),
  p(`The two runs therefore agree where the search is complete and differ by about ±${dsd.toFixed(1)} where it is not. Above about 28 digits the forced primes have from 32 to several billion combinations of best classes, and two minutes cover one or a few of them, so each run returns a sample of the values a short search can reach, not the maximum. Taking the better of the two runs gives ${newBest.length} new best values (${andList(newBest)} digits); the values in this paper are the best found over both runs, and further runs would raise many of them further.`),
  ...figure("fig_run2.png", 1300, 858, `The best C₂ of the second run (filled, coloured by A mod 5) against the first (open), size by size from 20 to ${run2Last} digits, and the difference (lower panel).`),
  sub("5.5. Why the best A end in 7 or 9"),
  p("Every A in the table from 3 digits up ends in 7 or 9. Two facts combine. A is odd, because n² + n is even. And at p = 5, w(5) = 2, 2, 1, 4, 1 for A ≡ 0, 1, 2, 3, 4 (mod 5) (Table 1), so only the classes 2 and 4 have w(5) = 1; for odd A these are exactly the numbers ending in 7 and 9. That these two classes give the largest factor at 5, 5/4 against 15/16 for w(5) = 2, a ratio of 4/3, is a fact about the single prime 5."),
  p("That the best A for the whole constant C₂ lies in one of them is an observation, not a theorem. C₂ is a product over all odd primes, and an A in a worse class at 5 can make up the factor 4/3 at other primes. At small sizes this happens: the complete searches give A = 5 (A ≡ 0 mod 5) at one digit and Euler's A = 41 (A ≡ 1 mod 5) at two, and at three digits the fifth-best A is in class 1; from 4 to 12 digits all five finalists of every size are in class 2 or 4. Above 12 digits the observation says nothing, because the sweeps and the forced progressions only consider A in a best class at 5 (and at the other primes of their configuration), so a winner in another class could not have been found."),

  // 6
  sec("6. Discussion"),
  p("The main limitation is that the searches above 12 digits are not exhaustive. Each size from 20 digits received two minutes, and from 30 digits a single progression; the true maxima are certainly higher at many sizes, and the values should be read as lower bounds and as targets for longer searches. The sweeps at 13 to 19 digits and the progressions above consider only A in the best class at every prime of the configuration; an A that misses one costly prime can still be the best, as happened for single quadratics, where relaxing the filters improved the results between 20 and 75 digits."),
  p(`The second run measures the first limitation directly: where neither run is complete, two runs with different classes differ by about ±${dsd.toFixed(1)} in C₂, in either direction, so the table above 28 digits is a set of good values and not of maxima. Longer runs, or many short runs with different classes, are the natural way to raise them; the second run was stopped at ${run2Last} digits, and the sizes above it rest on the first run alone.`),
  p("The exact values rest on the generalised Riemann hypothesis through PARI, and the intervals on the Riemann hypothesis for two Dirichlet L-functions per value. The constant itself predicts the density of twin values only under the Bateman–Horn conjecture, which is unproven for any pair of quadratics; the counts of Section 4.6 agree with it at every size. Natural extensions are longer runs, relaxed filters, negative A, and other pairs such as n² + n + A and n² + n + A + 2k, for which only the residue tables would change."),

  sec("7. Conclusion"),
  p(`We determined the largest twin constant C₂(A) we could find for n² + n + A and n² + n + A + 2 at every number of digits of A from 1 to 75: exhaustively up to 12 digits and by GPU search above, in a first run of ${Math.floor(runMinutes / 60)} hours ${runMinutes % 60} minutes over all sizes and a second run of ${run2Minutes} minutes over 20 to ${run2Last} digits, which raised ${newBest.length} of the values and showed how far a short search is from the maximum. The best value rises from ${f4(C2(2))} for Euler's 41 to ${f4(C2(maxD))} at ${maxD} digits. Every value has a conditional proven interval, the values up to 36 digits are exact, and a direct count of twin values agrees with the prediction at every size. The search engine needed only new residue tables to move from single quadratics to the twin pair. The programs, every result with its seed, the test log and the control panel are publicly available.`),

  sec("Acknowledgements and data availability"),
  p(`The programs, the results of every run with their seeds, the full table and the test log are available at ${REPO} under the GPL-3.0 licence. The computations, the programs and the text were produced with the assistance of an AI system (Claude, Anthropic) under the author's direction. The work has not been reviewed by a specialist; corrections are welcome through the repository's issue tracker.`),

  sec("References"),
  ...REFS.map((r, i) => new Paragraph({ spacing: { after: 80, line: 260 }, indent: { left: 500, hanging: 500 }, children: runs(`[${i + 1}]  ${r[1]}`, { size: 20 }) })),

  sec("Appendix A. The best C₂ at every size"),
  p("Values to seven decimals are exact (Section 4.4); the others are the product over the primes below 10⁸. C(A) and C(A + 2) are products to 10⁸. The interval is proven under the hypothesis of Section 4.5. †: found by the second run (Section 5.4). h: the class numbers of D₁ and D₂. Twins: n < 100,000 with both values prime, and the number predicted. The full table, with the values of A, is results/twin_record.md."),
  ...table("The best twin constant found for each number of digits d.", ["d", "C₂", "C(A)", "C(A+2)", "proven interval", "h(D₁); h(D₂)", "twins (predicted)"], appRows, [420, 1130, 780, 780, 1560, 3056, 1300], { size: 14, align: [L, R, R, R, L, R, R] }),
  sec("Appendix B. The best A at every size"),
  ...table("The values of A attaining the entries of Appendix A.", ["d", "A"], aRows, [600, CONTENT - 600], { size: 14, mono: [1] }),
];

const headStyle = (size, before, after) => ({ run: { font: FONT, size, bold: true, color: INK }, paragraph: { spacing: { before, after }, keepNext: true } });
const doc = new Document({
  creator: "Malcolm Christopher", title: T1,
  styles: { default: { document: { run: { font: FONT, size: 22, color: INK } }, heading1: headStyle(26, 360, 160), heading2: headStyle(22, 240, 110) } },
  numbering: { config: [
    { reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 500, hanging: 260 } } } }] },
  ] },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1440, bottom: 1440, left: 1440, right: 1440 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT], size: 18 })] })] }) },
    children: body,
  }],
});
Packer.toBuffer(doc).then((buf) => {
  fs.mkdirSync(OUTDIR, { recursive: true });
  const out = path.join(OUTDIR, "Twin_rich_quadratics_paper.docx");
  fs.writeFileSync(out, buf);
  console.log(`wrote ${out} (${(buf.length / 1e6).toFixed(2)} MB): ${eqN} equations, ${figN} figures, ${tabN} tables; ${sizes.length} sizes, ${exactSizes.length} exact, ${verified.length} verified, ${outside} outside, exact outside ${exactOutside}; counts ${counted.length}, |z|>3: ${zout}; rates ${Math.min(...rates).toExponential(2)}-${Math.max(...rates).toExponential(2)}; one seed from ${Math.min(...oneSeed)}`);
});
