"""Shared helpers for the Clifford+T gate synthesis experiments.

Every experiment script imports from this file, so the error metric, T-count
definition, plot style and output folders are the same everywhere.
"""
from __future__ import annotations

import csv
import math
import platform
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"
RESULTS.mkdir(exist_ok=True)
FIGURES.mkdir(exist_ok=True)

# Colours: a colour-blind-safe categorical order (blue, orange, aqua) for
# methods, and a one-hue blue ramp (light -> dark) for magnitudes.
COLORS = {"gridsynth": "#257de0", "sk": "#f47230", "qiskit": "#00b894"}
RAMP = ["#84b9f3", "#338ced", "#1757ac", "#0f3f80"]
TEXT = "#1f2937"
MUTED = "#6b7280"
GRID = "#e5e7eb"

T_NAMES = {"t", "tdg"}
CLIFFORD_RZ_BASIS = ["cx", "h", "s", "sdg", "x", "z", "rz"]


# ----------------------------------------------------------------------------
# Matrices and error metrics (pure numpy, independent of Qiskit)
# ----------------------------------------------------------------------------
def rz_matrix(theta: float) -> np.ndarray:
    """Rz(theta) = diag(e^{-i theta/2}, e^{i theta/2})."""
    return np.array([[np.exp(-0.5j * theta), 0], [0, np.exp(0.5j * theta)]])


def unitary_distance(U: np.ndarray, V: np.ndarray) -> float:
    """Operator-norm distance min_phi ||U - e^{i phi} V||, ignoring global phase.

    This is the precision measure used by Selinger and by Ross & Selinger.
    For 2x2 unitaries, aligning the phase of tr(U^dagger V) gives the optimum.
    """
    tr = np.trace(U.conj().T @ V)
    phase = np.exp(-1j * np.angle(tr)) if abs(tr) > 1e-300 else 1.0
    return float(np.linalg.norm(U - phase * V, 2))


def process_infidelity(U: np.ndarray, V: np.ndarray) -> float:
    """1 - |tr(U^dagger V)|^2 / d^2: phase-independent, works for n qubits."""
    d = U.shape[0]
    f = abs(np.trace(U.conj().T @ V)) ** 2 / d**2
    return float(max(0.0, 1.0 - f))


def bloch_vector(psi: np.ndarray) -> tuple[float, float, float]:
    """(<X>, <Y>, <Z>) of a single-qubit pure state."""
    a, b = psi[0], psi[1]
    x = 2 * (np.conj(a) * b).real
    y = 2 * (np.conj(a) * b).imag
    z = abs(a) ** 2 - abs(b) ** 2
    return float(x), float(y), float(z)


def product_of(gates: list[tuple[str, np.ndarray]]) -> np.ndarray:
    """Multiply single-qubit gate matrices in circuit order (first gate acts first)."""
    U = np.eye(2, dtype=complex)
    for _, M in gates:
        U = M @ U
    return U


# Rz(k*pi/4) equals T^k up to global phase, so these angles are exact in Clifford+T.
PI4_SEQUENCE = {0: [], 1: ["t"], 2: ["s"], 3: ["s", "t"], 4: ["z"],
                5: ["z", "t"], 6: ["sdg"], 7: ["tdg"]}


def pi4_multiple(theta: float, tol: float = 1e-9):
    """Return k (0..7) if theta is a multiple of pi/4, else None."""
    k = theta / (math.pi / 4)
    r = round(k)
    return int(r) % 8 if abs(k - r) < tol else None


# ----------------------------------------------------------------------------
# Qiskit wrappers (imports kept inside functions so check_env.py can report
# exactly what is missing)
# ----------------------------------------------------------------------------
def gate_matrices(qc) -> list[tuple[str, np.ndarray]]:
    """[(gate name, 2x2 matrix)] for a single-qubit circuit, skipping barriers."""
    from qiskit.quantum_info import Operator
    out = []
    for inst in qc.data:
        op = inst.operation
        if op.name in ("barrier", "delay", "measure"):
            continue
        out.append((op.name, Operator(op).data))
    return out


def t_count(qc) -> int:
    ops = qc.count_ops()
    return int(ops.get("t", 0) + ops.get("tdg", 0))


def t_depth(qc) -> int:
    """Number of layers containing a T or T-dagger gate (the T critical path)."""
    return int(qc.depth(filter_function=lambda inst: inst.operation.name in T_NAMES))


def gate_count(qc) -> int:
    return int(sum(v for k, v in qc.count_ops().items() if k not in ("barrier",)))


def synth_gridsynth(theta: float, eps: float):
    """Ross-Selinger (gridsynth) approximation of Rz(theta) to precision eps."""
    from qiskit.synthesis import gridsynth_rz
    try:
        return gridsynth_rz(theta, epsilon=eps)
    except TypeError:  # older/newer keyword name: fall back to positional
        return gridsynth_rz(theta, eps)


_SK_PASSES: dict[int, object] = {}


