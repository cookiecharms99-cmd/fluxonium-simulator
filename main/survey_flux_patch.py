"""Randomly sample a broad patch around a saved 40-coefficient flux pulse."""

from __future__ import annotations

import argparse
import multiprocessing as mp
import os
import sys
from itertools import pairwise
from pathlib import Path
from time import perf_counter

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ.setdefault(variable, "1")

import numpy as np
import qutip

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from source.audit_controls import load_json, resolve_run_directory
from source.optimization.cmaes import evaluate_worker, initialize_worker
from source.run_artifacts import (
    environment_snapshot,
    sha256_file,
    utc_timestamp,
    write_json,
)
from source.simulator import FluxoniumResetSimulator

DEFAULT_RUN = "flux_150ns_dimtest_40_4939854"


def random_patch(rng, center, count, minimum_radius, maximum_radius):
    """Sample isotropic directions and log-uniform distances in full weight space."""
    directions = rng.normal(size=(count, center.size))
    directions /= np.linalg.norm(directions, axis=1, keepdims=True)
    radii = np.exp(
        rng.uniform(np.log(minimum_radius), np.log(maximum_radius), size=count)
    )
    return center + directions * radii[:, None], radii


def save_samples(output, weights, radii, populations):
    np.savez(
        output / "samples.tmp.npz",
        weights=weights,
        radii=radii,
        populations=populations,
    )
    (output / "samples.tmp.npz").replace(output / "samples.npz")


def plot_samples(output, radii, populations, baseline):
    from matplotlib.figure import Figure

    figure = Figure(figsize=(11, 5.5), layout="constrained")
    scatter, summary = figure.subplots(1, 2)
    scatter.scatter(
        radii, populations, s=7, alpha=0.22, color="#176f78", rasterized=True
    )
    scatter.axhline(baseline, color="#b24a29", linestyle="--", label="Saved pulse")
    scatter.set_xscale("log")
    scatter.set(
        xlabel="Euclidean offset in 40 flux coefficients",
        ylabel="Final P(g,0)",
        title="Every random sample",
    )
    scatter.legend()

    edges = np.geomspace(float(radii.min()), float(radii.max()), 15)
    centers = np.sqrt(edges[:-1] * edges[1:])
    quantiles = np.full((3, len(centers)), np.nan)
    counts = np.zeros(len(centers), dtype=int)
    for index, (low, high) in enumerate(pairwise(edges)):
        in_bin = (radii >= low) & (
            radii <= high if index == len(centers) - 1 else radii < high
        )
        selected = populations[in_bin]
        counts[index] = len(selected)
        if counts[index]:
            quantiles[:, index] = np.quantile(selected, [0.1, 0.5, 0.9])
    summary.fill_between(
        centers,
        quantiles[0],
        quantiles[2],
        color="#c1dedc",
        label="10th–90th percentiles",
    )
    summary.plot(centers, quantiles[1], marker="o", color="#006b67", label="Median")
    summary.axhline(baseline, color="#b24a29", linestyle="--", label="Saved pulse")
    summary.set_xscale("log")
    summary.set(
        xlabel="Euclidean offset in 40 flux coefficients",
        ylabel="Final P(g,0)",
        title="Score by patch scale",
    )
    summary.legend()
    figure.suptitle("Random flux patch around saved 150 ns reference pulse")
    figure.savefig(output / "random_flux_patch.png", dpi=170, bbox_inches="tight")


