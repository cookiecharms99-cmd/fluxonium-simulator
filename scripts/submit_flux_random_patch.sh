#!/usr/bin/env bash
# Launch a checkpointed 12-hour random flux-space survey on the Surface.
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"
stamp="$(date -u +%Y%m%dT%H%M%SZ)"
unit="flux-random-patch-${stamp}"
output="$root/local_scratch/$unit"
mkdir -p "$root/local_scratch"

systemd-run --user --unit="$unit" --working-directory="$root" \
    --description="Broad random flux-control patch survey" \
    --property=Nice=5 --property=RuntimeMaxSec=43320 --property=TimeoutStopSec=60 \
    --property="StandardOutput=append:$output.log" \
    --property="StandardError=append:$output.log" \
    --setenv=OPENBLAS_NUM_THREADS=1 --setenv=MKL_NUM_THREADS=1 \
    --setenv=OMP_NUM_THREADS=1 --setenv=NUMEXPR_NUM_THREADS=1 \
    --setenv=MPLBACKEND=Agg \
    "$(command -v uv)" run --frozen python -u main/survey_flux_patch.py \
    --run flux_150ns_dimtest_40_4939854 --output-dir "$output" \
    --seconds 43200 --samples 20000 --minimum-radius 0.02 \
    --maximum-radius 4.0 --workers 8 --batch-size 32 --seed 12029
printf 'Job %s\nProgress %s/progress.json\nLog %s.log\n' "$unit" "$output" "$output"
