#!/usr/bin/env bash
# Run independently of the terminal on the Surface user service manager.
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"
unit="fluxonium-wide-$(date -u +%Y%m%dT%H%M%SZ)"
output="$root/local_scratch/$unit"
mkdir -p "$root/local_scratch"

systemd-run --user --unit="$unit" --working-directory="$root" \
    --description="Wide fluxonium charge landscape" \
    --property=Nice=5 --property=RuntimeMaxSec=29040 --property=TimeoutStopSec=20 \
    --property="StandardOutput=append:$output.log" --property="StandardError=append:$output.log" \
    --setenv=OPENBLAS_NUM_THREADS=1 --setenv=MKL_NUM_THREADS=1 --setenv=OMP_NUM_THREADS=1 \
    --setenv=NUMEXPR_NUM_THREADS=1 --setenv=MPLBACKEND=Agg \
    "$(command -v uv)" run --frozen python -u main/survey_landscape.py \
    --output-dir "$output" --workers 8 --seconds 28800 --seed 1234 \
    --radius 0.8 --points 65 --rays 96
printf 'Job %s\nProgress %s/progress.json\nLog %s.log\n' "$unit" "$output" "$output"
