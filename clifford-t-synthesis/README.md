# Clifford+T Gate Synthesis: Cost, Precision and Noise

Simulation code for my CIS 655 (Computer Architecture, Syracuse University) final project.
It measures what it costs to compile quantum programs into the Clifford+T gate set, which is
the "instruction set" that fault-tolerant quantum computers are expected to run.

The code uses Qiskit's built-in synthesis tools:

- **gridsynth**, the Ross–Selinger algorithm, available as `qiskit.synthesis.gridsynth_rz` since Qiskit 2.3
- **Solovay–Kitaev**, the classic recursive algorithm

It records T-count, T-depth, total gate count, compile time and error for each run.

| Architecture idea (CIS 655) | Quantum counterpart in this repo |
|---|---|
| Instruction set architecture | Clifford+T gate set |
| Compiler / static scheduling | Transpiler + synthesis passes |
| Long-latency functional unit | T gate (needs a distilled magic state) |
| Critical path | T-depth |
| Precision vs. cost trade-off | ε (approximation error) vs. T-count |

## Experiments

| Script | Question | Outputs |
|---|---|---|
| `exp1_tcount_vs_precision.py` | How does T-count grow as you ask for more precision? gridsynth vs. Solovay–Kitaev on random Rz(θ) | `fig1_tcount_vs_precision`, `fig2_compile_time`, `exp1_single_rotation.csv`, `exp1_summary.md` |
| `exp2_bloch_trajectory.py` | What does a synthesized gate sequence actually do to a qubit? | `fig3_bloch_trajectory`, `exp2_trajectory.csv` |
| `exp3_qft_resource_scaling.py` | How do T-count and T-depth scale for a real algorithm (the QFT, 2–8 qubits) under different error budgets? | `fig4_qft_tcount`, `exp3_qft_scaling.csv`, `exp3_summary.md` |
| `exp4_exact_gates.py` | T-counts of exactly representable gates (Toffoli, CCZ, Fredkin, Peres, controlled-S, controlled-H) vs. best known values | `fig5_exact_gates`, `exp4_exact_gates.csv`, `exp4_summary.md` |
| `exp5_noise_tradeoff.py` | If each T gate is noisy, is more precision always better? | `fig6_noise_tradeoff`, `exp5_noise_tradeoff.csv`, `exp5_summary.md` |

Figures are saved to `figures/` as both PNG (300 dpi, for the paper) and SVG (for the website).
Tables and summaries go to `results/`. `run_all.py` combines all summaries into `results/SUMMARY.md`.

## Setup

You need Python 3.10 or newer.

```bash
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows (PowerShell)
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

## Running

**1. Check the environment first:**

```bash
python check_env.py
```

This prints your Qiskit version, checks which synthesis features exist, and runs a smoke test:
synthesizing Rz(π/128) to ε = 1e-10. Selinger's paper reports 142 T gates for that case.
It also writes `results/environment.txt`. Cite the Qiskit version from that file in the paper's
Methodology section.

**2. Quick run** (about 1 minute; use it to confirm everything works):

```bash
python run_all.py --quick
```

**3. Full run** (several minutes; most of the time goes to Solovay–Kitaev at high recursion
depth and the 8-qubit QFT):

```bash
python run_all.py
```

Each experiment can also be run on its own:

```bash
python exp2_bloch_trajectory.py --theta 0.7 --eps 1e-3
```

## Method notes (for the paper's methodology section)

**Unitary distance.**
Each synthesized sequence V is compared with the target U = Rz(θ) using

d(U, V) = min over φ of ‖U − e^{iφ}V‖,

which ignores global phase. That phase is physically unobservable. This is the ε that gridsynth
guarantees.

**Process infidelity.**
1 − |tr(U†V)|² / d² is also reported. For small errors it scales as roughly ε², so infidelity
numbers look much smaller than ε. Say which metric each figure uses.

**QFT error budget.**
The total budget is split evenly across the R non-trivial rotations (ε_each = budget / R). By the
triangle inequality, the whole circuit then stays within the budget. Rotations that are exact
multiples of π/4 are replaced with exact Clifford+T gates (T, S, Z, …) at zero error. Circuits up to
6 qubits are checked against the ideal QFT unitary.

**Noise model (exp5).**
This is a deliberately simple model. Each T/T† gate is followed by single-qubit depolarizing
noise with probability p, and Clifford gates are treated as perfect. The model reflects the idea
that T gates are the expensive, error-prone part. Total error is roughly synthesis error plus
T-count × p. This makes an optimal ε that shrinks as p shrinks. The summary compares the measured
optimum with √p.

**Randomness.**
Random angles use fixed seeds, so reruns give the same angles. Compile times will differ between
machines.

## Filling in the reinforcement-learning comparison (exp4)

`exp4_exact_gates.py` contains an empty dictionary `RL_PAPER_TCOUNT = {}`. To compare against
Rietsch et al. (2024, arXiv:2404.14865), copy the T-counts from their results table into it, for
example:

```python
RL_PAPER_TCOUNT = {"Toffoli": 7, "Controlled-S": 3}
```

Then rerun the script. The figure adds a third bar group automatically.

## Putting it on GitHub

```bash
git init
git add .
git commit -m "Clifford+T synthesis experiments for CIS 655"
```

**With the GitHub CLI:**

```bash
gh repo create clifford-t-synthesis --public --source=. --push
```

**Without the GitHub CLI:** create an empty repo on github.com first, then run:

```bash
git remote add origin https://github.com/<your-username>/clifford-t-synthesis.git
git branch -M main
git push -u origin main
```

Commit the `figures/` and `results/` folders after a full run, so visitors can see the outputs
without running anything. After the run you can embed figures in this README:

```markdown
![T-count vs precision](figures/fig1_tcount_vs_precision.png)
```

## References

- Qiskit contributors. *Qiskit: An Open-source Framework for Quantum Computing.* https://github.com/Qiskit/qiskit
- Selinger, P. "Efficient Clifford+T approximation of single-qubit operators." *Quantum Information & Computation* 15 (2015). arXiv:1212.6253
- Ross, N. J., and Selinger, P. "Optimal ancilla-free Clifford+T approximation of z-rotations." *Quantum Information & Computation* 16 (2016). arXiv:1403.2975
- Dawson, C. M., and Nielsen, M. A. "The Solovay–Kitaev algorithm." *Quantum Information & Computation* 6 (2006). arXiv:quant-ph/0505030
- Amy, M., Maslov, D., Mosca, M., and Roetteler, M. "A meet-in-the-middle algorithm for fast synthesis of depth-optimal quantum circuits." *IEEE TCAD* 32 (2013). arXiv:1206.0758
- Rietsch, S., et al. "Unitary synthesis of Clifford+T circuits with reinforcement learning." arXiv:2404.14865 (2024)
