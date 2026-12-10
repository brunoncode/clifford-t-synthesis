"""Experiment 2: watch a Clifford+T sequence approximate a rotation on the Bloch sphere.

Starting from |+>, apply the gridsynth sequence for Rz(theta) one gate at a time
and record the Bloch vector after each gate. The state jumps between discrete
H/S/T moves and only lands on the target at the end.

Outputs
  results/exp2_trajectory.csv
  figures/fig3_bloch_trajectory.png/.svg

    python exp2_bloch_trajectory.py --theta 2.0 --eps 1e-2
"""
import argparse

import numpy as np

from common import (add_note, COLORS, MUTED, RAMP, TEXT, bloch_vector, gate_matrices, rz_matrix,
                    save_figure, setup_matplotlib, synth_gridsynth, t_count, write_csv)


def trajectory(theta: float, eps: float):
    qc = synth_gridsynth(theta, eps)
    psi = np.array([1, 1], dtype=complex) / np.sqrt(2)  # |+>
    target = rz_matrix(theta) @ psi
    tx, ty, tz = bloch_vector(target)
    rows = [dict(step=0, gate="start |+>", x=bloch_vector(psi)[0], y=bloch_vector(psi)[1],
                 z=bloch_vector(psi)[2], distance_to_target=None)]
    for i, (name, M) in enumerate(gate_matrices(qc), start=1):
        psi = M @ psi
        x, y, z = bloch_vector(psi)
        rows.append(dict(step=i, gate=name, x=x, y=y, z=z,
                         distance_to_target=float(np.linalg.norm([x - tx, y - ty, z - tz]))))
    x0, y0, z0 = rows[0]["x"], rows[0]["y"], rows[0]["z"]
    rows[0]["distance_to_target"] = float(np.linalg.norm([x0 - tx, y0 - ty, z0 - tz]))
    return qc, rows, (tx, ty, tz)


def plot(rows, target, theta, eps, n_t):
    plt = setup_matplotlib()
    fig = plt.figure(figsize=(10, 4.6))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.25, 1])

    # Left: path on the sphere
    ax = fig.add_subplot(gs[0, 0], projection="3d")
    ax.set_box_aspect((1, 1, 1), zoom=1.35)
    u, v = np.mgrid[0:2 * np.pi:60j, 0:np.pi:30j]
    ax.plot_surface(np.cos(u) * np.sin(v), np.sin(u) * np.sin(v), np.cos(v),
                    color="#dbeafe", alpha=0.15, linewidth=0)
    t = np.linspace(0, 2 * np.pi, 200)
    for c in [(np.cos(t), np.sin(t), 0 * t), (np.cos(t), 0 * t, np.sin(t)), (0 * t, np.cos(t), np.sin(t))]:
        ax.plot(*c, color="#cbd5e1", lw=0.7)
    xs, ys, zs = (np.array([r[k] for r in rows]) for k in ("x", "y", "z"))
    ax.plot(xs, ys, zs, color=RAMP[1], lw=1.2, alpha=0.8)
    ax.scatter(xs[1:-1], ys[1:-1], zs[1:-1], color=RAMP[1], s=12, depthshade=False)
    ax.scatter([xs[0]], [ys[0]], [zs[0]], color=MUTED, s=50, depthshade=False)
    ax.scatter(*[[c] for c in target], color=COLORS["sk"], marker="*", s=220, depthshade=False)
    ax.scatter([xs[-1]], [ys[-1]], [zs[-1]], color=RAMP[2], s=40, depthshade=False)
    for label, pos in (("|0⟩", (0, 0, 1.18)), ("|1⟩", (0, 0, -1.25)), ("start |+⟩", (1.55, 0, -0.18)),
                       ("target", tuple(1.22 * np.array(target)))):
        ax.text(*pos, label, fontsize=9, color=TEXT, ha="center")
    ax.view_init(elev=20, azim=35)
    ax.set_xlim(-1, 1); ax.set_ylim(-1, 1); ax.set_zlim(-1, 1)
    ax.axis("off")
    ax.set_title(f"State after each gate, Rz({theta:g}) to ε = {eps:g}", pad=14)

    # Right: distance to target vs gate index
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.plot([r["step"] for r in rows], [r["distance_to_target"] for r in rows], "-o",
             color=RAMP[1], markersize=4, markeredgecolor="white", markeredgewidth=0.6)
    ax2.set_xlabel("Gates applied")
    ax2.set_ylabel("Distance to target on the Bloch sphere")
    ax2.set_title("Distance to the target state")
    ax2.set_ylim(bottom=0)
    ax2.annotate(f"final distance {rows[-1]['distance_to_target']:.3f}",
                 (rows[-1]["step"], rows[-1]["distance_to_target"]), xytext=(-10, 18),
                 textcoords="offset points", ha="right", fontsize=9, color=MUTED,
                 arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
    add_note(fig, f"Sequence: {len(rows) - 1} gates, {n_t} of them T or T†, from gridsynth. "
             "Starting state |+⟩; star = ideal Rz(θ)|+⟩.")
    save_figure(fig, "fig3_bloch_trajectory")
    plt.close(fig)


def main(theta: float = 2.0, eps: float = 1e-2):
    print(f"Experiment 2: Bloch trajectory for Rz({theta}) at eps = {eps}")
    qc, rows, target = trajectory(theta, eps)
    write_csv("exp2_trajectory.csv", rows)
    plot(rows, target, theta, eps, t_count(qc))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--theta", type=float, default=2.0)
    ap.add_argument("--eps", type=float, default=1e-2,
                    help="1e-2 gives a short, readable path; try 1e-3 for a longer one")
    ap.add_argument("--quick", action="store_true", help="accepted for run_all.py; no effect")
    a = ap.parse_args()
    main(a.theta, a.eps)
