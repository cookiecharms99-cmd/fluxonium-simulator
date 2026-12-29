"""Sample the reset loss around a saved pulse and plot a gradient-aligned plane."""

from __future__ import annotations

import argparse
import copy
import multiprocessing as mp
import os
import sys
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


def gradient_plane(gradient, seed):
    """Positive x follows estimated descent. Choose y independently in its complement."""
    rng = np.random.default_rng(seed)
    norm = np.linalg.norm(gradient)
    first = -gradient / norm if norm else rng.normal(size=len(gradient))
    first /= np.linalg.norm(first)
    second = rng.normal(size=len(gradient))
    second -= first * (first @ second)
    return np.stack([first, second / np.linalg.norm(second)])


def central_gradients(samples, steps):
    """Samples have axes [step size, coefficient, sign (-,+)] and contain loss."""
    return (samples[:, :, 1] - samples[:, :, 0]) / (2 * steps[:, None])


def gradient_agreement(coarse, fine):
    magnitude = np.linalg.norm(fine)
    product = np.linalg.norm(coarse) * magnitude
    return {
        "norms": [float(np.linalg.norm(coarse)), float(magnitude)],
        "cosine": float(coarse @ fine / product) if product else None,
        "relative_change": float(np.linalg.norm(coarse - fine) / magnitude)
        if magnitude
        else None,
    }


def sample(pool, candidates, label):
    print(f"{label} · {len(candidates)} solves", flush=True)
    values = []
    for index, population in enumerate(pool.imap(evaluate_worker, candidates), 1):
        if not np.isfinite(population) or not 0 <= population <= 1:
            raise ValueError(f"Invalid P(g,0) in {label}: {population}")
        values.append(1 - population)
        if index % 20 == 0 or index == len(candidates):
            print(f"  {index}/{len(candidates)}", flush=True)
    return np.array(values)


def solver_config(config, factor):
    adjusted = copy.deepcopy(config)
    options = adjusted["model_settings"].setdefault("qutip_opts", {})
    for key, default in (("qutip_atol", 1e-8), ("qutip_rtol", 1e-6)):
        options[key] = float(options.get(key, default)) / factor
    return adjusted


