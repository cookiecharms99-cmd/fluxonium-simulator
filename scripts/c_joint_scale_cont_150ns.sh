#!/usr/bin/env bash
#
# Continue long campaign for joint-ly optimized run once more :D | this time
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"



uv run python main/run_cmaes.py \
      --physics-config config/device_calibrated.json \
      --full-physics \
      --duration 150 \
      --generations 1000 \
      --popsize 32 \
      --workers 8 \
      --seed 1234 \
      --flux-count 40 \
      --charge-count 20 \
      --charge-mode calibrated_plus_fourier_correction \
      --initialization warm_start \
      --warm-start data/output/cmaes/abc_C_scaled_joint_150ns_20261208T111255Z/best_weights.npy \
      --flux-scale 0.25 \
      --charge-scale 1.0 \
      --sigma0-mode sqrt_loss \
      --label restart_from_abc_C_pop32_150ns
