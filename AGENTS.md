# Collaboration guide

This repository belongs to a physics student working with Dr. Fu on fluxonium active reset. Explain technical and design choices in plain language, including why a change is physically and computationally justified. Do not assume Jonathan already knows software architecture, QuTiP internals, numerical optimization, or reinforcement learning.

## Sources of truth

- Read `README.md` for project scope, current architecture, confirmed findings, and open questions.
  checkpoint and immediate next task. Update or replace this handoff when a
  material project milestone is completed.
- .
- Use `References/Code/` to understand the professor's baseline. Do not modify reference code unless explicitly asked; adapt or compare it elsewhere.
- Treat calibrated experimental values as authoritative when their provenance is known. Use scqubits to construct operators, eigenstates, and model checks, but do not silently replace measured values with simulated values.
- Emphasize performance over clean code but if code feels spaghetti feel free to leave comments or a report explaining changes in conversation or disk.
- Be aggressive in scope and ambitious! Do not restrict self for the sake of carefulness.
## Physics conventions

- Half flux (`0.5 Phi_0`, phase `pi`) is the idle endpoint.
- Quarter flux (`0.25 Phi_0`) is the experimental interaction neighborhood. The value `0.253980967 Phi_0` is a model-derived bare resonance; retain both meanings when relevant.
- The state basis is the fixed fluxonium LC basis tensor the cavity Fock basis. Do not describe the fluxonium itself as harmonic merely because its matrices use an LC basis.
- The intended pathway is `|e,0> -> |f,0> <-> |g,1> -> |g,0>`.
- The practical initial state is a 50/50 incoherent mixture of `|g,0>` and `|e,0>`.
- The reset objective is final `P(g,0)`
- Do not conceal the unresolved cycles/ns versus radians/ns convention. Flag it when it affects interpretation.

## Coding guidance

- Keep device physics, controls, solver execution, and optimizer/file handling separated.
- Prefer names that include physical meaning and units, such as `idle_flux_quanta`, `external_phase`, `duration_ns`, and `cavity_decay_rate`.
- Cache static operators, repeated eigensystems, time grids, and control bases when safe. `mesolve` is expected to dominate runtime; preserve readable abstractions unless profiling identifies them as costly.
- Preserve sparse QuTiP/SciPy operators when they improve the open-system solve. Benchmark before assuming sparse or dense is faster.
- Flux and charge controls should have independent basis definitions. Validate coefficient-vector lengths and pulse endpoints.
- Never change physics and optimize performance in the same unverified step. Compare final populations and representative trajectories before and after performance changes.
- Add focused tests for Hamiltonian Hermiticity, density-matrix trace, non-negative populations, pulse endpoints, deterministic repeated evaluation, and cutoff convergence.
- Use `uv run` for project commands. Do not add dependencies without explaining why they are needed.
- Keep pulse construction and pulse-to-coefficient initialization in
  `source/control_initialization.py`. The simulator maps a supplied candidate
  to controls and dynamics; it should not own or mutate optimizer weights.
- Keep the `joint` and `reference` control protocols explicit. The reference
  protocol is 40 flux coefficients with the calibrated charge drive fixed;
  do not replace it with a copied simulator or accidentally evaluate it using
  the joint-control pathway.

## Experimental discipline

- For benchmarks, match cutoff, initial state, collapse operators, controls, time grid, tolerances, solver method, and whether initialization time is included.
- Record random seed, runtime, objective-evaluation count, final population, duration, and output artifact location.
- Keep the professor's CMA-ES result, the intuitive pulse, and new optimizers comparable under equal evaluation and wall-clock budgets.

## Test triage

- Run `just test-pipeline` for software behavior and `just test-physics` for
  model validation. `just test` runs both suites.
- For a pipeline failure, inspect the failing interface, fixture, or data
  flow first. Smoke runs and serial/parallel agreement test execution, even
  when they use the real solver with a small cutoff.
- For a physics failure, reproduce the case and check the expected result
  against the declared protocol, calibration, and numerical settings.
  Change a model parameter, expected result, or tolerance only when the
  diagnosis supports that change. Report unresolved discrepancies with the
  failing assertion and observed values.

## Working style

- Critique assumptions and suggest alternatives when useful, but label facts, inferences, and open questions separately.
- explain what was changed, why, and how it was checked.
- Keep the project's friendly tone while using precise physics terminology in code and documentation.
- Emphasize performance over clean code but if code feels spaghetti feel free to leave comments or a report explaining changes in conversation or disk.
Classify a new test by what its assertions verify. For example, serial and
parallel evaluations can agree even if both use the wrong physical model.
That comparison belongs in the pipeline suite. Checks of the declared
reference drive and the initial density matrix belong in the physics suite.
