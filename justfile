# Friendly project tasks. Run `just manual` for examples and advanced flags.

# Show the compact recipe list.
default:
    @just --list

# Display the complete manual. batcat is optional; plain cat works everywhere.
manual:
    @if command -v batcat >/dev/null 2>&1; then batcat commands.md; else cat commands.md; fi

# Historical friendly name for the manual.
desc:
    @just manual

# Show current data files by recency
latest_data num:
    find data/output/cmaes -mindepth 1 -maxdepth 1 -type d -print0 | xargs -0 ls -dt | head -n {{ num }}

# Run both automated suites.
test:
    uv run pytest -q

# Check config, runner, optimizer, and artifact behavior.
test-pipeline:
    uv run pytest -q tests/pipeline

# Check model conventions, waveforms, and numerical behavior.
test-physics:
    uv run pytest -q tests/physics

# Direct, scriptable entry points. Append any underlying script flags after
# the declared recipe arguments; see `just manual` for examples.
run +args="":
    @set -- {{ args }}; if [ "$#" -gt 0 ] && [ "$1" = "--" ]; then shift; fi; uv run python main/run_cmaes.py "$@"

plot run +args="":
    @set -- {{ args }}; if [ "$#" -gt 0 ] && [ "$1" = "--" ]; then shift; fi; uv run python main/plot_run.py "{{ run }}" "$@"

audit run +args="":
    @set -- {{ args }}; if [ "$#" -gt 0 ] && [ "$1" = "--" ]; then shift; fi; uv run python source/audit_controls.py --run "{{ run }}" "$@"

benchmark run +args="":
    @set -- {{ args }}; if [ "$#" -gt 0 ] && [ "$1" = "--" ]; then shift; fi; uv run python main/benchmark_simulator.py --run "{{ run }}" "$@"

analyze +runs="":
    uv run python main/analyze_run.py {{ runs }}

list-runs:
    find data/output/cmaes -mindepth 1 -maxdepth 1 -type d -printf '%f\n' | sort

# pull data from the cluster :D
pull-cluster-data:
    rsync -avz --progress jseepaul2023@athene-login.hpc.fau.edu:~/fluxonium-simulator/data/output/cmaes/ ./data/output/cmaes/

# Pull completed Surface random-flux survey artifacts, with resumable partials.
pull-surface-data host="surface" run="flux-random-patch-20261230T031326Z":
    mkdir -p "local_scratch/{{ run }}" && rsync -avz --progress --partial --update "{{ host }}:~/Documents/05_Research/Fluxonium-Optimization/local_scratch/{{ run }}/" "local_scratch/{{ run }}/"

# Pull CMA-ES output from Mochi into the local run archive.
pull-mochi-data host="mochi":
    mkdir -p data/output/cmaes && rsync -avz --progress --partial --update "{{ host }}:~/Documents/05_Research/Fluxonium-Optimization/data/output/cmaes/" ./data/output/cmaes/

# Interactive helpers for local exploration. They require fzf.
# Example: just ez_plot --population-cutoff 13
ez_plot +args="":
    RUN_DIR="$(ls -1td --time=birth data/output/cmaes/*/ 2>/dev/null | fzf)" && \
    uv run python main/plot_run.py "$RUN_DIR" {{ args }}

# Quick audit on a selected run directory.
ez_cutoff_audit:
    uv run source/audit_controls.py --run "$(ls -1td --time=birth data/output/cmaes/*/ 2>/dev/null | fzf)"

# Quick benchmark on a selected run directory.
ez_benchmark_run:
    uv run main/benchmark_simulator.py --run "$(ls -1td --time=birth data/output/cmaes/*/ 2>/dev/null | fzf)"

# Profile a saved solve or the CMA-ES runner, including checkpoint I/O.
profile +args:
    uv run python main/profile_reset.py {{ args }}

# Sample and visualize a saved pulse's local loss surface.
landscape +args:
    uv run python main/plot_landscape.py {{ args }}
