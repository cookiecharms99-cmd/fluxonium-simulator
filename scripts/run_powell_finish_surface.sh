#!/usr/bin/env bash
# Refine the saved 150 ns charge-only CMA-ES incumbent on this machine.
set -euo pipefail

project_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_root"

parent="${POWELL_PARENT:-joint_ab_A_charge_only_20261203T080132Z}"
budget="${POWELL_SECONDS:-3600}"
output="${1:-data/output/powell/charge-finish-$(date -u +%Y%m%dT%H%M%SZ)}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1

exec uv run python -u main/finish_powell.py \
  --run "$parent" --seconds "$budget" --radius 0.005 --out-dir "$output"
