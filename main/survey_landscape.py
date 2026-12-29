"""Survey wide charge-control planes and random rays through a saved local scan."""

from __future__ import annotations

import argparse
import multiprocessing as mp
import os
import shutil
import sys
from pathlib import Path
from time import perf_counter

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ.setdefault(variable, "1")

import numpy as np
import qutip

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from main.plot_landscape import solver_config
from source.analysis.landscape import quadratic_check
from source.analysis.wide_landscape import plot_plane, plot_rays
from source.audit_controls import load_json
from source.optimization.cmaes import evaluate_worker, initialize_worker
from source.run_artifacts import (
    environment_snapshot,
    sha256_file,
    utc_timestamp,
    write_json,
)
from source.simulator import FluxoniumResetSimulator

DEFAULT_INPUT = ROOT / "Journal/2026-12-29/powell_plane.json"
# Distances are Euclidean norms of coefficient changes. Each ray visits all radii.
RADII = np.array([0.001, 0.005, 0.01, 0.025, 0.05, 0.1, 0.2, 0.4, 0.8])
PLANES = {
    "gradient": ("Local descent", "Perpendicular"),
    "fourier": ("Constant correction", "First sine"),
    "random": ("Random axis 1", "Random axis 2"),
}


def survey_directions(snapshot, seed, ray_count):
    center = np.asarray(snapshot["charge_weights"])
    rng = np.random.default_rng(seed)
    random_plane, _ = np.linalg.qr(rng.normal(size=(center.size, 2)))
    planes = {
        "gradient": np.array(snapshot["directions"]),
        "fourier": np.eye(center.size)[:2],
        "random": random_plane.T,
    }
    for axes in planes.values():
        np.testing.assert_allclose(axes @ axes.T, np.eye(2), atol=1e-12)
    rays = rng.normal(size=(ray_count, center.size))
    rays /= np.linalg.norm(rays, axis=1, keepdims=True)
    return center, planes, rays


def levels(points):
    """Double intervals so that earlier points are exact subsets of later grids."""
    size = 9
    while size <= points:
        yield size
        size = 2 * size - 1


def save_progress(output, grids, statistics):
    # Replace complete files so a reader never sees a partially written array.
    np.savez(output / "samples.tmp.npz", **grids)
    (output / "samples.tmp.npz").replace(output / "samples.npz")
    write_json(output / "progress.tmp.json", statistics)
    (output / "progress.tmp.json").replace(output / "progress.json")


