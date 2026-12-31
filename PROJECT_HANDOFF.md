# Project checkpoint · 2026-12-29

The [profiling and cutoff study](Journal/2026-12-29-profiling-and-cutoff.md) is complete. The [manual](commands.md#find-where-time-goes) covers the new profiler and the 24-solve replay from archived weights. No solver or calibration changes were made.

- The full serial loop spent 99.98% of generation time evaluating candidates. Profile one worker for solver details. With multiple workers, the parent measures how long it takes to collect the entire population.
- At 150 ns, the three fixed-charge reference pulses all agreed with cutoff 40 to within 2.1e-5 at cutoff 20. The middle-quality pulse had the largest shift. Treat 13 as a screening cutoff and audit close calls at 30 and 40. Joint pulses still need their own checks.
- The next useful performance test is a matched integrator comparison on the frozen inputs. Check final populations and trajectories before adopting a faster method. Preserve the stored calibration while the cycles/ns versus radians/ns convention remains open.

## Charge landscape at the Powell starting pulse

The Surface Powell run `charge-finish-20261229T193104Z` kept the original
150 ns charge-only pulse after 223 evaluations. Its saved cutoff-20 score
was 0.9959302220173814. The [3D scan](assets/powell_charge_landscape_150ns.png)
and [replay instructions](commands.md#plot-a-local-loss-surface) use the
same fixed flux, 20 charge coefficients and 500 samples.

The gradient estimates at coefficient steps 0.0002 and 0.0001 had cosine
0.999968 and differed by 0.80% in norm of the difference relative to the
finer gradient. These used 100× tighter tolerances. A quadratic fit on
41 points predicted the remaining 40 with RMS loss error 6.41e-11.
The fitted minimum improved P(g,0) by only 3.35e-10 and 3.41e-10 at
100× and 10,000× tighter tolerances. The saved tolerances scored that
same change as a decrease of 6.81e-9. At a positive 0.0001 displacement
along the estimated descent axis the loss increased by 2.29e-9 at cutoff
20 and decreased by 6.56e-9 at 30, both at 100× tighter tolerances.
The local slope is measurable, while the best step depends on cutoff.
The two-dimensional slice gives no guarantee about other directions.

The Surface artifacts are in `local_scratch/landscape_powell_150ns/`.
Seed 1234 sets the perpendicular axis. The main scan took 181 evaluations
and 419.7 s. Three additional cutoff-30 solves took 115.2 s concurrently
with the scan. Three fitted-minimum checks took 17.2 s afterward.

## Wide survey submitted on 2026-12-29

Surface service `fluxonium-wide-20261229T224052Z` started at 17:40 EST.
The center reproduced P(g,0) = 0.9959300494305287 at cutoff 20 with the
tighter tolerances. Check
`local_scratch/fluxonium-wide-20261229T224052Z/progress.json` before
interpreting the [three planes and 96 random directions](commands.md#wide-charge-survey).
The eight-hour budget allows partial results. Compare the loss surfaces
and check any apparent improvement at higher cutoff before drawing conclusions.

## Broad flux patch completed on 2026-12-30

The Surface service `flux-random-patch-20261230T031326Z` completed 20,000
random samples in 9 h 26 min across log-uniform offsets from 0.02 to 4.0 in
all 40 flux coefficients, with the calibrated charge drive held fixed. Its
best P(g,0) was 0.995673941630 at offset 0.02061, versus 0.995444271415 at
the saved center. Replays at cutoffs 20, 30 and 40 showed a consistent gain
of about 2.31e-4. The result is a small local improvement near the minimum
sampled radius. Next, inspect its flux waveform against the calibrated
experimental range before using it as a pulse proposal. The full score cloud
and samples are on the Surface under
`local_scratch/flux-random-patch-20261230T031326Z/`. See the
[journal](Journal/2026-12-29-flux-random-patch.md) and
[launch notes](commands.md#broad-random-flux-patch).

## Local flux gradient measured on 2026-12-30

At the saved 150 ns flux pulse, paired differences with steps 0.001 and
0.0005 agreed within 0.04% in relative gradient norm at cutoff 20.
The steepest direction for increasing P(g,0) had initial slope 0.216 per
unit of coefficient offset. At cutoff 30, a step of 0.0005 in that same
direction gained 5.61e-5, whereas the cutoff-20 slice had already lost
4.00e-4 by step 0.002. The direction toward the best random sample was
84° from the gradient and gained 2.05e-4 at step 0.01 in the cutoff-20 slice.
These measurements suggest testing a local optimizer that adapts to
curvature, with a controlled step size and matched evaluation budget.
The 212-evaluation follow-up took 467 s. The scripts, directional samples,
gradient estimates and plots are under `local_scratch/flux-gradient-audit/`.
