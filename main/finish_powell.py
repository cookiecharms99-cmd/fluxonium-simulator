"""Refine a saved reset pulse with bounded Powell search and a wall-clock budget."""

from __future__ import annotations

import argparse
import csv
import os
import shutil
import signal
import sys
from pathlib import Path
from time import perf_counter

for variable in (
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
):
    os.environ.setdefault(variable, "1")

import numpy as np
import scipy
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from source.audit_controls import load_json, resolve_run_directory
from source.run_artifacts import (
    create_run_directory,
    environment_snapshot,
    save_controls,
    sha256_file,
    write_json,
)
from source.simulator import FluxoniumResetSimulator


class FinishSearch(Exception):
    """Return control from SciPy while keeping the best completed evaluation."""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True, help="Parent run directory or name")
    parser.add_argument("--seconds", type=float, default=3600)
    parser.add_argument(
        "--radius",
        type=float,
        default=0.005,
        help="Maximum absolute change per saved coefficient",
    )
    parser.add_argument("--out-dir", required=True)
    args = parser.parse_args()
    if not all(np.isfinite(x) and x > 0 for x in (args.seconds, args.radius)):
        parser.error("--seconds and --radius must be finite and positive")

    start = perf_counter()
    parent = resolve_run_directory(args.run)
    parent_metadata = load_json(parent / "metadata.json")
    parent_summary = load_json(parent / "summary.json")
    recorded = parent_summary["best_final_ground_population"]
    config = parent_metadata["physics_config"]
    source_hashes = {}
    for name in ("best_weights.npy", "controls.npz"):
        digest = sha256_file(parent / name)
        if digest != parent_summary["artifacts_sha256"][name]:
            raise ValueError(f"Parent artifact hash mismatch for {name}")
        source_hashes[name] = digest

    center = np.load(parent / "best_weights.npy", allow_pickle=False)
    with np.load(parent / "controls.npz", allow_pickle=False) as saved:
        times = saved["times"]
        saved_phase = saved["external_phase"]
        saved_drive = saved["charge_drive"]

    output = create_run_directory(ROOT, args.out_dir, model="powell")
    flux = config["model_settings"]["controls"]["flux"]
    if flux["coefficient_count"] == 0 and flux["fixed_default"] == "saved_controls":
        # Freeze the actual parent waveform with the job's other inputs.
        frozen = output / "fixed_flux.npz"
        shutil.copyfile(parent / "controls.npz", frozen)
        flux["saved_controls_path"] = str(
            frozen.relative_to(ROOT) if frozen.is_relative_to(ROOT) else frozen
        )

    simulator = FluxoniumResetSimulator(config)
    if (
        center.shape != (simulator.n_controls,)
        or center.size == 0
        or not np.isfinite(center).all()
    ):
        raise ValueError("Parent coefficients do not match the declared control blocks")
    waveforms = simulator.controls(center, times)
    np.testing.assert_allclose(
        waveforms.external_phase, saved_phase, rtol=0, atol=1e-11
    )
    np.testing.assert_allclose(waveforms.charge_drive, saved_drive, rtol=0, atol=1e-11)
    duration = float(times[-1] - times[0])
    metadata = {
        "command": sys.argv,
        "parent": str(parent),
        "parent_artifacts_sha256": source_hashes,
        "parent_recorded_population": recorded,
        "method": "Powell",
        "scipy": scipy.__version__,
        "physics_config": config,
        "environment": environment_snapshot(ROOT),
        "run_parameters": {
            "duration_ns": duration,
            "wall_budget_seconds": args.seconds,
            "coefficient_radius": args.radius,
            "seed": None,
        },
    }
    write_json(output / "physics_config.json", config)
    write_json(output / "metadata.json", metadata)
    np.save(output / "initial_weights.npy", center)

    stop_requested = False

    def request_stop(_signum, _frame):
        nonlocal stop_requested
        stop_requested = True

    signal.signal(signal.SIGTERM, request_stop)
    evaluation_count = 0
    completed_iterations = 0
    baseline = None
    best_population = -np.inf
    best_weights = center
    best_evaluation = None
    longest_solve = 0.0
    reproduced = None

    def checkpoint(status, reason=None):
        pending = output / "summary.tmp.json"
        write_json(
            pending,
            {
                "status": status,
                "stop_reason": reason,
                "elapsed_seconds": perf_counter() - start,
                "duration_ns": duration,
                "objective_evaluations": evaluation_count,
                "completed_powell_iterations": completed_iterations,
                "initial_center_population": baseline,
                "best_final_ground_population": best_population
                if best_evaluation is not None
                else None,
                "best_evaluation": best_evaluation,
                "population_gain": best_population - baseline
                if baseline is not None
                else None,
                "fresh_reproduction_population": reproduced,
            },
        )
        pending.replace(output / "summary.json")

    def check_budget():
        if stop_requested:
            raise FinishSearch("termination_requested")
        # Leave time for the next candidate and one fresh confirmation.
        if perf_counter() - start + 2 * longest_solve + 2 >= args.seconds:
            raise FinishSearch("wall_clock_budget")

    print(f"Powell on {center.size} coefficients from {parent.name}", flush=True)
    print(
        f"Wall budget {args.seconds:g} s · radius {args.radius:g} · {output}",
        flush=True,
    )
    checkpoint("running")

    with (output / "history.csv").open("w", newline="") as stream:
        history = csv.writer(stream)
        history.writerow(
            [
                "evaluation",
                "elapsed_seconds",
                "solve_seconds",
                "population",
                "best_population",
                "coefficient_displacements",
            ]
        )
        stream.flush()

        def objective(offset):
            nonlocal baseline, best_population, best_weights, best_evaluation
            nonlocal evaluation_count, longest_solve
            weights = center + offset
            # SciPy evaluates the initial point again when a search begins.
            if baseline is not None:
                check_budget()
                if np.array_equal(weights, center):
                    return 1 - baseline
            before = perf_counter()
            population = simulator.final_ground_population(weights, times)
            solve_seconds = perf_counter() - before
            longest_solve = max(longest_solve, solve_seconds)
            if not np.isfinite(population) or not 0 <= population <= 1:
                raise ValueError(f"Invalid population from solver: {population}")
            evaluation_count += 1
            if baseline is None:
                if not np.isclose(population, recorded, rtol=0, atol=1e-8):
                    raise ValueError(
                        f"Parent score failed replay: {recorded} vs {population}"
                    )
                baseline = population
            if population > best_population:
                best_population, best_weights = population, weights.copy()
                best_evaluation = evaluation_count
                np.save(output / "best.tmp.npy", best_weights)
                save_controls(
                    output / "controls.tmp.npz",
                    times,
                    simulator.controls(best_weights, times),
                )
                (output / "best.tmp.npy").replace(output / "best_weights.npy")
                (output / "controls.tmp.npz").replace(output / "controls.npz")
                print(
                    f"Evaluation {evaluation_count} · P(g,0)={population:.12f} "
                    f"· gain {population - baseline:+.3e}",
                    flush=True,
                )
            history.writerow(
                [
                    evaluation_count,
                    perf_counter() - start,
                    solve_seconds,
                    population,
                    best_population,
                    offset.tolist(),
                ]
            )
            stream.flush()
            checkpoint("running")
            return 1 - population

        def iteration_complete(_offset):
            nonlocal completed_iterations
            completed_iterations += 1
            check_budget()

        try:
            objective(np.zeros_like(center))
            try:
                result = minimize(
                    objective,
                    np.zeros_like(center),
                    method="Powell",
                    bounds=[(-args.radius, args.radius)] * len(center),
                    callback=iteration_complete,
                    options={"ftol": 1e-8, "xtol": 2e-5},
                )
                reason = f"SciPy: {result.message}"
            except FinishSearch as stop:
                reason = str(stop)
            if (
                not stop_requested
                and perf_counter() - start + longest_solve < args.seconds
            ):
                reproduced = FluxoniumResetSimulator(config).final_ground_population(
                    best_weights, times
                )
                if not np.isclose(reproduced, best_population, rtol=0, atol=1e-10):
                    raise RuntimeError(
                        f"Fresh solve disagrees with best score: {reproduced} vs {best_population}"
                    )
            checkpoint("stopped" if stop_requested else "completed", reason)
            print(
                f"{reason} · {evaluation_count} evaluations · best P(g,0)={best_population:.12f}",
                flush=True,
            )
        except Exception as error:
            checkpoint("failed", f"{type(error).__name__}: {error}")
            raise


if __name__ == "__main__":
    main()
