"""Profile one saved solve or the actual CMA-ES runner, including checkpoints."""

from __future__ import annotations

import argparse
import cProfile
import csv
import json
import os
import pstats
import sys
from importlib.metadata import version
from pathlib import Path
from profile import Profile as ThreadProfile
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# Load the runner's numerical thread defaults before importing NumPy.
from main import run_cmaes  # isort: skip
import numpy as np

from main.benchmark_simulator import resolve_run_directory
from source.run_artifacts import environment_snapshot, utc_timestamp, write_json
from source.simulator import FluxoniumResetSimulator

# Inclusive times overlap. For example, integration is inside mesolve, which
# is inside the objective. Only report functions present in this profile.
STAGES = {
    ("source/simulator.py", "__init__"): "simulator_setup",
    ("source/simulator.py", "controls"): "controls",
    ("source/simulator.py", "hamiltonian"): "hamiltonian_list",
    ("source/simulator.py", "final_ground_population"): "objective",
    ("qutip/solver/mesolve.py", "mesolve"): "mesolve",
    ("qutip/solver/solver_base.py", "run"): "solver_run",
    ("qutip/solver/integrator/integrator.py", "run"): "integration",
    ("qutip/solver/integrator/scipy_integrator.py", "_mul_np_vec"): "scipy_rhs",
    ("main/run_cmaes.py", "evaluate_protocol_center"): "initial_center",
    ("source/optimization/cmaes.py", "run_generations"): "generations",
    ("cma/evolution_strategy.py", "ask"): "ask",
    ("source/optimization/cmaes.py", "evaluate_serial"): "serial_population",
    ("multiprocessing/pool.py", "map"): "pool_map_including_wait",
    ("cma/evolution_strategy.py", "tell"): "tell",
    ("main/run_cmaes.py", "save_checkpoint"): "checkpoint",
}


def stage_times(stats: pstats.Stats) -> dict:
    stages = {}
    for (file, _, name), (_, calls, own, cumulative, _) in stats.stats.items():
        for (suffix, function), label in STAGES.items():
            if name == function and Path(file).as_posix().endswith(suffix):
                stages[label] = {
                    "calls": calls,
                    "self_seconds": own,
                    "seconds": cumulative,
                }
    return stages


def profile(operation, output: Path, *, parallel=False) -> tuple[object, dict]:
    # Python 3.12 cProfile can mix the stacks of pool management threads,
    # attributing worker waits to unrelated functions. Restrict parallel
    # profiles to the calling thread and retain wall time while it waits.
    profiler = ThreadProfile(timer=perf_counter) if parallel else cProfile.Profile()
    start = perf_counter()
    result = profiler.runcall(operation)
    elapsed = perf_counter() - start
    profiler.dump_stats(str(output / "calls.prof"))
    with (output / "functions.txt").open("w") as stream:
        stats = pstats.Stats(profiler, stream=stream)
        stages = stage_times(stats)
        for order in ("cumulative", "time"):
            stats.sort_stats(order).print_stats(40)
    return result, {
        "profiled_seconds": elapsed,
        "inclusive_stages": stages,
        "profiler": type(profiler).__module__,
    }


def profile_solve(run: Path, output: Path) -> dict:
    metadata = json.loads((run / "metadata.json").read_text())
    config = metadata["physics_config"]
    weights = np.load(run / "best_weights.npy", allow_pickle=False)
    with np.load(run / "controls.npz", allow_pickle=False) as controls:
        times = controls["times"]

    def solve():
        simulator = FluxoniumResetSimulator(config)
        return simulator.final_ground_population(weights, times)

    start = perf_counter()
    baseline = solve()
    elapsed = perf_counter() - start
    score, report = profile(solve, output)
    if not np.isfinite(score) or not np.isclose(
        score, baseline, rtol=1e-10, atol=1e-12
    ):
        raise RuntimeError(
            f"Profiled P(g,0) {score} disagrees with baseline {baseline}"
        )
    return dict(
        report,
        run=str(run),
        source_seed=metadata["run_parameters"].get("seed"),
        physics_config=config,
        duration_ns=float(times[-1] - times[0]),
        time_samples=len(times),
        objective_evaluations=2,
        baseline_seconds=elapsed,
        baseline_population=baseline,
        profiled_population=score,
    )


def profile_loop(argv: list[str], output: Path, workers: int) -> dict:
    # Keep runner outputs separate from ordinary scientific campaigns.
    run = output / "campaign"
    options = [*argv, "--out-dir", str(run)]
    _, report = profile(lambda: run_cmaes.main(options), output, parallel=workers > 1)
    metadata = json.loads((run / "metadata.json").read_text())
    summary = json.loads((run / "summary.json").read_text())
    # History timestamps are taken immediately before checkpoint writes.
    # Each interval after the first includes the previous checkpoint.
    with (run / "history.csv").open(newline="") as stream:
        boundaries = [float(row["elapsed_seconds"]) for row in csv.DictReader(stream)]
    return dict(
        report,
        run=str(run),
        generation_intervals_seconds=np.diff([0, *boundaries]).tolist(),
        profile_scope="parent_main_thread" if workers > 1 else "serial",
        summary=summary,
        run_parameters=metadata["run_parameters"],
        physics_config=metadata["physics_config"],
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir", type=Path, help="New directory for this profile"
    )
    modes = parser.add_subparsers(dest="mode", required=True)
    modes.add_parser("solve", help="Fresh baseline and profiled replay").add_argument(
        "run"
    )
    loop = modes.add_parser("loop", help="Pass runner flags after --")
    loop.add_argument("options", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    output = (
        args.output_dir
        or ROOT / "local_scratch" / f"profile_{args.mode}_{utc_timestamp()}"
    )
    output = output.resolve()
    if args.mode == "loop":
        options = args.options[1:] if args.options[:1] == ["--"] else args.options
        runner = run_cmaes.build_parser().parse_args(options)
        if runner.out_dir is not None:
            parser.error("Use --output-dir before loop. The campaign goes inside it.")
        if runner.workers > 1:
            print(
                "Parent profile only. Pool.map includes worker execution and waiting."
            )
    output.mkdir(parents=True, exist_ok=False)
    if args.mode == "solve":
        report = profile_solve(resolve_run_directory(args.run), output)
    else:
        report = profile_loop(options, output, runner.workers)
    report.update(
        mode=args.mode,
        environment=environment_snapshot(ROOT),
        versions={
            name: version(name)
            for name in ("numpy", "scipy", "qutip", "cma", "scqubits")
        },
        threads={
            name: os.getenv(name)
            for name in (
                "OMP_NUM_THREADS",
                "OPENBLAS_NUM_THREADS",
                "MKL_NUM_THREADS",
                "NUMEXPR_NUM_THREADS",
            )
        },
    )
    write_json(output / "profile.json", report)
    total = report["profiled_seconds"]
    print(f"Profiled wall time {total:.4f} s. Inclusive stages overlap.")
    for label, row in sorted(
        report["inclusive_stages"].items(), key=lambda x: -x[1]["seconds"]
    ):
        print(
            f"{label:26} {row['calls']:7} calls {row['seconds']:10.5f} s {row['seconds'] / total:7.2%}"
        )
    print(f"Saved profile to {output}")


if __name__ == "__main__":
    main()
