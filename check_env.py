"""Run this first: checks that your Qiskit has every feature the experiments use.

    python check_env.py

It prints what is available, runs two tiny synthesis tests, and saves the
versions to results/environment.txt so you can cite them in the paper.
"""
import inspect
import math

from common import (RESULTS, environment_lines, gate_matrices, product_of, rz_matrix,
                    synth_gridsynth, synth_sk, t_count, unitary_distance)


def check(label, fn):
    try:
        result = fn()
        print(f"  [ok]      {label}" + (f": {result}" if result else ""))
        return True
    except Exception as exc:
        print(f"  [missing] {label}: {type(exc).__name__}: {exc}")
        return False


def main():
    print("Environment")
    lines = environment_lines()
    for line in lines:
        print("  " + line)

    print("\nFeatures")
    ok = True
    ok &= check("qiskit.synthesis.gridsynth_rz (Qiskit 2.3+)",
                lambda: "signature " + str(inspect.signature(
                    __import__("qiskit.synthesis", fromlist=["gridsynth_rz"]).gridsynth_rz)))
    ok &= check("qiskit.transpiler.passes.SolovayKitaev",
                lambda: __import__("qiskit.transpiler.passes", fromlist=["SolovayKitaev"]).SolovayKitaev and "")
    ok &= check("qiskit.quantum_info.get_clifford_gate_names (Qiskit 2.1+)",
                lambda: str(__import__("qiskit.quantum_info", fromlist=["x"]).get_clifford_gate_names()))
    check("optional: OptimizeCliffordT pass",
          lambda: __import__("qiskit.transpiler.passes", fromlist=["OptimizeCliffordT"]).OptimizeCliffordT and "")
    check("optional: generate_preset_clifford_t_pass_manager (Qiskit 2.5+)",
          lambda: __import__("qiskit.transpiler", fromlist=["x"]).generate_preset_clifford_t_pass_manager and "")

    print("\nSmoke tests")

    def grid_test():
        theta, eps = math.pi / 128, 1e-10
        qc = synth_gridsynth(theta, eps)
        err = unitary_distance(rz_matrix(theta), product_of(gate_matrices(qc)))
        assert err <= 2 * eps, f"error {err:.2e} exceeds target {eps:.0e}"
        return (f"Rz(pi/128) to 1e-10 uses {t_count(qc)} T gates, error {err:.1e} "
                f"(Selinger 2012 reported 142 T gates for this case)")

    def sk_test():
        qc = synth_sk(0.8, 2)
        err = unitary_distance(rz_matrix(0.8), product_of(gate_matrices(qc)))
        return f"Rz(0.8) at recursion degree 2 uses {t_count(qc)} T gates, error {err:.1e}"

    ok &= check("gridsynth", grid_test)
    ok &= check("Solovay-Kitaev", sk_test)

    (RESULTS / "environment.txt").write_text("\n".join(lines) + "\n")
    print("\nSaved results/environment.txt")
    print("\nAll required features found." if ok else
          "\nSomething required is missing: run  pip install -U -r requirements.txt  and try again.")


if __name__ == "__main__":
    main()
