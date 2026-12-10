## Experiment 3: Clifford+T cost of the QFT

Baseline: Qiskit's built-in pipeline via `generate_preset_clifford_t_pass_manager`.

| n | Method | Budget | ε per rotation | Rotations | T-count | T-depth | Total gates | Process infidelity |
|---|---|---|---|---|---|---|---|---|
| 2 | gridsynth + error budget | 0.01 | 1.0e-02 | 0 | 3 | 3 | 7 | 1.1e-15 |
| 2 | gridsynth + error budget + OptimizeCliffordT | 0.01 | 1.0e-02 | 0 | 3 | 3 | 7 | 1.1e-15 |
| 2 | gridsynth + error budget | 0.001 | 1.0e-03 | 0 | 3 | 3 | 7 | 1.1e-15 |
| 2 | gridsynth + error budget + OptimizeCliffordT | 0.001 | 1.0e-03 | 0 | 3 | 3 | 7 | 1.1e-15 |
| 2 | gridsynth + error budget | 0.0001 | 1.0e-04 | 0 | 3 | 3 | 7 | 1.1e-15 |
| 2 | gridsynth + error budget + OptimizeCliffordT | 0.0001 | 1.0e-04 | 0 | 3 | 3 | 7 | 1.1e-15 |
| 2 | Qiskit built-in Clifford+T pipeline | default | default | 0 | 3 | 3 | 7 | 8.9e-16 |
| 3 | gridsynth + error budget | 0.01 | 3.3e-03 | 3 | 93 | 87 | 236 | 4.6e-06 |
| 3 | gridsynth + error budget + OptimizeCliffordT | 0.01 | 3.3e-03 | 3 | 93 | 87 | 229 | 4.6e-06 |
| 3 | gridsynth + error budget | 0.001 | 3.3e-04 | 3 | 120 | 114 | 312 | 3.7e-08 |
| 3 | gridsynth + error budget + OptimizeCliffordT | 0.001 | 3.3e-04 | 3 | 120 | 114 | 276 | 3.7e-08 |
| 3 | gridsynth + error budget | 0.0001 | 3.3e-05 | 3 | 147 | 141 | 382 | 1.1e-09 |
| 3 | gridsynth + error budget + OptimizeCliffordT | 0.0001 | 3.3e-05 | 3 | 147 | 141 | 357 | 1.1e-09 |
| 3 | Qiskit built-in Clifford+T pipeline | default | default | 3 | 386 | 259 | 911 | 7.9e-14 |
| 4 | gridsynth + error budget | 0.01 | 1.1e-03 | 9 | 273 | 220 | 719 | 2.2e-06 |
| 4 | gridsynth + error budget + OptimizeCliffordT | 0.01 | 1.1e-03 | 9 | 273 | 220 | 673 | 2.2e-06 |
| 4 | gridsynth + error budget | 0.001 | 1.1e-04 | 9 | 393 | 300 | 1030 | 3.1e-08 |
| 4 | gridsynth + error budget + OptimizeCliffordT | 0.001 | 1.1e-04 | 9 | 393 | 300 | 937 | 3.1e-08 |
| 4 | gridsynth + error budget | 0.0001 | 1.1e-05 | 9 | 459 | 350 | 1194 | 2.4e-10 |
| 4 | gridsynth + error budget + OptimizeCliffordT | 0.0001 | 1.1e-05 | 9 | 459 | 350 | 1085 | 2.4e-10 |
| 4 | Qiskit built-in Clifford+T pipeline | default | default | 9 | 1011 | 634 | 2380 | 2.1e-13 |
| 5 | gridsynth + error budget | 0.01 | 5.6e-04 | 18 | 654 | 410 | 1683 | 7.8e-07 |
| 5 | gridsynth + error budget + OptimizeCliffordT | 0.01 | 5.6e-04 | 18 | 654 | 410 | 1545 | 7.8e-07 |
| 5 | gridsynth + error budget | 0.001 | 5.6e-05 | 18 | 801 | 509 | 2056 | 1.2e-08 |
| 5 | gridsynth + error budget + OptimizeCliffordT | 0.001 | 5.6e-05 | 18 | 801 | 509 | 1898 | 1.2e-08 |
| 5 | gridsynth + error budget | 0.0001 | 5.6e-06 | 18 | 993 | 605 | 2551 | 1.1e-10 |
| 5 | gridsynth + error budget + OptimizeCliffordT | 0.0001 | 5.6e-06 | 18 | 993 | 605 | 2429 | 1.1e-10 |
| 5 | Qiskit built-in Clifford+T pipeline | default | default | 18 | 1888 | 1011 | 4452 | 3.9e-13 |
| 6 | gridsynth + error budget | 0.01 | 3.3e-04 | 30 | 1104 | 564 | 2848 | 5.1e-07 |
| 6 | gridsynth + error budget + OptimizeCliffordT | 0.01 | 3.3e-04 | 30 | 1104 | 564 | 2634 | 5.1e-07 |
| 6 | gridsynth + error budget | 0.001 | 3.3e-05 | 30 | 1428 | 710 | 3678 | 7.1e-09 |
| 6 | gridsynth + error budget + OptimizeCliffordT | 0.001 | 3.3e-05 | 30 | 1428 | 710 | 3400 | 7.1e-09 |
| 6 | gridsynth + error budget | 0.0001 | 3.3e-06 | 30 | 1716 | 856 | 4454 | 2.1e-11 |
| 6 | gridsynth + error budget + OptimizeCliffordT | 0.0001 | 3.3e-06 | 30 | 1716 | 856 | 4056 | 2.0e-11 |
| 6 | Qiskit built-in Clifford+T pipeline | default | default | 30 | 3018 | 1389 | 7105 | 6.3e-13 |
| 7 | gridsynth + error budget | 0.01 | 2.2e-04 | 45 | 1665 | 714 | 4323 | not checked |
| 7 | gridsynth + error budget + OptimizeCliffordT | 0.01 | 2.2e-04 | 45 | 1665 | 714 | 3937 | not checked |
| 7 | gridsynth + error budget | 0.001 | 2.2e-05 | 45 | 2229 | 946 | 5713 | not checked |
| 7 | gridsynth + error budget + OptimizeCliffordT | 0.001 | 2.2e-05 | 45 | 2229 | 946 | 5297 | not checked |
| 7 | gridsynth + error budget | 0.0001 | 2.2e-06 | 45 | 2607 | 1117 | 6733 | not checked |
| 7 | gridsynth + error budget + OptimizeCliffordT | 0.0001 | 2.2e-06 | 45 | 2607 | 1117 | 6210 | not checked |
| 7 | Qiskit built-in Clifford+T pipeline | default | default | 45 | 4406 | 1768 | 10384 | not checked |
| 8 | gridsynth + error budget | 0.01 | 1.6e-04 | 63 | 2520 | 943 | 6487 | not checked |
| 8 | gridsynth + error budget + OptimizeCliffordT | 0.01 | 1.6e-04 | 63 | 2520 | 943 | 6100 | not checked |
| 8 | gridsynth + error budget | 0.001 | 1.6e-05 | 63 | 3171 | 1164 | 8206 | not checked |
| 8 | gridsynth + error budget + OptimizeCliffordT | 0.001 | 1.6e-05 | 63 | 3171 | 1164 | 7562 | not checked |
| 8 | gridsynth + error budget | 0.0001 | 1.6e-06 | 63 | 3663 | 1370 | 9562 | not checked |
| 8 | gridsynth + error budget + OptimizeCliffordT | 0.0001 | 1.6e-06 | 63 | 3663 | 1370 | 8716 | not checked |
| 8 | Qiskit built-in Clifford+T pipeline | default | default | 63 | 6038 | 2142 | 14242 | not checked |
