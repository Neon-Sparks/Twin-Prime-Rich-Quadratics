"""The record: the best twin constant found at each number of digits, over every run, as a table and a graph.

  python software/twin_record.py          rebuild results/twin_record.md, results/twin_record.json and
                                          report/figures/twin_digits.png from results/twin_digits.json
"""
import json
import os

import _paths
import twin_digits as td

FIG = os.path.join(_paths.ROOT, "report", "figures", "twin_digits.png")
MD = os.path.join(_paths.RESULTS, "twin_record.md")
JS = os.path.join(_paths.RESULTS, "twin_record.json")
VERIFIED = os.path.join(_paths.RESULTS, "twin_verified.json")
FINALISTS = os.path.join(_paths.RESULTS, "twin_finalists.json")
README = os.path.join(_paths.ROOT, "README.md")


def entries(d):
    """(run tag, size record) pairs: the main run, then each seeded run."""
    yield "version 1, main run", d.get("sizes", {})
    for tag, store in d.get("runs", {}).items():
        ver = d.get("run_settings", {}).get(tag, {}).get("version", 1)
        yield f"version {ver}, run {tag}", store


def build():
    d = td.load()
    best = {}
    for tag, store in entries(d):
        for D, rec in store.items():
            for b in rec.get("best", [])[:1]:
                cur = best.get(int(D))
                if cur is None or b["C2_1e8"] > cur["C2_1e8"] + 1e-12:
                    best[int(D)] = dict(b, found_by=tag, method=rec["method"],
                                        complete=rec.get("complete", False) and rec["method"].startswith("every"))
    ver = json.load(open(VERIFIED, encoding="utf-8")) if os.path.exists(VERIFIED) else {}
    fin = {}
    for path in (FINALISTS, FINALISTS.replace(".json", "_v2.json")):   # main run, then run 2's new bests
        if os.path.exists(path):
            for D, e in json.load(open(path, encoding="utf-8")).items():
                fin.setdefault(D, {"finalists": []})["finalists"] += e.get("finalists", [])
    for D, b in best.items():
        if b["A"] in ver:
            b["verified"] = ver[b["A"]]
        for e in fin.get(str(D), {}).get("finalists", []):
            if e["A"] == b["A"]:                       # exact value from two class numbers (twin_verify.py finalists)
                b["C2_exact"], b["h_A"], b["h_A2"] = e["C2_exact"], e["h_A"], e["h_A2"]
    return dict(sorted(best.items()))


def c2_text(b):
    return f"{b['C2_exact']:.7f}" if "C2_exact" in b else f"{b['C2_1e8']:.5f}"


