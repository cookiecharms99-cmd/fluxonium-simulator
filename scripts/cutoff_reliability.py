"""Replay the three frozen 150 ns reference pulses from the December cutoff study."""

from __future__ import annotations

import argparse
import copy
import multiprocessing as mp
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np
import qutip as qt

from source.audit_controls import load_json, resolve_run_directory
from source.run_artifacts import (
    environment_snapshot,
    sha256_file,
    utc_timestamp,
    write_json,
)
from source.simulator import FluxoniumResetSimulator

PIECEWISE_RUN = "flux_150ns_dimtest_40_4939854"
PULSES = {
    "random": ("flux_only_40D_search_20261201T071412Z", "initial_weights.npy"),
    "decent": (PIECEWISE_RUN, "initial_weights.npy"),
    "good": (PIECEWISE_RUN, "best_weights.npy"),
}
CUTOFFS = (13, 20, 30, 40)
REFERENCE = max(CUTOFFS)


def freeze_inputs() -> dict:
    """Require identical calibrated physics and grids, and verify saved files."""
    config = load_json(ROOT / "config/device_calibrated.json")
    times = np.linspace(0, 150, config["model_settings"]["num_t_steps"])
    pulses = {}
    for label, (name, file) in PULSES.items():
        run = resolve_run_directory(name)
        metadata = load_json(run / "metadata.json")
        summary = load_json(run / "summary.json")
        if metadata["physics_config"] != config:
            raise ValueError(f"Physics or control settings differ for {name}")
        for artifact in (file, "controls.npz"):
            if sha256_file(run / artifact) != summary["artifacts_sha256"][artifact]:
                raise ValueError(f"Artifact hash mismatch for {run / artifact}")
        weights = np.load(run / file, allow_pickle=False)
        controls = FluxoniumResetSimulator(config).controls(weights, times)
        with np.load(run / "controls.npz", allow_pickle=False) as saved:
            np.testing.assert_array_equal(times, saved["times"])
            np.testing.assert_allclose(
                controls.charge_drive, saved["charge_drive"], atol=1e-12, rtol=0
            )
            if file == "best_weights.npy":
                np.testing.assert_allclose(
                    controls.external_phase, saved["external_phase"], atol=1e-12, rtol=0
                )
        params = metadata["run_parameters"]
        if label == "random":
            draw = np.random.default_rng(params["seed"]).normal(
                0, 0.1, size=weights.size
            )
            np.testing.assert_array_equal(weights, draw)
        score_key = (
            "initial_center_population"
            if file == "initial_weights.npy"
            else "best_final_ground_population"
        )
        pulses[label] = {
            "run": name,
            "file": file,
            "sha256": summary["artifacts_sha256"][file],
            "seed": params["seed"],
            "initialization": params["initialization_scheme"],
            "recorded_population": summary[score_key],
            "weights": weights.tolist(),
        }
    return {"physics_config": config, "duration_ns": float(times[-1]), "pulses": pulses}


def omitted_sector(cutoff: int, first_omitted: int) -> qt.Qobj:
    """Project onto LC indices >= first_omitted, summing over both photon states."""
    diagonal = (np.arange(cutoff) >= first_omitted).astype(float)
    return qt.tensor(qt.qdiags(diagonal, 0), qt.qeye(2))


def evaluate(inputs: dict, label: str, cutoff: int, tight: bool) -> dict:
    config = copy.deepcopy(inputs["physics_config"])
    settings = config["model_settings"]
    settings["cutoff"] = cutoff
    opts = settings["qutip_opts"]
    if tight:
        for key in ("qutip_atol", "qutip_rtol"):
            opts[key] /= 100
    times = np.linspace(0, inputs["duration_ns"], settings["num_t_steps"])
    weights = np.array(inputs["pulses"][label]["weights"])
    simulator = FluxoniumResetSimulator(config)
    # At the largest cutoff, also measure how much probability visits indices
    # absent from each smaller space. Expectations do not change the dynamics.
    omitted = CUTOFFS[:-1] if cutoff == REFERENCE else ()
    operators = [
        simulator.ground_projector,
        *(omitted_sector(cutoff, n) for n in omitted),
    ]
    start = perf_counter()
    result = simulator.evolve(weights, times, e_ops=operators)
    elapsed = perf_counter() - start
    population = float(np.real(result.expect[0][-1]))
    if not np.isfinite(population) or not 0 <= population <= 1:
        raise ValueError(f"Invalid population {population} for {label} at {cutoff}")
    peaks = {
        str(n): float(np.max(np.real(trace)))
        for n, trace in zip(omitted, result.expect[1:])
    }
    return {
        "pulse": label,
        "cutoff": cutoff,
        "tight": tight,
        "solver_options": opts,
        "method": result.stats["method"],
        "population": population,
        "peak_omitted_probability": peaks,
        "solve_seconds": elapsed,
    }


def compare(rows: list[dict]) -> list[dict]:
    scores = {(r["pulse"], r["tight"], r["cutoff"]): r["population"] for r in rows}
    for row in rows:
        label, tight, cutoff = row["pulse"], row["tight"], row["cutoff"]
        shift = row["population"] - scores[label, tight, REFERENCE]
        row.update(
            shift=shift,
            absolute_shift=abs(shift),
            tight_minus_standard=scores[label, True, cutoff]
            - scores[label, False, cutoff],
        )
    return sorted(rows, key=lambda r: (r["tight"], r["pulse"], r["cutoff"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument(
        "--inputs",
        type=Path,
        help="Replay an exported inputs.json without the run folders",
    )
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args()
    inputs = load_json(args.inputs) if args.inputs else freeze_inputs()
    output = (
        args.output_dir or ROOT / "local_scratch" / f"reliability_{utc_timestamp()}"
    )
    output.mkdir(parents=True, exist_ok=False)
    write_json(output / "inputs.json", inputs)
    rows = []
    start = perf_counter()
    with ProcessPoolExecutor(args.workers, mp_context=mp.get_context("spawn")) as pool:
        jobs = [
            pool.submit(evaluate, inputs, label, n, tight)
            for n in reversed(CUTOFFS)
            for tight in (False, True)
            for label in inputs["pulses"]
        ]
        for future in as_completed(jobs):
            row = future.result()
            rows.append(row)
            print(
                f"{row['pulse']:7} N={row['cutoff']} tight={row['tight']} "
                f"P(g,0)={row['population']:.12f}  {row['solve_seconds']:.2f} s",
                flush=True,
            )
            write_json(output / "progress.json", {"rows": rows})
    elapsed = perf_counter() - start
    write_json(
        output / "results.json",
        {
            "rows": compare(rows),
            "workers": args.workers,
            "objective_evaluations": len(rows),
            "elapsed_seconds": elapsed,
            "reference_cutoff": REFERENCE,
            "environment": environment_snapshot(ROOT),
            "qutip": qt.__version__,
            "numpy": np.__version__,
        },
    )
    print(f"Saved {len(rows)} evaluations in {elapsed:.1f} s to {output}")


if __name__ == "__main__":
    main()
