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

## Results

Service `flux-random-patch-20261230T031326Z` was submitted at 22:13 EST on
2026-12-29 and completed 20,000 random samples plus the center replay in
33,998.7 s (9 h 26 min 39 s). The center replay matched the saved score
exactly. Across sampled radii, the median P(g,0) fell as offsets grew.

| Euclidean offset | Samples | Median P(g,0) | Best P(g,0) |
| --- | ---: | ---: | ---: |
| 0.02–0.05 | 3,546 | 0.99111 | 0.99567 |
| 0.05–0.10 | 2,624 | 0.97354 | 0.99497 |
| 0.10–0.25 | 3,479 | 0.91533 | 0.99275 |
| 0.25–0.50 | 2,599 | 0.76173 | 0.98096 |
| 0.50–1.00 | 2,653 | 0.52796 | 0.95529 |
| 1.00–2.00 | 2,503 | 0.33480 | 0.88080 |
| 2.00–4.00 | 2,596 | 0.20020 | 0.66129 |

The highest score was 0.995673941630243 at radius 0.0206112457, close to
the smallest sampled radius. The change from the saved center was about
+2.30e-4. This looks like a small local improvement, rather than evidence of
a distant high-scoring region in this patch. The score remains below the
project's 0.999 target.

I replayed the saved center and best random candidate at cutoffs 20, 30 and
40 using the same stored solver tolerances. The gains were +2.2967e-4,
+2.3078e-4 and +2.3078e-4, respectively. This supports the improvement at
these three cutoffs. It does not validate hardware feasibility or establish
that another region outside the sampled patch cannot score higher.

The score cloud and radial summary (`random_flux_patch.png`) and full
`samples.npz` are on the Surface under
`local_scratch/flux-random-patch-20261230T031326Z/`. Large coefficient
offsets can make the simulated waveform very different from calibrated
experimental controls. Inspect the best candidate's waveform against the
experimentally allowed flux range before treating it as a pulse proposal.
