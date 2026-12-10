"""Experiment 3: what a whole circuit costs in Clifford+T, using the QFT.

The quantum Fourier transform is full of small-angle controlled rotations, so
it is a natural stress test for rotation synthesis. For n = 2 ... 8 qubits:

  1. Compile the QFT to Clifford + Rz with Qiskit.
  2. Replace every Rz: multiples of pi/4 become exact T/S/Z gates; every other
     angle is synthesized with gridsynth to eps = (total error budget) / R,
     where R is the number of non-Clifford rotations (an error budget split
     evenly across rotations).
  3. Record T-count, T-depth, total gates and, for n <= 6, the real error.

It also runs Qiskit's own built-in Clifford+T pipeline on the same circuits
as a baseline, and Qiskit's OptimizeCliffordT peephole pass when available.

Outputs
  results/exp3_qft_scaling.csv
  results/exp3_summary.md
  figures/fig4_qft_tcount.png/.svg

    python exp3_qft_resource_scaling.py
    python exp3_qft_resource_scaling.py --quick   # n up to 5
"""
import argparse
import math

from common import (add_note, CLIFFORD_RZ_BASIS, COLORS, MUTED, PI4_SEQUENCE, RAMP, Timer, gate_count,
                    optimize_clifford_t, pi4_multiple, process_infidelity,
                    qiskit_clifford_t_pass_manager, save_figure, setup_matplotlib,
                    read_csv, synth_gridsynth, t_count, t_depth, write_csv, write_summary)

BUDGETS = [1e-2, 1e-3, 1e-4]
VERIFY_MAX_QUBITS = 6


def qft(n: int):
    """QFT without the final qubit-reversal swaps (they are Clifford and cost no T gates)."""
    from qiskit import QuantumCircuit
    qc = QuantumCircuit(n, name=f"QFT{n}")
    for j in range(n):
        qc.h(j)
        for k in range(j + 1, n):
            qc.cp(math.pi / 2 ** (k - j), k, j)
    return qc


def to_clifford_rz(qc):
    from qiskit import transpile
    return transpile(qc, basis_gates=CLIFFORD_RZ_BASIS, optimization_level=1)


def non_clifford_rotations(qc) -> int:
    return sum(1 for inst in qc.data if inst.operation.name == "rz"
               and pi4_multiple(float(inst.operation.params[0])) is None)


def synthesize_circuit(qc_rz, eps: float):
    """Replace each Rz in a Clifford+Rz circuit with exact or gridsynth Clifford+T gates."""
    from qiskit import QuantumCircuit
    out = QuantumCircuit(qc_rz.num_qubits)
    out.global_phase = qc_rz.global_phase
    cache = {}
    for inst in qc_rz.data:
        op = inst.operation
        qubits = [qc_rz.find_bit(q).index for q in inst.qubits]
        if op.name != "rz":
            out.append(op, qubits)
            continue
        theta = float(op.params[0])
        k = pi4_multiple(theta)
        if k is not None:
            for g in PI4_SEQUENCE[k]:
                getattr(out, g)(qubits[0])
            continue
        key = round(theta, 15)
        if key not in cache:
            cache[key] = synth_gridsynth(theta, eps)
        out.compose(cache[key], qubits=qubits, inplace=True)
    return out


def error_vs(original, compiled) -> float:
    from qiskit.quantum_info import Operator
    try:
        V = Operator.from_circuit(compiled).data
    except Exception:
        V = Operator(compiled).data
    return process_infidelity(Operator(original).data, V)


def metrics(qc):
    return dict(t_count=t_count(qc), t_depth=t_depth(qc), gate_count=gate_count(qc),
                cx_count=int(qc.count_ops().get("cx", 0)), depth=qc.depth())


