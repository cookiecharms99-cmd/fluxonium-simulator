# Fluxonium project manual :D

Run `just` for the compact recipe list, or `just manual` to read this guide.
The Justfile is the friendly interface; the Python scripts remain available
when their full `--help` is useful.

## Everyday workflow

```bash
# Run all automated checks.
just test

# Run one suite on its own.
just test-pipeline
just test-physics

# Show saved output directories, newest first.
just latest_data 10
just list-runs

# Interactively choose a run with fzf, then inspect it.
just ez_plot --population-cutoff 20
just ez_cutoff_audit
just ez_benchmark_run
```

The `ez_*` recipes need `fzf`. Their direct counterparts work everywhere and
take an exact run path or name. Put `--` between the Just recipe and flags
intended for the underlying Python script:

```bash
just plot reference_6h_legacy_4776599 -- --population-cutoff 20
just audit reference_6h_legacy_4776599 -- --cutoffs 13 20 40
just benchmark reference_6h_legacy_4776599 -- --repetitions 3 --warmups 1
```

## Launching CMA-ES

`just run` forwards normal flags to `main/run_cmaes.py`. It is intentionally
thin: the saved effective configuration and the run directory are the source
of truth, not a second command wrapper.

```bash
# Tiny plumbing check.
just run -- --generations 2 --popsize 4 --workers 2

# Full fixed-charge, flux-only reference run.
just run -- --physics-config config/device_calibrated.json --full-physics \
  --duration 150 --generations 1000 --popsize 16 --workers 4 \
  --label reference-150ns

# Joint exploratory run: the device config stays the same; this run activates
# a 20-coefficient additive charge-correction block.
just run -- --physics-config config/device_calibrated.json --full-physics \
  --charge-count 20 --initialization random_flux_zero_charge \
  --duration 150 --generations 1000 --popsize 16 --workers 4

# Hold a parent flux waveform while optimizing only charge corrections.
just run -- --physics-config config/device_calibrated.json --full-physics \
  --flux-count 0 --charge-count 20 --fixed-flux saved_controls \
  --saved-flux-controls data/output/cmaes/PARENT/controls.npz \
  --initialization zero --duration 150 --generations 1000 --popsize 16 --workers 4

# Continue a compatible flux-only parent with a declared exploration scale.
# `parent_final` reads the parent artifact's final sigma; `sqrt_loss` uses the
# evaluated center; `fixed` requires an explicit number.
just run -- --physics-config config/device_calibrated.json --full-physics \
  --initialization warm_start --warm-start data/output/cmaes/PARENT/best_weights.npy \
  --sigma0-mode parent_final --duration 150 --generations 200 --popsize 16 --workers 4

# Continue a compatible saved 40-flux-weight run.
just run -- --physics-config config/device_calibrated.json --full-physics \
  --initialization warm_start \
  --warm-start data/output/cmaes/reference_6h_legacy_4776599/best_weights.npy \
  --duration 150 --generations 1000 --popsize 16 --workers 4
```

Use `uv run python main/run_cmaes.py --help` to see all runner flags. A warm
start must match the active control-vector shape exactly; cross-duration or
cross-basis transfer needs an explicit projection step.

## Performance checks

The benchmark separates simulator construction, a cached solve, and a fresh
simulator-plus-solve. It can also time a tiny real CMA-ES generation without
writing an experiment artifact:

```bash
just benchmark reference_6h_legacy_4776599 -- \
  --repetitions 1 --warmups 0 \
  --campaign-generations 1 --campaign-workers 1 4 8 \
  --campaign-popsize 16 --campaign-repetitions 1
```

Benchmark JSON files go to `local_scratch/` by default. Do not compare timings
unless cutoff, time grid, worker count, and machine are recorded.

### Find where time goes

`just profile` records function calls using Python's standard library. Start
with a short serial run to see inside each solve. Use the regular runner
flags after `loop --`. The default runner uses smoke physics. Pass
`--full-physics` for the calibrated cutoff and time grid.

```bash
just profile solve flux_150ns_dimtest_40_4939854
just profile loop -- --duration 2 --generations 1 --popsize 4 --workers 1
just profile loop -- --full-physics --initialization piecewise_lstsq \
  --generations 2 --popsize 4 --workers 1 --seed 1234 --sigma0-mode fixed --sigma0 0.01
# Repeat with --workers 2 to see how long the parent waits for populations.
```

Each invocation creates a new folder under `local_scratch/`. Set a custom
path with `just profile --output-dir PATH loop -- ...`. Runner artifacts go
inside `campaign/`. Existing folders are protected. Inspect the output with
`uv run python -m pstats PATH/calls.prof` or read the two sorted tables in
`functions.txt`. The machine-readable `profile.json` contains the configuration,
scores, elapsed time and selected function timings.

- **Solve** replays saved best weights twice on fresh simulators. The first
  replay is unprofiled and the scores must agree. Artifact loading and Python
  imports are outside the timed interval.
- **Loop** includes setup, initial score, population evaluations, checkpoint
  writes and final reproduction. The latter is one extra solve beyond the
  evaluation budget. The first generation can include worker startup. Each
  subsequent history interval includes the previous checkpoint.