def survey(args):
    start = perf_counter()
    parent = resolve_run_directory(args.run)
    parent_metadata = load_json(parent / "metadata.json")
    parent_summary = load_json(parent / "summary.json")
    config = parent_metadata["physics_config"]
    center = np.load(parent / "best_weights.npy", allow_pickle=False)
    with np.load(parent / "controls.npz", allow_pickle=False) as saved:
        times = saved["times"]
        saved_phase = saved["external_phase"]
        saved_drive = saved["charge_drive"]

    simulator = FluxoniumResetSimulator(config)
    if simulator.n_flux_controls != 40 or simulator.n_charge_controls != 0:
        raise ValueError(
            "Expected the reference protocol with 40 flux coefficients and fixed calibrated charge"
        )
    if center.shape != (40,) or not np.isfinite(center).all():
        raise ValueError("Saved center must contain 40 finite flux coefficients")
    controls = simulator.controls(center, times)
    np.testing.assert_allclose(controls.external_phase, saved_phase, rtol=0, atol=1e-11)
    np.testing.assert_allclose(controls.charge_drive, saved_drive, rtol=0, atol=1e-11)
    baseline = simulator.final_ground_population(center, times)
    expected = float(parent_summary["best_final_ground_population"])
    if not np.isclose(baseline, expected, atol=1e-10, rtol=0):
        raise ValueError(f"Center replay failed: {baseline} vs {expected}")

    output = args.output_dir.resolve()
    output.mkdir(parents=True, exist_ok=False)
    rng = np.random.default_rng(args.seed)
    metadata = {
        "method": "uniform random directions in 40D, log-uniform Euclidean offset radii",
        "seed": args.seed,
        "parent_run": str(parent),
        "parent_population": expected,
        "center_weights": center.tolist(),
        "minimum_radius": args.minimum_radius,
        "maximum_radius": args.maximum_radius,
        "planned_samples": args.samples,
        "budget_seconds": args.seconds,
        "workers": args.workers,
        "duration_ns": float(times[-1] - times[0]),
        "physics_config": config,
        "environment": environment_snapshot(ROOT),
        "qutip": qutip.__version__,
        "input_hashes": {
            name: sha256_file(parent / name)
            for name in (
                "best_weights.npy",
                "controls.npz",
                "metadata.json",
                "summary.json",
            )
        },
        "source_sha256": sha256_file(Path(__file__)),
    }
    write_json(output / "metadata.json", metadata)
    info = {
        "status": "running",
        "stage": "random 40D patch",
        "objective_evaluations": 1,
        "planned_evaluations": args.samples + 1,
        "elapsed_seconds": perf_counter() - start,
        "center_population": baseline,
        "best_population": baseline,
        "best_sample": "saved center",
    }
    all_weights = []
    all_radii = []
    all_populations = []

    def checkpoint():
        elapsed = perf_counter() - start
        info["elapsed_seconds"] = elapsed
        if all_populations:
            save_samples(
                output,
                np.concatenate(all_weights),
                np.concatenate(all_radii),
                np.concatenate(all_populations),
            )
            plot_samples(
                output,
                np.concatenate(all_radii),
                np.concatenate(all_populations),
                baseline,
            )
        write_json(output / "progress.tmp.json", info)
        (output / "progress.tmp.json").replace(output / "progress.json")
        print(
            f"{info['stage']} · {info['objective_evaluations']}/{info['planned_evaluations']} · "
            f"{elapsed:.0f} s · best P(g,0)={info['best_population']:.12f} · {info['status']}",
            flush=True,
        )

    checkpoint()
    try:
        with mp.get_context("spawn").Pool(
            args.workers, initializer=initialize_worker, initargs=(config, times)
        ) as pool:
            completed = 0
            while completed < args.samples:
                remaining = args.seconds - (perf_counter() - start)
                if remaining <= 0:
                    raise mp.TimeoutError
                count = min(args.batch_size, args.samples - completed)
                candidates, radii = random_patch(
                    rng, center, count, args.minimum_radius, args.maximum_radius
                )
                values = np.asarray(
                    pool.map_async(evaluate_worker, candidates, chunksize=1).get(
                        remaining
                    )
                )
                if values.shape != (count,) or not np.all(
                    np.isfinite(values) & (values >= 0) & (values <= 1)
                ):
                    raise ValueError(
                        "Solver returned an invalid final ground population"
                    )
                all_weights.append(candidates)
                all_radii.append(radii)
                all_populations.append(values)
                completed += count
                info["objective_evaluations"] = completed + 1
                best = int(values.argmax())
                if values[best] > info["best_population"]:
                    info.update(
                        best_population=float(values[best]),
                        best_sample=f"random sample {completed - count + best}",
                        best_radius=float(radii[best]),
                        best_weights=candidates[best].tolist(),
                    )
                checkpoint()
        info["status"] = "completed"
    except mp.TimeoutError:
        info["status"] = "time_budget_reached"
    except Exception as error:
        info.update(status="failed", error=str(error))
        raise
    finally:
        checkpoint()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", default=DEFAULT_RUN)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "local_scratch" / f"flux_patch_{utc_timestamp()}",
    )
    parser.add_argument("--seconds", type=float, default=12 * 3600)
    parser.add_argument("--samples", type=int, default=20000)
    parser.add_argument("--minimum-radius", type=float, default=0.02)
    parser.add_argument("--maximum-radius", type=float, default=4.0)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--seed", type=int, default=12029)
    args = parser.parse_args()
    if args.samples < 1 or args.workers < 1 or args.batch_size < 1:
        parser.error("samples, workers and batch-size must be positive")
    if not all(
        np.isfinite(value) and value > 0
        for value in (args.seconds, args.minimum_radius, args.maximum_radius)
    ):
        parser.error("time and radii must be finite and positive")
    if args.maximum_radius <= args.minimum_radius:
        parser.error("maximum-radius must exceed minimum-radius")
    survey(args)


if __name__ == "__main__":
    main()
