"""Experiment 1: T-count vs. precision for a single rotation, gridsynth vs. Solovay-Kitaev.

For random angles theta, approximate Rz(theta) with
  * gridsynth (Ross-Selinger) at target precisions eps = 1e-1 ... 1e-10
  * Solovay-Kitaev at recursion degrees 0 ... 4
and record T-count, total gate count, achieved error and compile time.

Outputs
  results/exp1_single_rotation.csv
  results/exp1_summary.md
  figures/fig1_tcount_vs_precision.png/.svg
  figures/fig2_compile_time.png/.svg

    python exp1_tcount_vs_precision.py          # full run (20 angles)
    python exp1_tcount_vs_precision.py --quick  # 5 angles, for testing
"""
import argparse
import math

import numpy as np

from common import (add_note, COLORS, MUTED, Timer, gate_count, gate_matrices, product_of, rz_matrix,
                    save_figure, setup_matplotlib, synth_gridsynth, synth_sk, t_count,
                    read_csv, unitary_distance, write_csv, write_summary)

EPS_GRID = [10.0 ** -k for k in range(1, 11)]
SK_DEGREES = [0, 1, 2, 3, 4]
NUMERIC_FLOOR = 1e-13  # double-precision limit of our error check


def run(n_angles: int, sk_degrees, seed: int = 7):
    rng = np.random.default_rng(seed)
    angles = rng.uniform(0, 2 * math.pi, n_angles)
    rows = []
    for i, theta in enumerate(angles):
        print(f"  angle {i + 1}/{n_angles}: theta = {theta:.4f}")
        target = rz_matrix(theta)
        for eps in EPS_GRID:
            with Timer() as tm:
                qc = synth_gridsynth(theta, eps)
            err = unitary_distance(target, product_of(gate_matrices(qc)))
            rows.append(dict(method="gridsynth", theta=theta, setting=eps, target_eps=eps,
                             achieved_error=max(err, NUMERIC_FLOOR), t_count=t_count(qc),
                             gate_count=gate_count(qc), compile_s=tm.seconds))
        for d in sk_degrees:
            with Timer() as tm:
                qc = synth_sk(theta, d)
            err = unitary_distance(target, product_of(gate_matrices(qc)))
            rows.append(dict(method="sk", theta=theta, setting=d, target_eps="",
                             achieved_error=max(err, NUMERIC_FLOOR), t_count=t_count(qc),
                             gate_count=gate_count(qc), compile_s=tm.seconds))
    return rows


def selinger_check():
    theta, eps = math.pi / 128, 1e-10
    qc = synth_gridsynth(theta, eps)
    err = unitary_distance(rz_matrix(theta), product_of(gate_matrices(qc)))
    return t_count(qc), err


def group(rows, method):
    """Per setting: mean/min/max of T-count and mean log10(1/error)."""
    out = []
    settings = sorted({r["setting"] for r in rows if r["method"] == method},
                      key=lambda s: -s if method == "gridsynth" else s)
    for s in settings:
        sel = [r for r in rows if r["method"] == method and r["setting"] == s]
        digits = np.array([math.log10(1 / r["achieved_error"]) for r in sel])
        t = np.array([r["t_count"] for r in sel])
        sec = np.array([r["compile_s"] for r in sel])
        out.append(dict(setting=s, digits=digits.mean(), t_mean=t.mean(), t_min=t.min(),
                        t_max=t.max(), g_mean=np.mean([r["gate_count"] for r in sel]),
                        sec=np.median(sec), err_max=max(r["achieved_error"] for r in sel)))
    return out


