"""Figures for the paper (besides report/figures/twin_digits.png, which twin_record.py draws).

  python software/twin_figures.py
    report/figures/fig_split_mod5.png   C(A)/C(A+2) of every winner, by A mod 5 (the split the class at 5 decides)
    report/figures/fig_count.png        twin values counted for n < 100,000 against the number C2 predicts
    report/figures/fig_run2.png         run 2 against run 1, size by size (also: python software/twin_figures.py run2)
"""
import json
import os

import _paths
import twin_digits as td

FIG = os.path.join(_paths.ROOT, "report", "figures")
BLUE, ORANGE, GREY = "#1f4e79", "#c0763b", "#7a8a99"


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    s = td.load()["sizes"]
    ds = sorted(int(D) for D in s)
    best = {D: s[str(D)]["best"][0] for D in ds}
    os.makedirs(FIG, exist_ok=True)

    fig, ax = plt.subplots(figsize=(10, 4.6), dpi=130)
    for r, col, lab in ((2, ORANGE, "A ≡ 2 (mod 5): the factor 5/4 goes to C(A)"),
                        (4, BLUE, "A ≡ 4 (mod 5): the factor 5/4 goes to C(A+2)")):
        x = [D for D in ds if int(best[D]["A"]) % 5 == r]
        y = [best[D]["C_A_1e8"] / best[D]["C_A2_1e8"] for D in x]
        ax.scatter(x, y, s=24, color=col, label=lab, zorder=3)
    other = [D for D in ds if int(best[D]["A"]) % 5 not in (2, 4)]
    if other:
        ax.scatter(other, [best[D]["C_A_1e8"] / best[D]["C_A2_1e8"] for D in other], s=24, color=GREY,
                   label="other classes (sizes 1 and 2 only)", zorder=3)
    ax.axvline(28.5, color="#999999", lw=0.8, ls=":")
    ax.text(29, 0.62, "from here one seed a size: always A ≡ 2 (mod 5)", fontsize=8, color="#666666")
    ax.axhline(1, color="#bbbbbb", lw=0.8)
    ax.set_xlabel("number of digits of A")
    ax.set_ylabel("C(A) / C(A+2) of the best A")
    ax.set_title("How the twin constant splits between the two quadratics (run 1)")
    ax.grid(alpha=0.25)
    ax.legend(loc="upper right", fontsize=8.5, frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig_split_mod5.png"))
    plt.close(fig)

    have = [D for D in ds if "twins_found" in best[D]]
    if have:
        fig, (a1, a2) = plt.subplots(2, 1, figsize=(10, 6.4), dpi=130, sharex=True,
                                     gridspec_kw={"height_ratios": [2, 1]})
        a1.plot(have, [best[D]["twins_expected"] for D in have], color=BLUE, lw=1.4, label="predicted, 4 · C2 · Σ 1/(ln f ln(f+2))")
        a1.scatter(have, [best[D]["twins_found"] for D in have], s=18, color=ORANGE, zorder=3,
                   label="counted: n < 100,000 with f(n) and f(n) + 2 both prime")
        a1.set_ylabel("twin values, n < 100,000")
        a1.set_title("A direct count against the twin constant, for the best A of every size")
        a1.grid(alpha=0.25)
        a1.legend(loc="upper right", fontsize=8.5, frameon=False)
        z = [best[D]["count_z"] for D in have]
        a2.bar(have, z, color=[ORANGE if abs(v) > 3 else GREY for v in z], width=0.7)
        for v in (-3, 3):
            a2.axhline(v, color="#999999", lw=0.8, ls=":")
        a2.axhline(0, color="#666666", lw=0.8)
        a2.set_ylabel("(counted − predicted) / √predicted")
        a2.set_xlabel("number of digits of A")
        a2.grid(alpha=0.25)
        fig.tight_layout()
        fig.savefig(os.path.join(FIG, "fig_count.png"))
        plt.close(fig)
    runs_compare()
    print("figures in", FIG)


def runs_compare():
    """report/figures/fig_run2.png: run 2 (version 2) against run 1, size by size, from 20 digits."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    d = td.load()
    r1, r2 = d["sizes"], d.get("runs", {}).get("v2", {})
    ds = sorted(int(D) for D in r2)
    if not ds:
        return None
    b1 = {D: r1[str(D)]["best"][0] for D in range(20, 76) if str(D) in r1}
    b2 = {D: r2[str(D)]["best"][0] for D in ds}
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(10, 6.6), dpi=130, sharex=True,
                                 gridspec_kw={"height_ratios": [2, 1]})
    x1 = sorted(b1)
    a1.plot(x1, [b1[D]["C2_1e8"] for D in x1], color=GREY, lw=1.2, zorder=2)
    a1.scatter(x1, [b1[D]["C2_1e8"] for D in x1], s=26, facecolor="white", edgecolor=GREY, lw=1.2, zorder=3,
               label="run 1 (one seed a size from 30 digits: always A ≡ 2 mod 5)")
    for r, col in ((2, ORANGE), (4, BLUE)):
        x = [D for D in ds if int(b2[D]["A"]) % 5 == r]
        a1.scatter(x, [b2[D]["C2_1e8"] for D in x], s=16, color=col, zorder=4,
                   label=f"run 2, best A ≡ {r} (mod 5)")
    a1.set_ylabel("twin constant C2 of the best A")
    a1.set_title(f"Run 2 against run 1: two minutes a size, sizes 20 to {ds[-1]}")
    a1.grid(alpha=0.25)
    a1.legend(loc="lower right", fontsize=8.5, frameon=False)
    diff = [b2[D]["C2_1e8"] - b1[D]["C2_1e8"] for D in ds]
    a2.bar(ds, diff, width=0.7, color=[ORANGE if int(b2[D]["A"]) % 5 == 2 else BLUE for D in ds])
    a2.axhline(0, color="#666666", lw=0.8)
    up = sum(v > 1e-9 for v in diff)
    same = sum(b2[D]["A"] == b1[D]["A"] for D in ds)
    a2.set_title(f"run 2 higher at {up} of {len(ds)} sizes; same A at {same}", fontsize=9, color="#444444",
                 loc="left")
    a2.set_ylabel("run 2 − run 1")
    a2.set_xlabel("number of digits of A")
    a2.set_xlim(19, 76)
    a2.grid(alpha=0.25)
    fig.tight_layout()
    out = os.path.join(FIG, "fig_run2.png")
    fig.savefig(out)
    plt.close(fig)
    return out


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["run2"]:
        print(runs_compare())
    else:
        main()
