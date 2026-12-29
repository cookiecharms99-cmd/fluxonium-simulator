# Reset optimization and charge landscape work · 2026-12-29

This entry records the profiling and cutoff audit, the one-hour Powell finishing run, and the follow-up local and wide landscape studies. The reproducible inputs, outputs and profiler samples for the first two parts are archived under [Journal/2026-12-29](2026-12-29/). The scripts, test coverage and run instructions were committed to the repository.

## Profile the loop and audit cutoff reliability

The profiling suite measured a saved-pulse replay and short CMA-ES loops with serial and two-worker evaluation. In the serial loop, candidate solves took 35.614 of 35.620 seconds across two generations, so integration dominates loop time. A fresh profiled replay reproduced the same final P(g,0) as the ordinary replay. The process-pool profile measured the parent's wall time around population evaluation. It does not separate worker solve time from startup, scheduling and communication.

For a cutoff check, three 150 ns reference pulses were selected by their recorded cutoff-20 scores: a seeded random pulse, a decent pulse and a good pulse. Controls, fixed charge drive, initial 50/50 mixture, cavity, time grid and solver settings were held fixed while the fluxonium LC cutoff changed. The pulses kept their good > decent > random ranking at cutoffs 13, 20, 30 and 40. Worse pulses did not consistently have larger cutoff shifts. The decent pulse shifted most at 20, while the good pulse's shift at 13 was large compared with its remaining reset error. At cutoff 20, all three standard scores reproduced their archived values, and their absolute differences from cutoff 40 were below 2.1e-5. Close calls or improvements at this scale deserve a higher-cutoff check. Cutoff 40 is a numerical reference here, not proof of convergence. The cycles/ns versus radians/ns convention remains unresolved.

The detailed methods, values, interpretation and limits are in the [profiling and cutoff report](2026-12-29-profiling-and-cutoff.md). Its archived inputs and raw results include the sampled pulses, seeds, tolerances, runtimes and final populations.

## Try a SciPy Powell finishing loop

The Surface run `charge-finish-20261229T193104Z` used SciPy Powell on the 20 charge coefficients of a 150 ns pulse, with flux fixed. It had a one-hour wall budget and stopped successfully after 223 objective evaluations in 882 seconds. The best candidate was the initial center, with P(g,0) = 0.9959302220173814 and no measured improvement. A fresh reproduction matched that score. Powell therefore offered no gain on this starting pulse under these settings. This is a result for one pulse and one search setup, rather than a general comparison between optimizers. Its output and launch log are preserved in `data/output/powell/charge-finish-20261229T193104Z/` and `local_scratch/fluxonium-powell-20261229T193104Z.log` on the Surface.

## Inspect the local landscape

At the Powell starting point, a local scan sampled the estimated descent direction and a perpendicular direction. The scan covered 181 evaluations and took 419.7 seconds. Finite-difference gradient estimates at coefficient steps 0.0002 and 0.0001 had cosine similarity 0.999968. A quadratic fit predicted held-out samples with RMS loss error 6.41e-11. However, the fitted minimum changed P(g,0) by only a few parts in 10^10 under tighter tolerances, and the apparent sign of a tiny step depended on cutoff. The local slice suggests smooth behavior nearby, while its improvements are below a robust numerical scale. It does not establish that the full 20-dimensional objective is smooth or that a gradient optimizer would improve the pulse.

The saved scan, gradient, cutoff check and 3D figure are in `local_scratch/landscape_powell_150ns/`. The frozen center, directions, pulse and solver configuration are in [powell_plane.json](2026-12-29/powell_plane.json), which also provides the starting point for the wide survey.

## Wide survey in progress

The Surface service `fluxonium-wide-20261229T224052Z` launched with eight workers, an eight-hour evaluation budget and seed 1234. It samples three two-dimensional planes over charge-coefficient offsets through ±0.8, up to a 65×65 grid on the local descent plane and 33×33 on each of two comparison planes. It also samples 96 seeded random unit directions at nine distances in the 20-dimensional charge space, for 7,265 planned evaluations. The ±0.8 extent is 800 times the local scan's ±0.001 range. These large offsets are mathematical probes of the simulated objective and have not been checked against hardware limits.

At the checkpoint recorded for this journal entry, all three 9×9 grids had completed and the random-direction batch was running. The center score reproduced as P(g,0) = 0.9959300494305287 with the frozen tighter-tolerance configuration. The job writes progress and sampled values after each batch and renders each completed grid. Check the live `progress.json` before interpreting the survey, since its status changes as the service continues. On the Surface, the output directory is `local_scratch/fluxonium-wide-20261229T224052Z/` and the log is `local_scratch/fluxonium-wide-20261229T224052Z.log`.

## Verification and practical limits

The profiling, cutoff and landscape additions were checked with the pipeline and physics suites: 45 pipeline tests passed, and 15 physics tests passed with one legacy test skipped. Ruff checks passed for the new Python files. The landscape survey was also smoke-tested at small cutoff, including progressive plots and a forced timeout that retained partial samples. The long Surface scan is still running, so this journal does not claim a final wide-landscape result.

The work changed profiling, optimization and analysis code but did not alter the device calibration or simulator physics. A pulse scoring higher in a simulation is not by itself evidence of a physically better experimental pulse, especially at the large charge offsets in the wide scan. Recheck meaningful candidate gains with matched solver settings, adequate cutoff and the calibrated operating constraints.