- **Read the times** as nested measurements. For example, `mesolve` includes
  `integration`, which includes the SciPy derivative callback when present.
  `self_seconds` excludes separately profiled callees. Native work can be
  attributed to its Python caller. Parallel reports follow the parent main
  thread only. `pool_map_including_wait` includes the workers' computation,
  scheduling and communication. Their individual calls are invisible here.
  Use `just benchmark` for repeated unprofiled timing. Profilers add overhead,
  especially the thread-specific profiler used for parallel campaigns.

### Repeat the 150 ns cutoff study

```bash
# Use the archived inputs, even on a checkout with no data folder.
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  uv run python scripts/cutoff_reliability.py --workers 3 \
  --inputs Journal/2026-12-29/inputs.json
```

Omit `--inputs` to reload and verify the original local run artifacts. The
study runs 24 solves. `results.json` records signed shifts relative to cutoff
40 at the same tolerance and the peak probability in omitted LC indices.
See the [study notes](Journal/2026-12-29-profiling-and-cutoff.md) for scope
and interpretation.

### Plot a local loss surface

```bash
just landscape --run data/output/powell/charge-finish-20261229T193104Z \
  --block charge --workers 8 --check-cutoff 30 --verify-minimum
# Regenerate the PNG and rotatable HTML from an existing scan.
just landscape --replot local_scratch/landscape_powell_150ns
```

Use a run directory or a CMA-ES run name with the current controls schema.
The script checks that the weights reproduce both saved waveforms and the
recorded score. For a joint run, choose `--block flux` or `--block charge`.
Each scan changes one block, defaulting to charge when active. The other
waveform stays fixed.

The vertical axis is the change in loss `1 - P(g,0)` relative to the center
at the same solver precision. Positive x follows the negative gradient
estimated by central differences. The y direction is perpendicular and set
by `--seed` (default 1234). Both are unit vectors in coefficient space.
A zero gradient falls back to a seeded plane. Use `--radius` for the half-width
of each axis, `--points` for the odd grid size and `--step` for the larger
finite-difference step. The initial comparison halves that step for every
active coefficient. A direction cosine near 1 indicates that the two
gradient estimates point the same way.

For grids with at least five points per axis, the script fits a quadratic
surface to alternating points and measures prediction error on the held-out
points in `quadratic_check.json`. Use `--verify-minimum` to simulate the fitted
minimum at all three precisions if it falls inside the grid. This adds three
solves and writes `minimum_check.json`.

A scan with d coefficients and n points per axis takes 4d + n² + 20 solves.
The optional cutoff check adds three. It reuses the same direction, testing
both signs at half the requested step. The grid and gradient use 100×
tighter absolute and relative tolerances than the saved run. A close-up
also measures the same direction at the saved settings and at 10,000×
tighter tolerances. This lets you compare changes too small to see on the
surface. Each tolerance setting has its own baseline.

Outputs go into a new folder under `local_scratch/`, or use `--output-dir`.
Open `landscape.html` to rotate the surface and inspect samples, or use
`landscape.png` for the figure and close-up. The folder includes
`gradient.npz` (weights, directions, losses and gradients), `grid.npz`
(rows y, columns x), `metadata.json`, and `summary.json`. Rows of the
slope and probe arrays follow `probe_tolerance_divisors` in the metadata.

## Wide charge survey

Run `bash scripts/submit_wide_landscape.sh` on the Surface to start a
detached eight-worker job with an eight-hour evaluation budget. The script
prints the service name, log and progress paths. Each launch starts a new run.

The [frozen input](Journal/2026-12-29/powell_plane.json) preserves the 150 ns
flux waveform, charge center, local directions and solver settings. Each axis
extends to ±0.8 in charge coefficient units, 800 times the local span.
The descent plane reaches 65×65. The constant versus first sine plane and
a seeded random plane reach 33×33. All three reuse coarser grids starting
at 9×9. Another 96 random directions sample nine distances each in the
20-dimensional charge space. The full run takes 7,265 evaluations.

Under `local_scratch/<service>/`, check `progress.json` and `samples.npz`
after each batch. The arrays hold final P(g,0), with NaN for unevaluated
points. Each completed grid, for example `gradient/9/`, contains loss
(1 − P(g,0)) in `grid.npz`, a quadratic fit check and PNG and interactive
HTML plots. See `random_rays.png` for the spread across directions.
Large offsets explore the simulation without checking hardware limits.

## Broad random flux patch

Launch the job with

```bash
bash scripts/submit_flux_random_patch.sh
```

This starts a 12-hour, eight-worker random survey of the 40 active flux
coefficients around the saved 150 ns flux-only pulse. The calibrated charge
drive remains fixed. Each sample uses an isotropic random direction in the
full 40-dimensional coefficient space and a log-uniform Euclidean offset
between 0.02 and 4.0 coefficient units. The seed is 12029. The default cap is
20,000 samples, or the 12-hour budget if that arrives first.

The service saves its `progress.json`, `samples.npz`, metadata and a current
score-versus-offset plot under `local_scratch/flux-random-patch-<UTC stamp>/`.
The samples archive contains coefficient vectors, their Euclidean offsets and
final P(g,0). Check the service and progress file before using interim data.
Large offsets are broad numerical probes and are not a hardware-feasibility
check.

## Cluster helper

```bash
just pull-cluster-data
```

This repository's command contains Jonathan's Athene endpoint. Other users
should make an equivalent local recipe rather than editing shared research
history.
