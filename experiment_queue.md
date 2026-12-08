# Experiment queue

This is the short list of experiments worth spending compute time on. Every
completed run should be summarized in `Journal/` with its run directory,
cutoff, seed, evaluation count, and best reproduced `P(g,0)`.

## Already submitted / running

- [ ] **Cutoff-20 flux-dimension reconnaissance** — 20, 40, 60, and 80 flux
  coefficients from the piecewise initialization. The currently submitted job
  has an accidental worker/CPU mismatch, so treat its runtime as unusable for
  benchmarking. Its scores remain exploratory because seed and sigma behavior
  vary by dimension.

## Next priority: fair joint-control refinement

**Question:** Does joint flux-plus-charge CMA-ES fail because joint control is
intrinsically difficult, or because our initial parameter scaling/search setup
is poor?

Start all arms from the same saved 150-ns reference flux waveform
`reference_6h_legacy_4776599`, with the calibrated charge drive and cutoff 20.
Use the same total **objective-evaluation** budget, not merely the same number
of generations.

- [ ] **A. Charge-only refinement** — hold the saved flux waveform fixed;
  optimize 20 calibrated charge-correction coefficients. This is the positive
  control; the earlier result reached about 0.995930.
- [ ] **B. Naive joint refinement** — activate 40 flux + 20 charge
  coefficients from that same physical starting pulse, using one shared CMA-ES
  scale. This establishes the cost of the current parameterization.
- [ ] **C. Scaled joint refinement** — same as B, but use independent initial
  flux and charge coordinate scales chosen from physical waveform RMS changes.
  This is the main engineering test.

Interpretation:

- If C beats B and approaches A, scaling/initialization was the major issue.
- If A remains better than C, staged optimization matches the conditional
  physics better than one-shot joint CMA-ES.
- If none improve from the reference pulse, investigate charge-basis limits or
  a local gradient/SPSA method before adding more CMA-ES complexity.

## Where to run what

| Work | Best place | Why |
| --- | --- | --- |
| Small smoke checks, projection tests, one-generation checks | Laptop | Fast iteration and easy inspection. |
| Long 40D random-search reproducibility run | Laptop overnight | Slightly better observed throughput and no six-hour wall-time cap; use 4 workers so the machine remains stable. It will make the laptop unpleasant to use due to memory pressure. |
| A/B/C joint-refinement comparison | Cluster | Runs independently in the background and can use equal, declared budgets without occupying the laptop. Keep workers no larger than allocated CPUs. |
| Timing benchmark or scaling study | Both | Required to compare laptop and Athene fairly under matching workers, cutoff, and time grid. Do not use an oversubscribed job for timing conclusions. |

## Later, after the A/B/C result

- [ ] Compare population sizes 16 and 32 at equal total evaluations.
- [ ] Test a staged charge-only-then-small-joint schedule against the one-shot
  joint arm.
- [ ] Test a restart from the best incumbent with a deliberately broadened
  sigma, rather than blindly continuing a plateau.
- [ ] Consider a gradient/SPSA local refinement only if the CMA-ES comparison
  shows a stable high-fidelity basin worth exploiting.
