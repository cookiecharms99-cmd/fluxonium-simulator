#!/usr/bin/env bash

# Flux-only random-initialization search at 40D for a long time
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

GENERATIONS="${GENERATIONS:-1200}"
POPSIZE="${POPSIZE:-16}"
WORKERS="${WORKERS:-8}"
RUN_TAG="$(date -u +%Y%m%dT%H%M%SZ)"
label="flux_only_40D_search"


  uv run python main/run_cmaes.py \
    --physics-config config/device_calibrated.json \
    --full-physics \
    --duration 150 \
    --initialization random \
    --generations "$GENERATIONS" \
    --popsize "$POPSIZE" \
    --workers "$WORKERS" \
    --seed 1234 \
    --flux-count 40 \
    --out-dir "data/output/cmaes/${label}_${RUN_TAG}"
