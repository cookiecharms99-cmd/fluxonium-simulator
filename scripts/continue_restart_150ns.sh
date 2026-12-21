#!/usr/bin/env bash

# continue long campaign from the other continuation

set -euo pipefail

project_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_root"

uv run python main/run_cmaes.py \
  --physics-config config/device_calibrated.json \
  --full-physics \
  --duration 150 \
  --generations 4500 \
  --popsize 32 \
  --workers 8 \
  --seed 1235 \
  --flux-count 40 \
  --charge-count 20 \
  --charge-mode calibrated_plus_fourier_correction \
  --initialization warm_start \
  --warm-start data/output/cmaes/restart_from_abc_C_pop32_150ns-20261209T110341Z/best_weights.npy \
  --flux-scale 0.25 \
  --charge-scale 1.0 \
  --sigma0-mode parent_final \
  --label continue_abc_C_pop32_150ns