def write(best):
    os.makedirs(_paths.RESULTS, exist_ok=True)
    with open(JS, "w", encoding="utf-8") as f:
        json.dump({str(k): v for k, v in best.items()}, f, indent=1)
    lines = ["# Best twin constant C2 for n^2 + n + A and n^2 + n + A + 2, by digits of A", "",
             "C2 = product over odd primes below 10^8 of (1 - w/p)/(1 - 1/p)^2 (two random odd numbers = 1). "
             "C(A), C(A+2): the single constants of the two quadratics. Sizes marked 'every A' are complete "
             "searches; the others are the best found in the time given.", "",
             "C2 to seven decimals is exact (two class numbers, PARI, GRH, times R to 10^8); otherwise the product to 10^8. "
             "The proven range assumes the Riemann hypothesis for L(s, chi_D1) and L(s, chi_D2).", "",
             "| digits | C2 | C(A) | C(A+2) | proven range | A | search | found by | twin values n<1e5 (expected) |",
             "|---|---|---|---|---|---|---|---|---|"]
    for D, b in best.items():
        v = b.get("verified")
        rng = f"{v['C2_low']:.4f} to {v['C2_high']:.4f}" if v else ""
        cnt = (f"{b['twins_found']:,} ({b['twins_expected']:,.0f})" if "twins_found" in b else "")
        lines.append(f"| {D} | {c2_text(b)} | {b['C_A_1e8']:.4f} | {b['C_A2_1e8']:.4f} | {rng} | {b['A']} | "
                     f"{'every A' if b['complete'] else b['method']} | {b['found_by']} | {cnt} |")
    with open(MD, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def readme(best):
    """Selected sizes into README.md, between the table markers."""
    if not os.path.exists(README):
        return
    pick = [D for D in best if D in (1, 2, 5, 10, 12) or D % 5 == 0]
    top = max(best, key=lambda D: best[D]["C2_1e8"])
    if top not in pick:
        pick = sorted(pick + [top])
    rows = ["| digits | best A | C2 | C(A) | C(A+2) | proven range | twin values n < 100,000 (predicted) |",
            "|---|---|---|---|---|---|---|"]
    for D in pick:
        b = best[D]
        v = b.get("verified")
        rng = f"{v['C2_low']:.4f} – {v['C2_high']:.4f}" if v else ""
        cnt = f"{b['twins_found']:,} ({b['twins_expected']:,.0f})" if "twins_found" in b else ""
        c2 = c2_text(b)
        rows.append(f"| {D} | {b['A']} | {'**' + c2 + '**' if D == top else c2} | {b['C_A_1e8']:.4f} | "
                    f"{b['C_A2_1e8']:.4f} | {rng} | {cnt} |")
    text = open(README, encoding="utf-8").read()
    a, z = text.index("<!-- table:start -->"), text.index("<!-- table:end -->")
    text = text[:a] + "<!-- table:start -->\n" + "\n".join(rows) + "\n" + text[z:]
    with open(README, "w", encoding="utf-8") as f:
        f.write(text)


def figure(best):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ds = list(best)
    c2 = [best[D]["C2_1e8"] for D in ds]
    ca = [best[D]["C_A_1e8"] for D in ds]
    cb = [best[D]["C_A2_1e8"] for D in ds]
    full = [best[D]["complete"] for D in ds]
    fig, ax = plt.subplots(figsize=(11, 6.2), dpi=130)
    ax.plot(ds, c2, color="#1f4e79", lw=1.4, zorder=3)
    ax.scatter([d for d, f in zip(ds, full) if f], [c for c, f in zip(c2, full) if f], s=26, color="#1f4e79",
               zorder=4, label="twin constant C2, complete search (every A of that size)")
    ax.scatter([d for d, f in zip(ds, full) if not f], [c for c, f in zip(c2, full) if not f], s=26,
               facecolor="white", edgecolor="#1f4e79", lw=1.3, zorder=4, label="twin constant C2, best found in the time given")
    ax.scatter(ds, ca, s=10, color="#c0763b", alpha=0.8, zorder=2, label="single constant C(A) of the same A")
    ax.scatter(ds, cb, s=10, color="#7a8a99", alpha=0.8, zorder=2, label="single constant C(A+2)")
    ax.axhline(1, color="#999999", lw=0.8, ls=":")
    ax.text(ds[-1], 1.08, "random odd pairs = 1", ha="right", va="bottom", fontsize=8, color="#777777")
    k = max(range(len(ds)), key=lambda i: c2[i])
    ax.annotate(f"{c2[k]:.3f} at {ds[k]} digits", (ds[k], c2[k]), xytext=(-10, 12), textcoords="offset points",
                ha="right", fontsize=9, color="#1f4e79")
    ax.set_ylim(0, max(c2) * 1.08)
    ax.set_xlabel("number of digits of A")
    ax.set_ylabel("constant (two random odd numbers = 1)")
    ax.set_title("Twin-rich quadratics: the best A found for n² + n + A and n² + n + A + 2 at each size")
    ax.grid(alpha=0.25)
    ax.legend(loc="upper left", fontsize=8.5, frameon=False)
    fig.text(0.01, 0.01, "C2 = product over odd primes below 10^8 of (1 - w/p)/(1 - 1/p)^2, w = number of n mod p "
             "with p | f(n)(f(n)+2). Best over all runs, 2 minutes a size above 19 digits.", fontsize=7, color="#666666")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    os.makedirs(os.path.dirname(FIG), exist_ok=True)
    fig.savefig(FIG)
    plt.close(fig)
    return FIG


if __name__ == "__main__":
    b = build()
    write(b)
    readme(b)
    if b:
        print(figure(b))
    print(f"{len(b)} sizes; record in {MD}")
