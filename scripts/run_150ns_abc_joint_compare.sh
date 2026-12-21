#!/usr/bin/env bash
# Compare the three cutoff-20 A/B/C joint-control refinement arms from the
# saved 150-ns reference flux pulse (reference_6h_legacy_4776599) on a local
# machine under equal objective-evaluation budgets (1 + GENERATIONS * POPSIZE).
#
#   A. Charge-only refinement: hold saved flux fixed; optimize 20 charge coeffs.
#   B. Naive joint refinement: 40 flux + 20 charge coeffs with shared scale.
#   C. Scaled joint refinement: 40 flux + 20 charge coeffs with flux_scale=0.25,
#      charge_scale=1.0 (from physical waveform RMS scaling).
#
# Usage:
#   ./scripts/run_150ns_abc_joint_compare.sh
#   GENERATIONS=700 WORKERS=4 ./scripts/run_150ns_abc_joint_compare.sh
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

GENERATIONS="${GENERATIONS:-600}"
POPSIZE="${POPSIZE:-16}"
WORKERS="${WORKERS:-4}"
SEED="${SEED:-1234}"
OUT_ROOT="${OUT_ROOT:-data/output/cmaes}"
RUN_TAG="${RUN_TAG:-$(date -u +%Y%m%dT%H%M%SZ)}"

PARENT_DIR="data/output/cmaes/reference_6h_legacy_4776599"
PARENT_CONTROLS="${PARENT_DIR}/controls.npz"
PARENT_WEIGHTS="${PARENT_DIR}/best_weights.npy"

if [[ ! -f "$PARENT_CONTROLS" || ! -f "$PARENT_WEIGHTS" ]]; then
  echo "Missing reference parent artifacts in: $PARENT_DIR" >&2
  exit 1
fi

COMMON_ARGS=(
  --physics-config config/device_calibrated.json
  --full-physics
  --duration 150
  --generations "$GENERATIONS"
  --popsize "$POPSIZE"
  --workers "$WORKERS"
  --seed "$SEED"
  --charge-count 20
  --charge-mode calibrated_plus_fourier_correction
  --sigma0-mode sqrt_loss
)

echo "=== Arm A: Charge-only refinement (20D) ==="
uv run python main/run_cmaes.py \
  "${COMMON_ARGS[@]}" \
  --flux-count 0 \
  --fixed-flux saved_controls \
  --saved-flux-controls "$PARENT_CONTROLS" \
  --initialization zero \
  --out-dir "${OUT_ROOT}/abc_A_charge_only_150ns_${RUN_TAG}"

echo "=== Arm B: Naive joint refinement (40D flux + 20D charge, shared scale) ==="
uv run python main/run_cmaes.py \
  "${COMMON_ARGS[@]}" \
  --flux-count 40 \
  --initialization warm_start \
  --warm-start "$PARENT_WEIGHTS" \
  --out-dir "${OUT_ROOT}/abc_B_naive_joint_150ns_${RUN_TAG}"

echo "=== Arm C: Scaled joint refinement (40D flux + 20D charge, flux_scale=0.25) ==="
uv run python main/run_cmaes.py \
  "${COMMON_ARGS[@]}" \
  --flux-count 40 \
  --initialization warm_start \
  --warm-start "$PARENT_WEIGHTS" \
  --flux-scale 0.25 \
  --charge-scale 1.0 \
  --out-dir "${OUT_ROOT}/abc_C_scaled_joint_150ns_${RUN_TAG}"
