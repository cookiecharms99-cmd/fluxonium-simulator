# Tonight’s mission — 2026-12-12

## C · Explore the local loss landscape

Jonathan completed the data audit. Start from the audited 150 ns scaled-joint
restart and ask whether a small, directed move can still improve
`loss = 1 - P(g,0)`. Use the saved run’s control parameterization and the
settings from the audit for every point, including the center.

- [ ] **Jonathan** — Before seeing the scores, pick which shape you expect in
  each slice. Would moving either way hurt, would one sign improve, or would
  both changes be too small to resolve?
- [ ] **AI** — Use one seeded flux-only direction and one seeded charge-only
  direction. Evaluate the center and both signs of a small step along each
  direction (five solves total). Use the restart’s per-block CMA-ES scales and
  record the actual waveform changes as separate flux-phase and charge-drive
  RMS values. If a slice improves beyond numerical variation, check it at
  half the step size.
- [ ] **Jonathan + AI** — Plot the two slices as change in loss from the
  center. Compare the change with the numerical variation seen in the audit,
  and record whether a small-budget local search is worth comparing with
  CMA-ES. Two directions can reveal a promising local move. The broader
  landscape and the need for CMA-ES remain open.

**Done for tonight** when we have the two signed slices and one sentence about
what they justify testing next.

## Tomorrow’s queue

1. **D · Compute — Jonathan + AI.** If a slice shows a reproducible downhill
   direction, compare a simple local search with scaled CMA-ES from the same
   pulse under equal evaluation budgets. Otherwise, prioritize a new shared
   seed for the scaled-versus-unscaled CMA-ES comparison.
2. **E · Performance — AI.** Profile a representative solve using the
   existing benchmark entry point, including separate setup and solve
   timings. Use the measured bottleneck to decide whether a JIT or language
   change would help.
3. **A · Software cleanup — AI.** Tackle one concrete source of friction
   exposed by the probe or profiling.
4. **B · Data pipeline — Jonathan + AI.** Decide what we want to query across
   runs, then build the smallest tool that answers it.

---

## Previous plan and notes

# Today’s plan — 2026-12-11

**Goal:** Check how much of the 150 ns scaled-joint improvement survives a
higher cutoff, then use the population traces to choose the next experiment.

The saved cutoff-20 runs give us a starting point. A/B/C used seed 1234 and
9,601 objective evaluations each, including the initial center.

| Saved run | Fresh reproduction of final `P(g,0)` | Objective evaluations |
| --- | ---: | ---: |
| A · charge-only refinement | 0.995930221 | 9,601 |
| B · joint refinement, shared scale | 0.995656951 | 9,601 |
| C · joint refinement, scaled flux coordinates | 0.996872744 | 9,601 |
| Restart from C, population size 32 | 0.997376397 | 32,001 |

B and C started from the same weights. B kept its starting pulse as the
incumbent, while C improved with flux-coordinate steps scaled by 0.25. That
supports testing the scaled setup further. The restart also improved on C
with a new initial sigma, a larger population, and more evaluations. Its gain
doesn't isolate the effect of population size.

## Do today

- [x] **AI** — Audit the fixed-charge reference pulse, A, C, and the C restart
  at cutoffs 20 and 40 using their saved controls and matched solver settings
  for each pulse. Start with C and the restart. Record final `P(g,0)`, the
  cutoff shift, and whether the ranking holds. Compare the shift to the
  restart's roughly `5.0e-4` gain over C to see how much confidence the
  comparison deserves.
- [ ] **Jonathan** — Before opening the population plots, sketch what you
  expect to see in `P(e,0)`, `P(f,0)`, and `P(g,1)` if the restart clears
  more of the residual excitation. Pick one moment or feature you'd check on
  the pulse. A rough sketch is plenty :3
- [ ] **Jonathan + AI** — Overlay the C and restart controls and population
  traces, using cutoff 40 for both. Jonathan gets first read of the plots.
  Use the charge envelope and flux trajectory alongside the populations to
  ask where the runs diverge and how that fits the reset pathway. Treat any
  proposed mechanism as a hypothesis for a follow-up. Flag the drive's units
  convention if discussing absolute amplitudes.
- [ ] **AI** — Record the results in
  `Journal/2026-12-11-ABC-joint-experiment.md`. Include run IDs, duration,
  cutoff, seed, elapsed time, evaluation counts, and reproduced scores. Plot
  best-so-far `P(g,0)` against evaluations and wall time using the saved
  histories. Refresh `PROJECT_HANDOFF.md` once the audit gives us a verified
  checkpoint.
- [ ] **Jonathan + AI** — Pick one follow-up if the audit and plots justify
  it. If the ranking holds and the gain survives, repeat the B/C comparison
  with one new shared seed and matched budgets to see whether the scaling
  result repeats. If changes with cutoff are comparable to the gain or change
  the ordering, check numerical convergence on those pulses first.

**Stop here for today** once we know whether the gain survives cutoff 40 and
can describe one feature of the trajectories worth testing. The documented
Cython string benchmark favored sampled arrays, so I’d leave solver speed and
the dimension sweep for a later session.

---



- [] unstale-ify instruction sets for any agents in AGENTS.md
- [x] make sure to emphasize that tests are not rigid | todo: separate pipeline functionality tests from correctness of pipeline tests | also make performance tests to gauge whether changes made hinder performance
- [] add in what the full hamiltonian is for clarity in the README
