# Broad random patch in flux-control space · 2026-12-29

## Experiment plan

Sample the full 40-dimensional flux-control coefficient space around a saved
150 ns flux-only pulse. Keep the calibrated charge drive and the saved solver
configuration fixed. Draw random isotropic directions and random distances
across several coefficient scales. Checkpoint all completed samples and
summarize reset performance by distance. This is a numerical landscape
exploration, not a hardware-feasibility test.

## Frozen reference and sampling

The anchor is the best pulse from
`data/output/cmaes/flux_150ns_dimtest_40_4939854/`. It has 40 active flux
coefficients, no active charge coefficients, a fixed calibrated charge drive,
150 ns duration and cutoff 20. Its saved P(g,0) is
0.9954442714148741. The new runner reconstructs its controls and independently
replays this score before starting the random patch.

Each point uses a uniformly random unit direction in 40 dimensions. Its
Euclidean coefficient offset is drawn log-uniformly from 0.02 to 4.0. This
spans two hundredfold in offset size and gives samples across the full
40-dimensional space rather than a two-dimensional plane. Seed 12029 makes
the sample stream reproducible. The service is configured for 20,000 random
points, eight workers and a 12-hour wall-clock budget. It may stop at the time
limit with a partial sample set.

The implementation is in [survey_flux_patch.py](../main/survey_flux_patch.py)
and [submit_flux_random_patch.sh](../scripts/submit_flux_random_patch.sh).
Checkpoints and the score plot are written under
`local_scratch/flux-random-patch-20261230T031326Z/` on the Surface. The sample
archive stores every sampled coefficient vector, its radius and final P(g,0).

## Submission checkpoint

Service `flux-random-patch-20261230T031326Z` was submitted at 22:13 EST on
2026-12-29. The initial center replay matched the saved score exactly. The
long random survey is in progress. Read its `progress.json` and inspect the
latest plot before drawing conclusions. Large coefficient offsets can make
the simulated flux waveform very different from calibrated experimental
controls.
