#!/usr/bin/env bash
#
# Run 3 experiments for ~350 generations overnight on random initialization for random charge on good charge with different optimziation modes: free fourier, fourier plus envelope, fourier times envelope
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

GENERATIONS="${GENERATIONS:-350}"
POPSIZE="${POPSIZE:-16}"
WORKERS="${WORKERS:-4}"
SEED="${SEED:-1234}"
RUN_TAG="$(date -u +%Y%m%dT%H%M%SZ)"

run_experiment(){
local label="$1"
local charge-mode="$2"

uv run python main/run_cmaes.py \
--physics-config config/device_calibrated.json \
--initialization "random" \
--full-physics \
--duration 150 \
--generations "$GENERATIONS" \
--popsize "$POPSIZE" \
--workers "$WORKERS" \
--seed "$SEED" \
--flux-count 0 \
--charge-count 20 \
--fixed-flux random_sine \
--fixed-flux-harmonic-count 40 \
--fixed-flux-seed 20261130 \
--fixed-flux-scale 0.1 \
--out-dir "data/output/cmaes/${label}_${RUN_TAG}"
}

# 1. Free fourier!
run_experiment \
"free_fourier_mode_150ns_rand" \
"free_fourier"

run_experiment \
"plus_fourier_correction_150ns_rand" \
"calibrated_plus_fourier_correction"

run_experiment \
"times_fourier_correction_150ns_rand" \
"calibrated_times_one_plus_fourier_correction"