def run(n_values):
    rows = []
    pm, pm_label = qiskit_clifford_t_pass_manager()
    print(f"  Qiskit baseline pipeline: {pm_label}")
    for n in n_values:
        original = qft(n)
        qc_rz = to_clifford_rz(original)
        R = non_clifford_rotations(qc_rz)
        print(f"  n = {n}: {R} non-Clifford rotations")
        for budget in BUDGETS:
            eps = budget / max(R, 1)
            with Timer() as tm:
                compiled = synthesize_circuit(qc_rz, eps)
            row = dict(n=n, method="gridsynth + error budget", budget=budget, eps_per_rotation=eps,
                       rotations=R, compile_s=tm.seconds, **metrics(compiled))
            if n <= VERIFY_MAX_QUBITS:
                row["process_infidelity"] = error_vs(original, compiled)
            rows.append(row)
            opt = optimize_clifford_t(compiled)
            if opt is not None:
                r2 = dict(row, method="gridsynth + error budget + OptimizeCliffordT", **metrics(opt))
                if n <= VERIFY_MAX_QUBITS:
                    r2["process_infidelity"] = error_vs(original, opt)
                rows.append(r2)
        try:
            with Timer() as tm:
                base = pm.run(original)
            row = dict(n=n, method="Qiskit built-in Clifford+T pipeline", budget="default",
                       eps_per_rotation="default", rotations=R, compile_s=tm.seconds, **metrics(base))
            if n <= VERIFY_MAX_QUBITS:
                row["process_infidelity"] = error_vs(original, base)
            rows.append(row)
        except Exception as exc:
            print(f"  baseline failed for n = {n}: {exc}")
    return rows, pm_label


def plot(rows):
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    for budget, color in zip(BUDGETS, RAMP):
        sel = [r for r in rows if r["method"] == "gridsynth + error budget" and r["budget"] == budget]
        x, y = [r["n"] for r in sel], [r["t_count"] for r in sel]
        ax.plot(x, y, "-o", color=color, label=f"gridsynth, total error budget {budget:g}",
                markeredgecolor="white", markeredgewidth=1)
        ax.annotate(f"budget {budget:g}", (x[-1], y[-1]), xytext=(6, 0), textcoords="offset points",
                    va="center", fontsize=8.5, color=MUTED)
    base = [r for r in rows if r["method"] == "Qiskit built-in Clifford+T pipeline"]
    if base:
        checked = [r["process_infidelity"] for r in base if r["process_infidelity"] != ""]
        label = "Qiskit built-in pipeline (default precision"
        label += f", infidelity ≤ {max(checked):.0e})" if checked else ")"
        ax.plot([r["n"] for r in base], [r["t_count"] for r in base], "--s", color=COLORS["qiskit"],
                label=label, markeredgecolor="white", markeredgewidth=1)
    ax.set_xticks(sorted({r["n"] for r in rows}))
    ax.set_xlabel("Qubits in the QFT")
    ax.set_ylabel("T-count")
    ax.set_title("Clifford+T cost of the quantum Fourier transform")
    ax.set_ylim(bottom=0)
    ax.legend(loc="upper left", fontsize=8.5)
    add_note(fig, "Error budget split evenly across the non-Clifford rotations: "
             "ε per rotation = budget / R. QFT without final swaps.")
    save_figure(fig, "fig4_qft_tcount")
    plt.close(fig)


def summarize(rows, pm_label):
    lines = ["## Experiment 3: Clifford+T cost of the QFT", "",
             f"Baseline: Qiskit's built-in pipeline via `{pm_label}`.", "",
             "| n | Method | Budget | ε per rotation | Rotations | T-count | T-depth | Total gates | Process infidelity |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        eps = r["eps_per_rotation"]
        eps_s = f"{eps:.1e}" if isinstance(eps, float) else eps
        inf = r.get("process_infidelity")
        inf_s = f"{inf:.1e}" if isinstance(inf, float) else "not checked"
        lines.append(f"| {r['n']} | {r['method']} | {r['budget']} | {eps_s} | {r['rotations']} | "
                     f"{r['t_count']} | {r['t_depth']} | {r['gate_count']} | {inf_s} |")
    write_summary("exp3_summary.md", "\n".join(lines))


def main(quick: bool = False, replot: bool = False):
    print("Experiment 3: QFT resource scaling")
    if replot:
        plot(read_csv("exp3_qft_scaling.csv"))
        return
    rows, pm_label = run(range(2, 6) if quick else range(2, 9))
    write_csv("exp3_qft_scaling.csv", rows)
    plot(rows)
    summarize(rows, pm_label)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--replot", action="store_true", help="redraw the figure from the saved CSV")
    a = ap.parse_args()
    main(a.quick, a.replot)