def survey(args):
    start = perf_counter()
    output = args.output_dir.resolve()
    snapshot = load_json(args.input)
    center, planes, rays = survey_directions(snapshot, args.seed, args.rays)
    sizes = {
        name: args.points if name == "gradient" else min(args.points, 33)
        for name in planes
    }
    config = solver_config(
        snapshot["physics_config"], snapshot["grid_tolerance_divisor"]
    )
    settings = config["model_settings"]
    times = np.linspace(0, snapshot["duration_ns"], settings["num_t_steps"])
    output.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(args.input, output / "input.json")
    np.savez(
        output / "fixed_flux.npz",
        times=times,
        external_phase=snapshot["external_phase"],
    )
    settings["controls"]["flux"]["saved_controls_path"] = str(output / "fixed_flux.npz")
    sim = FluxoniumResetSimulator(config)
    if sim.n_flux_controls or sim.n_charge_controls != len(center):
        raise ValueError(
            "This survey requires a fixed flux waveform and active charge weights"
        )
    axes = {
        name: np.linspace(-args.radius, args.radius, n) for name, n in sizes.items()
    }
    np.savez(output / "directions.npz", **planes, rays=rays, radii=RADII, center=center)
    metadata = {
        "seed": args.seed,
        "plane_sizes": sizes,
        "radius": args.radius,
        "ray_count": len(rays),
        "radii": RADII.tolist(),
        "input_sha256": sha256_file(args.input),
        "workers": args.workers,
        "budget_seconds": args.seconds,
        "duration_ns": snapshot["duration_ns"],
        "physics_config": config,
        "environment": environment_snapshot(ROOT),
        "qutip": qutip.__version__,
        "source_sha256": sha256_file(Path(__file__)),
    }
    write_json(output / "metadata.json", metadata)
    grids = {name: np.full((size, size), np.nan) for name, size in sizes.items()}
    grids["rays"] = np.full((len(rays), len(RADII)), np.nan)
    total = sum(g.size for g in grids.values()) - len(planes) + 1
    info = {
        "status": "running",
        "objective_evaluations": 0,
        "planned_evaluations": total,
        "completed_grids": {},
        "stage": "center",
        "best_population": None,
    }

    def checkpoint():
        info["elapsed_seconds"] = perf_counter() - start
        save_progress(output, grids, info)
        print(
            f"{info['stage']} · {info['objective_evaluations']}/{total} · "
            f"{info['elapsed_seconds']:.0f} s · {info['status']}",
            flush=True,
        )

    def fill(pool, name, grid, candidates):
        """Keep the partial grid if the deadline falls during a batch."""
        pending = np.argwhere(np.isnan(grid))
        for begin in range(0, len(pending), 4 * args.workers):
            remaining = args.seconds - (perf_counter() - start)
            if remaining <= 0:
                raise mp.TimeoutError
            ij = pending[begin : begin + 4 * args.workers]
            weights = candidates[tuple(ij.T)]
            values = np.array(
                pool.map_async(evaluate_worker, weights, chunksize=1).get(remaining)
            )
            if not np.all(np.isfinite(values) & (values >= 0) & (values <= 1)):
                raise ValueError("Solver returned a nonphysical population")
            grid[tuple(ij.T)] = values
            info["objective_evaluations"] += len(values)
            best = int(values.argmax())
            if values[best] > info["best_population"]:
                info.update(
                    best_population=float(values[best]),
                    best_weights=weights[best].tolist(),
                    best_sample=name,
                )
            checkpoint()

    def map_plane(pool, name, size):
        info["stage"] = f"{name} {size}x{size}"
        stride = (sizes[name] - 1) // (size - 1)
        grid = grids[name][::stride, ::stride]
        axis = axes[name][::stride]
        xy = np.stack(np.meshgrid(axis, axis), axis=-1)
        fill(pool, name, grid, center + xy @ planes[name])
        folder = output / name / str(size)
        folder.mkdir(parents=True)
        np.savez(folder / "grid.npz", axis=axis, loss=1 - grid)
        write_json(folder / "quadratic_check.json", quadratic_check(axis, 1 - grid))
        plot_plane(folder, axis, grid, PLANES[name], metadata)
        info["completed_grids"][name] = size
        checkpoint()

    try:
        baseline = sim.final_ground_population(center, times)
        if not np.isclose(baseline, snapshot["center_population"], atol=1e-10, rtol=0):
            raise ValueError(
                f"Center replay failed: {baseline} vs {snapshot['center_population']}"
            )
        info.update(
            objective_evaluations=1,
            center_population=baseline,
            best_population=baseline,
            best_sample="center",
            best_weights=center.tolist(),
        )
        for name, size in sizes.items():
            grids[name][size // 2, size // 2] = baseline
        checkpoint()
        with mp.get_context("spawn").Pool(
            args.workers, initializer=initialize_worker, initargs=(config, times)
        ) as pool:
            for size in levels(args.points):
                for name, limit in sizes.items():
                    if size <= limit:
                        map_plane(pool, name, size)
                if size == 9:
                    info["stage"] = "random rays"
                    fill(
                        pool,
                        "rays",
                        grids["rays"],
                        center + rays[:, None, :] * RADII[None, :, None],
                    )
                    plot_rays(output, RADII, grids["rays"], baseline)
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
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "local_scratch" / f"wide_{utc_timestamp()}",
    )
    parser.add_argument("--points", type=int, choices=[9, 17, 33, 65], default=65)
    parser.add_argument("--radius", type=float, default=0.8)
    parser.add_argument("--rays", type=int, default=96)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--seed", type=int, default=1234)
    parser.add_argument("--seconds", type=float, default=8 * 3600)
    args = parser.parse_args()
    if (
        args.workers < 1
        or args.rays < 1
        or not all(np.isfinite(x) and x > 0 for x in (args.radius, args.seconds))
    ):
        parser.error("Use positive workers, rays, radius and time budget")
    survey(args)


if __name__ == "__main__":
    main()