def plot(rows, g_grid, g_sk):
    plt = setup_matplotlib()

    # Figure 1: T-count vs achieved precision
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    for method, color in (("gridsynth", COLORS["gridsynth"]), ("sk", COLORS["sk"])):
        pts = [r for r in rows if r["method"] == method]
        ax.scatter([math.log10(1 / r["achieved_error"]) for r in pts], [r["t_count"] for r in pts],
                   s=10, color=color, alpha=0.25, linewidths=0)
    for g, color, label in ((g_grid, COLORS["gridsynth"], "gridsynth (Ross–Selinger)"),
                            (g_sk, COLORS["sk"], "Solovay–Kitaev")):
        x = [p["digits"] for p in g]
        y = [p["t_mean"] for p in g]
        ax.plot(x, y, "-o", color=color, label=label, markeredgecolor="white", markeredgewidth=1)
    for p in g_sk:
        ax.annotate(f"d={p['setting']}", (p["digits"], p["t_mean"]), xytext=(-8, 0),
                    textcoords="offset points", ha="right", va="center", fontsize=7.5, color=MUTED)
    ax.set_xlabel("Precision achieved, log₁₀(1/ε)  (digits)")
    ax.set_ylabel("T-count (T + T† gates)")
    ax.set_title("T-count vs. precision for one Rz(θ) rotation")
    ax.set_yscale("log")
    ax.set_ylim(1, None)
    ax.legend(loc="upper right")
    n = len({r["theta"] for r in rows})
    add_note(fig, f"Lines: mean over {n} random angles; dots: individual angles (those needing 0 T gates "
             "fall below the axis). d = Solovay–Kitaev recursion degree. Log scale.")
    save_figure(fig, "fig1_tcount_vs_precision")
    plt.close(fig)

    # Figure 2: compile time vs achieved precision (separate chart, one y-axis)
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    for g, color, label in ((g_grid, COLORS["gridsynth"], "gridsynth"),
                            (g_sk, COLORS["sk"], "Solovay–Kitaev")):
        ax.plot([p["digits"] for p in g], [p["sec"] for p in g], "-o", color=color, label=label,
                markeredgecolor="white", markeredgewidth=1)
    ax.set_yscale("log")
    ax.set_xlabel("Precision achieved, log₁₀(1/ε)  (digits)")
    ax.set_ylabel("Compile time per rotation (s, median)")
    ax.set_title("Compiler cost of synthesizing one rotation")
    ax.legend(loc="upper left")
    add_note(fig, "Solovay–Kitaev's first call also builds its lookup table; "
             "that one-time cost is included in its first run.")
    save_figure(fig, "fig2_compile_time")
    plt.close(fig)


def summarize(g_grid, g_sk, selinger):
    usable = [p for p in g_grid if p["err_max"] > 10 * 1e-13]
    slope, intercept = np.polyfit([p["digits"] / math.log10(2) for p in usable],
                                  [p["t_mean"] for p in usable], 1)
    lines = ["## Experiment 1: T-count vs. precision (single Rz rotation)", "",
             f"Gridsynth fit: T-count ≈ {slope:.2f} · log2(1/ε) + {intercept:.1f} "
             "(Selinger 2012 bound: 4 · log2(1/ε) + K; Ross–Selinger is close to 3 · log2(1/ε)).", "",
             f"Selinger check: Rz(π/128) at ε = 1e-10 → {selinger[0]} T gates "
             f"(achieved error {selinger[1]:.1e}); Selinger 2012 reported 142.", "",
             "| Method | Setting | Mean digits of precision | Mean T-count | T-count range | Mean total gates | Median compile time (s) |",
             "|---|---|---|---|---|---|---|"]
    for p in g_grid:
        lines.append(f"| gridsynth | ε = {p['setting']:.0e} | {p['digits']:.2f} | {p['t_mean']:.1f} | "
                     f"{p['t_min']}–{p['t_max']} | {p['g_mean']:.1f} | {p['sec']:.4f} |")
    for p in g_sk:
        lines.append(f"| Solovay–Kitaev | degree {p['setting']} | {p['digits']:.2f} | {p['t_mean']:.1f} | "
                     f"{p['t_min']}–{p['t_max']} | {p['g_mean']:.1f} | {p['sec']:.4f} |")
    write_summary("exp1_summary.md", "\n".join(lines))


def main(quick: bool = False, replot: bool = False):
    print("Experiment 1: T-count vs. precision")
    if replot:
        rows = read_csv("exp1_single_rotation.csv")
    else:
        rows = run(5 if quick else 20, SK_DEGREES[:4] if quick else SK_DEGREES)
        write_csv("exp1_single_rotation.csv", rows)
    g_grid, g_sk = group(rows, "gridsynth"), group(rows, "sk")
    plot(rows, g_grid, g_sk)
    if not replot:
        summarize(g_grid, g_sk, selinger_check())


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="fewer angles, for a fast test")
    ap.add_argument("--replot", action="store_true", help="redraw figures from the saved CSV")
    a = ap.parse_args()
    main(a.quick, a.replot)