def synth_sk(theta: float, recursion_degree: int):
    """Solovay-Kitaev approximation of Rz(theta) at the given recursion degree."""
    from qiskit import QuantumCircuit
    from qiskit.transpiler.passes import SolovayKitaev
    if recursion_degree not in _SK_PASSES:
        _SK_PASSES[recursion_degree] = SolovayKitaev(recursion_degree=recursion_degree)
    qc = QuantumCircuit(1)
    qc.rz(theta, 0)
    return _SK_PASSES[recursion_degree](qc)


def clifford_t_basis() -> list[str]:
    from qiskit.quantum_info import get_clifford_gate_names
    return list(get_clifford_gate_names()) + ["t", "tdg"]


def qiskit_clifford_t_pass_manager(optimization_level: int = 2):
    """Qiskit's own Clifford+T pipeline.

    Uses generate_preset_clifford_t_pass_manager() when available (Qiskit 2.5+),
    otherwise the preset pass manager with a Clifford+T basis (Qiskit 2.1+).
    Returns (pass_manager, label).
    """
    try:
        from qiskit.transpiler import generate_preset_clifford_t_pass_manager
        try:
            return generate_preset_clifford_t_pass_manager(optimization_level=optimization_level), \
                "generate_preset_clifford_t_pass_manager"
        except TypeError:
            return generate_preset_clifford_t_pass_manager(), "generate_preset_clifford_t_pass_manager"
    except ImportError:
        from qiskit.transpiler import generate_preset_pass_manager
        pm = generate_preset_pass_manager(optimization_level=optimization_level,
                                          basis_gates=clifford_t_basis())
        return pm, "generate_preset_pass_manager(basis_gates=Clifford+T)"


def optimize_clifford_t(qc):
    """Apply Qiskit's OptimizeCliffordT peephole pass if this Qiskit has it."""
    try:
        from qiskit.transpiler.passes import OptimizeCliffordT
    except ImportError:
        return None
    try:
        return OptimizeCliffordT()(qc)
    except Exception as exc:  # pass may reject gates outside its basis
        print(f"  OptimizeCliffordT skipped: {exc}")
        return None


# ----------------------------------------------------------------------------
# Output helpers
# ----------------------------------------------------------------------------
class Timer:
    def __enter__(self):
        self.t0 = time.perf_counter()
        return self

    def __exit__(self, *exc):
        self.seconds = time.perf_counter() - self.t0


def _parse(v: str):
    if v == "":
        return v
    for cast in (int, float):
        try:
            return cast(v)
        except ValueError:
            pass
    return v


def read_csv(name: str) -> list[dict]:
    """Read a results CSV back, turning numbers into int/float (used by --replot)."""
    path = RESULTS / name
    if not path.exists():
        raise SystemExit(f"{path.relative_to(ROOT)} not found: run the experiment once first.")
    with path.open(newline="") as f:
        return [{k: _parse(v) for k, v in row.items()} for row in csv.DictReader(f)]


def write_csv(name: str, rows: list[dict]) -> Path:
    path = RESULTS / name
    if not rows:
        return path
    keys = list(rows[0].keys())
    for r in rows[1:]:
        keys += [k for k in r if k not in keys]
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    print(f"  wrote {path.relative_to(ROOT)}")
    return path


def write_summary(name: str, text: str) -> Path:
    path = RESULTS / name
    path.write_text(text.strip() + "\n")
    print(f"  wrote {path.relative_to(ROOT)}")
    return path


def environment_lines() -> list[str]:
    lines = [f"Python {platform.python_version()} on {platform.platform()}"]
    for mod in ("qiskit", "numpy", "matplotlib", "qiskit_aer"):
        try:
            m = __import__(mod)
            lines.append(f"{mod} {getattr(m, '__version__', '?')}")
        except ImportError:
            lines.append(f"{mod} not installed")
    return lines


def setup_matplotlib():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({
        "figure.dpi": 110, "savefig.dpi": 300, "savefig.bbox": "tight",
        "font.size": 10, "axes.titlesize": 11, "axes.titleweight": "bold",
        "axes.edgecolor": MUTED, "axes.labelcolor": TEXT, "text.color": TEXT,
        "xtick.color": MUTED, "ytick.color": MUTED, "axes.grid": True,
        "grid.color": GRID, "grid.linewidth": 0.8, "axes.spines.top": False,
        "axes.spines.right": False, "legend.frameon": False, "lines.linewidth": 2,
        "lines.markersize": 6,
    })
    return plt


def add_note(fig, text: str):
    """Put a caveat line under the plot without overlapping the axis labels."""
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.text(0.01, 0.01, text, fontsize=8, color=MUTED, ha="left", va="bottom", wrap=True)


def save_figure(fig, stem: str):
    for ext in ("png", "svg"):
        path = FIGURES / f"{stem}.{ext}"
        fig.savefig(path)
    print(f"  wrote figures/{stem}.png and .svg")
