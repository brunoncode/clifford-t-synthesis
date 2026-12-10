## Experiment 1: T-count vs. precision (single Rz rotation)

Gridsynth fit: T-count ≈ 3.22 · log2(1/ε) + -8.0 (Selinger 2012 bound: 4 · log2(1/ε) + K; Ross–Selinger is close to 3 · log2(1/ε)).

Selinger check: Rz(π/128) at ε = 1e-10 → 102 T gates (achieved error 4.3e-11); Selinger 2012 reported 142.

| Method | Setting | Mean digits of precision | Mean T-count | T-count range | Mean total gates | Median compile time (s) |
|---|---|---|---|---|---|---|
| gridsynth | ε = 1e-01 | 1.54 | 7.8 | 0–14 | 21.4 | 0.0006 |
| gridsynth | ε = 1e-02 | 2.66 | 18.9 | 1–23 | 50.1 | 0.0009 |
| gridsynth | ε = 1e-03 | 3.45 | 28.9 | 1–33 | 73.7 | 0.0014 |
| gridsynth | ε = 1e-04 | 4.46 | 41.7 | 37–45 | 108.0 | 0.0020 |
| gridsynth | ε = 1e-05 | 5.46 | 51.1 | 42–55 | 131.8 | 0.0025 |
| gridsynth | ε = 1e-06 | 6.46 | 62.2 | 57–64 | 157.7 | 0.0035 |
| gridsynth | ε = 1e-07 | 7.44 | 71.3 | 66–74 | 181.3 | 0.0039 |
| gridsynth | ε = 1e-08 | 8.41 | 82.3 | 76–85 | 207.0 | 0.0047 |
| gridsynth | ε = 1e-09 | 9.40 | 91.7 | 83–96 | 231.7 | 0.0056 |
| gridsynth | ε = 1e-10 | 10.41 | 102.7 | 99–104 | 258.1 | 0.0069 |
| Solovay–Kitaev | degree 0 | 1.40 | 3.0 | 0–7 | 4.5 | 0.0002 |
| Solovay–Kitaev | degree 1 | 1.61 | 16.1 | 0–35 | 27.6 | 0.0001 |
| Solovay–Kitaev | degree 2 | 1.86 | 90.7 | 3–145 | 163.3 | 0.0002 |
| Solovay–Kitaev | degree 3 | 2.48 | 519.5 | 263–599 | 941.2 | 0.0006 |
| Solovay–Kitaev | degree 4 | 3.55 | 2695.1 | 2319–2917 | 4885.4 | 0.0025 |
