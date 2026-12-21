# QuTiP Cython string formulation benchmark

Date: 2026-12-08

## Questions

Does switching the time-dependent Hamiltonian in `source/simulator.py` from
pre-sampled NumPy arrays (`qt.coefficient(array, tlist=times)`) to QuTiP 5
Cython-compiled string expressions (`qt.coefficient(expr, args=args)`) speed up
`mesolve` evaluations?

## Method

- Tested on the calibrated device (`config/device_calibrated.json`, cutoff 20,
  `T = 150.0 ns`, `n_t = 500`, 20 flux + 20 charge coefficients) with random
  normal weights (`scale = 0.1`, seed `42`).
- Implemented `hamiltonian_compiled`, `evolve_compiled`, and
  `final_ground_population_compiled` in `source/simulator.py` with expression
  builders in `source/control_expressions.py` and benchmarked in
  `playzone/test_qutip_string.py`. (Preserved in Git history at commit
  `e57aeed`.)
- Profiled a breakdown separating `QobjEvo` construction from `mesolve` execution,
  and also tested reusing a single compiled `QobjEvo` via `H.arguments(args)`
  to eliminate per-evaluation `QobjEvo` construction overhead.

## Results

From `playzone/test_qutip_string.py` (median of 9 warm repeats):

- **Sampled (array):** `2.8212 s`
- **Compiled (string):** `4.2326 s` (`0.667x` speedup, i.e. ~1.5x slower)
- **First compiled run:** `4.3119 s`
- **Fidelity difference:** `4.627e-07`

From the build-vs-solve breakdown (after Cython compilation was cached):

- **Sampled (array):** `build = 0.0011 s`, `solve = 2.7598 s`, `total = 2.7609 s`
- **Compiled (string):** `build = 0.0407 s`, `solve = 3.1334 s`, `total = 3.1741 s`
- **Compiled + reused `QobjEvo.arguments(...)`:** `args = 0.0000 s`, `solve = 3.1727 s`, `total = 3.1727 s`

## Interpretation

1. In QuTiP 5 (`5.3.0`), array-based coefficients (`qt.coefficient(array, tlist=times)`)
   are already backed by compiled Cython/C++ spline interpolation, so each
   adaptive ODE sub-step only performs a fast index lookup and cubic polynomial
   evaluation.
2. By contrast, the analytical string formulation evaluates ~60 `sin`/`cos`
   calls (20 flux harmonics inside `cos(...)`, 20 inside `sin(...)`, plus 20
   charge Fourier terms) at **every** adaptive ODE sub-step, making `mesolve`
   itself slower (`3.17 s` vs `2.76 s`) even when `QobjEvo` rebuild overhead
   is completely eliminated.
3. Reverted the compiled-string methods, removed `source/control_expressions.py`,
   `playzone/test_qutip_string.py`, `qutip_coeffs_1.3/`, and the `cython`
   dependency from `pyproject.toml`.

## Next

Keep the pre-sampled array formulation in `source/simulator.py` and proceed to
the queued experiments in `experiment_queue.md` (starting with the cutoff-20
A/B/C joint-control refinement comparison).
