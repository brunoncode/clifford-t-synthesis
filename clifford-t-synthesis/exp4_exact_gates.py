"""Experiment 4: exact multi-qubit gates, compared with best-known T-counts and the RL paper.

Gates such as Toffoli need no approximation in Clifford+T, so the question is
only how many T gates the compiler uses. This compiles each gate with Qiskit's
Clifford+T pipeline, optionally runs OptimizeCliffordT, checks the result is
exact, and compares T-counts with the best known values.

To add the reinforcement-learning results of Rietsch et al. (arXiv:2404.14865),
type their T-counts from Table II into RL_PAPER_TCOUNT below; they will then
appear in the table and the figure.

Outputs
  results/exp4_exact_gates.csv
  results/exp4_summary.md
  figures/fig5_exact_gates.png/.svg
"""
import argparse

import numpy as np

from common import (COLORS, MUTED, RAMP, Timer, gate_count, optimize_clifford_t,
                    process_infidelity, qiskit_clifford_t_pass_manager, save_figure,
                    setup_matplotlib, t_count, t_depth, write_csv, write_summary)

# Best known T-counts. Toffoli, CCZ, Fredkin and Peres each equal a Toffoli up
# to Clifford gates, so all four need 7. Check these against your sources.
BEST_KNOWN_TCOUNT = {"Toffoli": 7, "CCZ": 7, "Fredkin": 7, "Peres": 7,
                     "Controlled-S": 3, "Controlled-H": 2}

# Fill in from Rietsch et al., Table II (leave a gate out if they did not report it).
RL_PAPER_TCOUNT: dict[str, int] = {}


def gates():
    from qiskit import QuantumCircuit
    out = {}
    qc = QuantumCircuit(3); qc.ccx(0, 1, 2); out["Toffoli"] = qc
    qc = QuantumCircuit(3); qc.ccz(0, 1, 2); out["CCZ"] = qc
    qc = QuantumCircuit(3); qc.cswap(0, 1, 2); out["Fredkin"] = qc
    qc = QuantumCircuit(3); qc.ccx(0, 1, 2); qc.cx(0, 1); out["Peres"] = qc
    qc = QuantumCircuit(2); qc.cs(0, 1); out["Controlled-S"] = qc
    qc = QuantumCircuit(2); qc.ch(0, 1); out["Controlled-H"] = qc
    return out


def infidelity(original, compiled):
    from qiskit.quantum_info import Operator
    try:
        V = Operator.from_circuit(compiled).data
    except Exception:
        V = Operator(compiled).data
    return process_infidelity(Operator(original).data, V)


def run():
    pm, label = qiskit_clifford_t_pass_manager(optimization_level=3)
    print(f"  Using {label}")
    rows = []
    for name, qc in gates().items():
        with Timer() as tm:
            compiled = pm.run(qc)
        opt = optimize_clifford_t(compiled)
        final = opt if opt is not None else compiled
        rows.append(dict(gate=name, qubits=qc.num_qubits,
                         qiskit_tcount=t_count(compiled),
                         qiskit_tcount_after_optimizecliffordt=t_count(opt) if opt is not None else "",
                         t_depth=t_depth(final), total_gates=gate_count(final),
                         best_known_tcount=BEST_KNOWN_TCOUNT.get(name, ""),
                         rl_paper_tcount=RL_PAPER_TCOUNT.get(name, ""),
                         process_infidelity=infidelity(qc, final), compile_s=tm.seconds))
        print(f"  {name}: T-count {rows[-1]['qiskit_tcount']}")
    return rows


def plot(rows):
    plt = setup_matplotlib()
    names = [r["gate"] for r in rows]
    series = [("Qiskit Clifford+T pipeline",
               [r["qiskit_tcount_after_optimizecliffordt"] or r["qiskit_tcount"] for r in rows],
               COLORS["gridsynth"]),
              ("Best known", [r["best_known_tcount"] or 0 for r in rows], RAMP[0])]
    if RL_PAPER_TCOUNT:
        series.append(("Rietsch et al. (RL)", [r["rl_paper_tcount"] or 0 for r in rows], COLORS["sk"]))
    x = np.arange(len(names))
    w = 0.8 / len(series)
    fig, ax = plt.subplots(figsize=(6.8, 3.9))
    for i, (label, vals, color) in enumerate(series):
        bars = ax.bar(x + (i - (len(series) - 1) / 2) * w, vals, w * 0.92, color=color, label=label)
        for b, v in zip(bars, vals):
            if v:
                ax.text(b.get_x() + b.get_width() / 2, v + 0.15, str(v), ha="center",
                        fontsize=8, color=MUTED)
    ax.set_xticks(x, [n.replace("Controlled-", "Controlled-\n") for n in names])
    ax.set_ylabel("T-count")
    ax.set_title("T-count of exact gates in Clifford+T")
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper right", fontsize=8.5)
    fig.tight_layout()
    save_figure(fig, "fig5_exact_gates")
    plt.close(fig)


def summarize(rows):
    lines = ["## Experiment 4: exact gates", "",
             "| Gate | Qiskit T-count | After OptimizeCliffordT | Best known | RL paper | T-depth | Process infidelity |",
             "|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['gate']} | {r['qiskit_tcount']} | {r['qiskit_tcount_after_optimizecliffordt'] or 'n/a'} | "
                     f"{r['best_known_tcount']} | {r['rl_paper_tcount'] or 'not entered'} | {r['t_depth']} | "
                     f"{r['process_infidelity']:.1e} |")
    write_summary("exp4_summary.md", "\n".join(lines))


def main(quick: bool = False):
    print("Experiment 4: exact gates")
    rows = run()
    write_csv("exp4_exact_gates.csv", rows)
    plot(rows)
    summarize(rows)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="accepted for run_all.py; no effect")
    main(ap.parse_args().quick)
