"""Experiment 5: when does more synthesis precision stop helping?

Model: every T or T-dagger gate suffers depolarizing error with probability p
(magic states are the noisy resource in a fault-tolerant machine); Clifford
gates are treated as perfect. Tighter eps lowers the synthesis error but adds
T gates, each adding error p/2. The total error therefore stops improving,
and eventually rises, once eps is small enough.

The simulation is an exact single-qubit density-matrix calculation in numpy,
so it needs no Qiskit Aer.

Outputs
  results/exp5_noise_tradeoff.csv
  results/exp5_summary.md
  figures/fig6_noise_tradeoff.png/.svg
"""
import argparse
import math

import numpy as np

from common import (add_note, MUTED, RAMP, T_NAMES, gate_matrices, rz_matrix, save_figure,
                    setup_matplotlib, synth_gridsynth, t_count, write_csv, write_summary)

P_VALUES = [1e-5, 1e-4, 1e-3]
EPS_GRID = [float(10.0 ** -k) for k in np.arange(0.5, 8.5, 0.5)]


def noisy_infidelity(gates, theta: float, p: float) -> float:
    psi0 = np.array([1, 1], dtype=complex) / np.sqrt(2)  # |+>
    rho = np.outer(psi0, psi0.conj())
    for name, M in gates:
        rho = M @ rho @ M.conj().T
        if name in T_NAMES:
            rho = (1 - p) * rho + p * np.eye(2) / 2
    ideal = rz_matrix(theta) @ psi0
    return float(max(0.0, 1 - (ideal.conj() @ rho @ ideal).real))


def run(n_angles: int, seed: int = 11):
    rng = np.random.default_rng(seed)
    angles = rng.uniform(0, 2 * math.pi, n_angles)
    rows = []
    for eps in EPS_GRID:
        for theta in angles:
            qc = synth_gridsynth(theta, eps)
            gates = gate_matrices(qc)
            for p in [0.0] + P_VALUES:
                rows.append(dict(eps=eps, theta=theta, p=p, t_count=t_count(qc),
                                 infidelity=noisy_infidelity(gates, theta, p)))
        print(f"  eps = {eps:.1e} done")
    return rows


def aggregate(rows):
    agg = {}
    for p in [0.0] + P_VALUES:
        agg[p] = []
        for eps in EPS_GRID:
            sel = [r for r in rows if r["p"] == p and r["eps"] == eps]
            agg[p].append((eps, np.mean([r["infidelity"] for r in sel]),
                           np.mean([r["t_count"] for r in sel])))
    return agg


def plot(agg):
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    for p, color in zip(P_VALUES, RAMP[1:]):
        eps, inf, _ = zip(*agg[p])
        ax.plot(eps, inf, "-o", color=color, label=f"T-gate error p = {p:g}", markersize=4,
                markeredgecolor="white", markeredgewidth=0.8)
        i = int(np.argmin(inf))
        ax.scatter([eps[i]], [inf[i]], s=90, facecolors="none", edgecolors=color, linewidths=1.6, zorder=5)
    eps, inf, _ = zip(*agg[0.0])
    ax.plot(eps, inf, ":", color=MUTED, lw=1.5, label="no gate error (synthesis error only)")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.invert_xaxis()
    ax.set_xlabel("Synthesis precision ε (tighter →)")
    ax.set_ylabel("Final-state infidelity (mean over angles)")
    ax.set_title("Total error vs. synthesis precision with noisy T gates")
    ax.legend(loc="lower left", fontsize=8.5)
    add_note(fig, "Model: depolarizing error p on every T/T† gate; Clifford gates ideal; "
             "input |+⟩. Circles mark each curve's minimum.")
    save_figure(fig, "fig6_noise_tradeoff")
    plt.close(fig)


def summarize(agg):
    lines = ["## Experiment 5: noise trade-off", "",
             "| T-gate error p | Best ε | Infidelity at best ε | Mean T-count at best ε | √p (rule of thumb) |",
             "|---|---|---|---|---|"]
    for p in P_VALUES:
        eps, inf, tc = zip(*agg[p])
        i = int(np.argmin(inf))
        edge = " (edge of grid)" if i in (0, len(inf) - 1) else ""
        lines.append(f"| {p:g} | {eps[i]:.1e}{edge} | {inf[i]:.2e} | {tc[i]:.1f} | {math.sqrt(p):.1e} |")
    write_summary("exp5_summary.md", "\n".join(lines))


def main(quick: bool = False):
    print("Experiment 5: noise trade-off")
    rows = run(4 if quick else 12)
    write_csv("exp5_noise_tradeoff.csv", rows)
    agg = aggregate(rows)
    plot(agg)
    summarize(agg)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    main(ap.parse_args().quick)