def scan(args, output):
    start = perf_counter()
    run = resolve_run_directory(args.run)
    config = load_json(run / "metadata.json")["physics_config"]
    expected = load_json(run / "summary.json")["best_final_ground_population"]
    center = np.load(run / "best_weights.npy", allow_pickle=False)
    flux = config["model_settings"]["controls"]["flux"]
    if flux.get("saved_controls_path"):
        flux["saved_controls_path"] = str(ROOT / flux["saved_controls_path"])
    simulator = FluxoniumResetSimulator(config)
    with np.load(run / "controls.npz", allow_pickle=False) as saved:
        times = saved["times"]
        waveform = simulator.controls(center, times)
        np.testing.assert_allclose(
            waveform.external_phase, saved["external_phase"], rtol=0, atol=1e-11
        )
        np.testing.assert_allclose(
            waveform.charge_drive, saved["charge_drive"], rtol=0, atol=1e-11
        )

    split = simulator.n_flux_controls
    block = args.block or ("charge" if simulator.n_charge_controls else "flux")
    indices = np.arange(center.size)[
        slice(split, None) if block == "charge" else slice(0, split)
    ]
    if len(indices) < 2:
        raise ValueError(
            f"Need at least two active {block} coefficients to define a plane"
        )
    steps = np.array([args.step, args.step / 2])
    axis = np.linspace(-args.radius, args.radius, args.points)
    axis[args.points // 2] = 0
    offsets = np.array([-1.0, 1.0])
    config_tight = solver_config(config, 100)
    context = mp.get_context("spawn")
    output.mkdir(parents=True, exist_ok=False)
    print(f"Saving to {output}", flush=True)
    metadata = {
        "run": str(run),
        "physics_config": config,
        "seed": args.seed,
        "block": block,
        "duration_ns": float(times[-1] - times[0]),
        "time_samples": len(times),
        "workers": args.workers,
        "cutoff": simulator.cutoff,
        "dimension": len(indices),
        "weights_sha256": sha256_file(run / "best_weights.npy"),
        "environment": environment_snapshot(ROOT),
        "qutip": qutip.__version__,
        "grid_tolerance_divisor": 100,
        "probe_tolerance_divisors": [1, 100, 10000],
    }
    write_json(output / "metadata.json", metadata)
    baseline = simulator.final_ground_population(center, times)
    if not np.isclose(baseline, expected, rtol=0, atol=1e-10):
        raise ValueError(f"Saved score mismatch: {baseline} vs {expected}")
    print(f"Reproduced P(g,0) = {baseline:.12f}", flush=True)
    basis = np.eye(center.size)[indices]
    with context.Pool(
        args.workers, initializer=initialize_worker, initargs=(config_tight, times)
    ) as pool:
        candidates = [
            center + sign * h * vector
            for h in steps
            for vector in basis
            for sign in offsets
        ]
        losses = sample(pool, [center, *candidates], "Central differences")
        center_loss = losses[0]
        coordinate_losses = losses[1:].reshape(2, len(indices), 2)
        gradients = central_gradients(coordinate_losses, steps)
        agreement = gradient_agreement(*gradients)
        print(f"Gradient comparison {agreement}", flush=True)
        directions = gradient_plane(gradients[1], args.seed) @ basis
        np.savez(
            output / "gradient.npz",
            center=center,
            steps=steps,
            indices=indices,
            gradients=gradients,
            coordinate_losses=coordinate_losses,
            directions=directions,
            center_loss=center_loss,
        )
        # Rows run along y and columns along x. Reuse the center exactly.
        x, y = np.meshgrid(axis, axis)
        mask = (x != 0) | (y != 0)
        grid = np.full(x.shape, center_loss)
        grid[mask] = sample(
            pool,
            center + np.column_stack((x[mask], y[mask])) @ directions,
            "Loss surface",
        )
        np.savez(output / "grid.npz", axis=axis, loss=grid)
        probe_steps = np.array([args.step, args.step / 2, args.step / 4])
        probes = [
            center + sign * h * directions[0] for h in probe_steps for sign in offsets
        ]
        tight_probes = sample(pool, probes, "Slope check at grid precision")

    checks = []
    for divisor in metadata["probe_tolerance_divisors"]:
        if divisor == 100:
            checks.append(np.r_[center_loss, tight_probes])
            continue
        adjusted = solver_config(config, divisor)
        with context.Pool(
            args.workers, initializer=initialize_worker, initargs=(adjusted, times)
        ) as pool:
            if divisor == 1:
                checks.append(
                    np.r_[1 - baseline, sample(pool, probes, "Saved tolerances")]
                )
            else:
                checks.append(sample(pool, [center, *probes], "Higher precision"))
    checks = np.array(checks)
    slopes = (checks[:, 2::2] - checks[:, 1::2]) / (2 * probe_steps)
    rms = []
    for direction in directions:
        moved = simulator.controls(center + args.radius * direction, times)
        rms.append(
            {
                key: float(
                    np.sqrt(
                        np.mean((getattr(moved, key) - getattr(waveform, key)) ** 2)
                    )
                )
                for key in ("external_phase", "charge_drive")
            }
        )
    best = np.unravel_index(np.argmin(grid), grid.shape)
    report = {
        "elapsed_seconds": perf_counter() - start,
        "objective_evaluations": int(
            coordinate_losses.size + grid.size + checks.size - 1
        ),
        "saved_population": baseline,
        "grid_center_population": float(1 - center_loss),
        "best_grid_population": float(1 - grid[best]),
        "best_grid_xy": [float(x[best]), float(y[best])],
        "gradient_steps": steps.tolist(),
        "gradient_agreement": agreement,
        "probe_steps": probe_steps.tolist(),
        "directional_slopes": slopes.tolist(),
        "probe_center_populations": (1 - checks[:, 0]).tolist(),
        "probe_loss_changes_minus_plus": (checks[:, 1:] - checks[:, :1])
        .reshape(3, 3, 2)
        .tolist(),
        "rms_at_positive_axis_ends": rms,
    }
    write_json(output / "summary.json", report)
    print(
        f"{report['objective_evaluations']} solves in {report['elapsed_seconds']:.1f} s",
        flush=True,
    )


def check_cutoff(output, cutoff, workers):
    """Check the same signed displacement in a second LC basis."""
    metadata = load_json(output / "metadata.json")
    config = solver_config(
        metadata["physics_config"], metadata["grid_tolerance_divisor"]
    )
    config["model_settings"]["cutoff"] = cutoff
    run = Path(metadata["run"])
    with np.load(run / "controls.npz", allow_pickle=False) as saved:
        times = saved["times"]
    with np.load(output / "gradient.npz", allow_pickle=False) as gradient:
        center = gradient["center"]
        direction = gradient["directions"][0]
        h = float(gradient["steps"][1])
    offsets = np.array([-h, 0, h])
    start = perf_counter()
    with mp.get_context("spawn").Pool(
        min(3, workers), initializer=initialize_worker, initargs=(config, times)
    ) as pool:
        loss = sample(pool, center + offsets[:, None] * direction, f"Cutoff {cutoff}")
    result = {
        "cutoff": cutoff,
        "offsets": offsets.tolist(),
        "populations": (1 - loss).tolist(),
        "loss_changes": (loss - loss[1]).tolist(),
        "slope": float((loss[2] - loss[0]) / (2 * h)),
        "solver_options": config["model_settings"]["qutip_opts"],
        "elapsed_seconds": perf_counter() - start,
        "objective_evaluations": len(offsets),
    }
    write_json(output / f"cutoff_{cutoff}.json", result)
    print(f"Cutoff {cutoff} slope {result['slope']:.6g}")


def verify_minimum(output):
    """Evaluate the fitted point directly against the matching precision baselines."""
    from source.analysis.landscape import quadratic_check

    with np.load(output / "grid.npz") as grid:
        fit = quadratic_check(grid["axis"], grid["loss"])
    if not fit or fit["fitted_minimum_xy"] is None:
        print("No interior quadratic minimum to verify.")
        return
    xy = fit["fitted_minimum_xy"]
    metadata = load_json(output / "metadata.json")
    baselines = load_json(output / "summary.json")["probe_center_populations"]
    with np.load(output / "gradient.npz") as data:
        candidate = data["center"] + np.array(xy) @ data["directions"]
    with np.load(Path(metadata["run"]) / "controls.npz") as saved:
        times = saved["times"]
    start = perf_counter()
    results = []
    for divisor, baseline in zip(
        metadata["probe_tolerance_divisors"], baselines, strict=True
    ):
        simulator = FluxoniumResetSimulator(
            solver_config(metadata["physics_config"], divisor)
        )
        score = simulator.final_ground_population(candidate, times)
        results.append(
            {
                "tolerance_divisor": divisor,
                "population": score,
                "center_population": baseline,
                "gain": score - baseline,
            }
        )
        print(
            f"Tolerance divisor {divisor}, change in P(g,0) {score - baseline:+.6g}",
            flush=True,
        )
    write_json(
        output / "minimum_check.json",
        {
            "xy": xy,
            "results": results,
            "objective_evaluations": len(results),
            "elapsed_seconds": perf_counter() - start,
        },
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument(
        "--run", help="Saved run name under CMA-ES or a full run directory"
    )
    mode.add_argument(
        "--replot", type=Path, help="Render a completed scan without solving again"
    )
    parser.add_argument(
        "--block", choices=("flux", "charge"), help="Defaults to charge when active"
    )
    parser.add_argument("--seed", type=int, default=1234)
    parser.add_argument(
        "--points", type=int, default=9, help="Odd number of points per axis"
    )
    parser.add_argument(
        "--radius", type=float, default=0.001, help="Half-width in coefficient space"
    )
    parser.add_argument(
        "--step", type=float, default=0.0002, help="Larger finite-difference step"
    )
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument(
        "--check-cutoff",
        type=int,
        help="Also evaluate center and signed descent probes in a second LC basis",
    )
    parser.add_argument(
        "--verify-minimum",
        action="store_true",
        help="Simulate an interior quadratic minimum at the three solver precisions",
    )
    args = parser.parse_args()
    if args.check_cutoff is not None and (args.check_cutoff < 3 or args.workers < 1):
        parser.error("Use a cutoff of at least 3 and a positive worker count")
    if args.replot:
        output = args.replot
    else:
        if args.points < 3 or args.points % 2 == 0 or args.workers < 1:
            parser.error("Use an odd --points >= 3 and a positive --workers count")
        if not all(np.isfinite(v) and v > 0 for v in (args.radius, args.step)):
            parser.error("Use finite positive values for --radius and --step")
        output = (
            args.output_dir or ROOT / "local_scratch" / f"landscape_{utc_timestamp()}"
        )
        scan(args, output)
    if args.verify_minimum:
        verify_minimum(output)
    if args.check_cutoff is not None:
        check_cutoff(output, args.check_cutoff, args.workers)
    from source.analysis.landscape import plot_landscape

    plot_landscape(output)


if __name__ == "__main__":
    main()
