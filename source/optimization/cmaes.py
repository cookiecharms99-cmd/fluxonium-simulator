"""Reusable CMA-ES and multiprocessing mechanics.

This module knows how to evaluate pulse coefficients and update CMA-ES. It
does not load configuration files, choose experiment paths, or save outputs;
those responsibilities belong to the experiment runner.
"""

from __future__ import annotations

import multiprocessing as mp
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from time import perf_counter

import cma
import numpy as np

from source.simulator import FluxoniumResetSimulator

WORKER_SIMULATOR: FluxoniumResetSimulator | None = None
WORKER_TIMES: np.ndarray | None = None


@dataclass(frozen=True)
class CMAESResult:
    """The information needed to inspect and reproduce one CMA-ES campaign."""

    best_reward: float
    best_weights: np.ndarray
    initial_weights: np.ndarray
    history: list[dict[str, float | int]]
    evaluation_count: int
    final_sigma: float
    completed: bool
    stop_reason: str


@dataclass(frozen=True)
class CMAESProgress:
    """Best-so-far state after one fully completed generation."""

    best_reward: float
    best_weights: np.ndarray
    history: list[dict[str, float | int]]
    evaluation_count: int
    sigma: float


GenerationCallback = Callable[[CMAESProgress], None]
StopRequested = Callable[[], bool]


def evaluate_candidate(
    simulator: FluxoniumResetSimulator,
    candidate: np.ndarray,
    times: np.ndarray,
) -> float:
    """Evaluate one candidate under the simulator's configured controls."""
    return simulator.final_ground_population(weights=candidate, times=times)


def initialize_worker(physics_config: dict, times: np.ndarray) -> None:
    """Construct one private simulator inside each worker process."""
    global WORKER_SIMULATOR, WORKER_TIMES
    WORKER_SIMULATOR = FluxoniumResetSimulator(physics_config)
    WORKER_TIMES = times


def evaluate_worker(candidate: np.ndarray) -> float:
    """Evaluate one candidate using this worker's cached simulator."""
    if WORKER_SIMULATOR is None or WORKER_TIMES is None:
        raise RuntimeError("Worker physics was not initialized.")
    return evaluate_candidate(
        WORKER_SIMULATOR,
        candidate,
        WORKER_TIMES,
    )


def evaluate_serial(
    simulator: FluxoniumResetSimulator,
    candidates: Sequence[np.ndarray],
    times: np.ndarray,
) -> np.ndarray:
    """Evaluate one candidate population in the current process."""
    return np.asarray(
        [evaluate_candidate(simulator, candidate, times) for candidate in candidates],
        dtype=float,
    )


def evaluate_parallel(
    physics_config: dict,
    candidates: Sequence[np.ndarray],
    times: np.ndarray,
    *,
    workers: int,
) -> np.ndarray:
    """Evaluate one population using worker-local simulator instances."""
    if workers <= 0:
        raise ValueError("workers must be positive.")

    context = mp.get_context("spawn")
    with context.Pool(
        processes=workers,
        initializer=initialize_worker,
        initargs=(physics_config, times),
    ) as pool:
        return np.asarray(pool.map(evaluate_worker, candidates), dtype=float)


def run_generations(
    strategy,
    evaluate,
    *,
    generations: int,
    initial_best_reward: float | None = None,
    initial_best_weights: np.ndarray | None = None,
    initial_evaluation_count: int = 0,
    on_generation: GenerationCallback | None = None,
    should_stop: StopRequested | None = None,
) -> tuple[float, np.ndarray, list[dict[str, float | int]], bool]:
    """Run the shared ask/evaluate/tell loop with a supplied evaluator.

    An already-evaluated initial center may seed the best-so-far record. It is
    deliberately not passed to ``strategy.tell``: CMA-ES adapts from sampled
    populations, while saved artifacts must never discard a stronger center.
    """
    if (initial_best_reward is None) != (initial_best_weights is None):
        raise ValueError(
            "initial_best_reward and initial_best_weights must be provided together."
        )
    if initial_evaluation_count < 0:
        raise ValueError("initial_evaluation_count cannot be negative.")

    best_reward = -np.inf
    best_weights: np.ndarray | None = None
    if initial_best_reward is not None:
        if not np.isfinite(initial_best_reward):
            raise ValueError("initial_best_reward must be finite.")
        best_reward = float(initial_best_reward)
        best_weights = np.asarray(initial_best_weights, dtype=float).copy()
    history: list[dict[str, float | int]] = []
    start = perf_counter()

    for generation in range(generations):
        candidates = strategy.ask()
        rewards = np.asarray(evaluate(candidates), dtype=float)
        if rewards.shape != (len(candidates),):
            raise ValueError("Evaluator returned one reward per candidate incorrectly.")
        if not np.all(np.isfinite(rewards)):
            raise ValueError("A candidate evaluation returned a non-finite reward.")

        # pycma minimizes, while the reset objective maximizes P(g, 0).
        strategy.tell(candidates, (1.0 - rewards).tolist())

        generation_best_index = int(np.argmax(rewards))
        generation_best = float(rewards[generation_best_index])
        if generation_best > best_reward:
            best_reward = generation_best
            best_weights = np.asarray(
                candidates[generation_best_index], dtype=float
            ).copy()

        history.append(
            {
                "generation": generation + 1,
                "best_reward_ever": best_reward,
                "best_reward_generation": generation_best,
                "mean_reward": float(np.mean(rewards)),
                "std_reward": float(np.std(rewards)),
                "sigma": float(strategy.sigma),
                "population_size": len(candidates),
                "evaluation_count": initial_evaluation_count
                + (generation + 1) * len(candidates),
                "elapsed_seconds": perf_counter() - start,
            }
        )

        if on_generation is not None:
            on_generation(
                CMAESProgress(
                    best_reward=best_reward,
                    best_weights=best_weights,
                    history=history.copy(),
                    evaluation_count=initial_evaluation_count
                    + (generation + 1) * len(candidates),
                    sigma=float(strategy.sigma),
                )
            )

        print(
            f"Generation {generation + 1:02d} | "
            f"best ever={best_reward:.6f} | "
            f"best generation={generation_best:.6f} | "
            f"mean={np.mean(rewards):.6f} | "
            f"sigma={strategy.sigma:.4f}"
        )

        if should_stop is not None and should_stop():
            print("Stopping after the completed generation; checkpoint is saved.")
            break

    if best_weights is None:
        raise RuntimeError("CMA-ES completed without evaluating a candidate.")
    return best_reward, best_weights, history, len(history) == generations


def run_cmaes(
    simulator: FluxoniumResetSimulator,
    physics_config: dict,
    times: np.ndarray,
    *,
    generations: int,
    population_size: int,
    sigma0: float,
    seed: int,
    workers: int = 1,
    initial_weights: np.ndarray | None = None,
    initial_reward: float | None = None,
    coordinate_scales: Sequence[float] | None = None,
    on_generation: GenerationCallback | None = None,
    should_stop: StopRequested | None = None,
) -> CMAESResult:
    """Run a minimal serial or multiprocessing CMA-ES campaign.

    Supplying ``initial_weights`` permits fair serial/parallel comparisons.
    Otherwise the initial center is generated reproducibly from ``seed``. Its
    evaluated reward seeds the saved best-so-far record, but not CMA-ES's
    population update.
    """
    if generations <= 0:
        raise ValueError("generations must be positive.")
    if population_size <= 0:
        raise ValueError("population_size must be positive.")
    if workers <= 0:
        raise ValueError("workers must be positive.")
    if initial_weights is None:
        rng = np.random.default_rng(seed)
        initial_weights = rng.normal(0.0, 0.1, size=simulator.n_controls)
    else:
        initial_weights = np.asarray(initial_weights, dtype=float).copy()

    if initial_weights.shape != (simulator.n_controls,):
        raise ValueError(
            f"Expected {simulator.n_controls} initial weights, got "
            f"{initial_weights.shape}."
        )

    if initial_reward is None:
        initial_reward = evaluate_candidate(simulator, initial_weights, times)
    if not np.isfinite(initial_reward):
        raise ValueError("initial_reward must be finite.")

    cma_options: dict[str, object] = {
        "popsize": population_size,
        "seed": seed,
        "verbose": -9,
    }
    if coordinate_scales is not None:
        scales = np.asarray(coordinate_scales, dtype=float)
        if scales.shape != (simulator.n_controls,):
            raise ValueError(
                f"Expected {simulator.n_controls} coordinate scales, got {scales.shape}."
            )
        if not np.all(np.isfinite(scales)) or np.any(scales <= 0.0):
            raise ValueError("coordinate_scales must be finite and positive.")
        cma_options["CMA_stds"] = scales.tolist()

    strategy = cma.CMAEvolutionStrategy(
        initial_weights,
        sigma0,
        cma_options,
    )

    if workers == 1:
        best_reward, best_weights, history, completed = run_generations(
            strategy,
            lambda candidates: evaluate_serial(simulator, candidates, times),
            generations=generations,
            initial_best_reward=initial_reward,
            initial_best_weights=initial_weights,
            initial_evaluation_count=1,
            on_generation=on_generation,
            should_stop=should_stop,
        )
    else:
        # Keep one pool alive for the whole campaign. Recreating it each generation
        # would repeatedly rebuild every worker's simulator.
        context = mp.get_context("spawn")
        with context.Pool(
            processes=workers,
            initializer=initialize_worker,
            initargs=(physics_config, times),
        ) as pool:
            best_reward, best_weights, history, completed = run_generations(
                strategy,
                lambda candidates: pool.map(evaluate_worker, candidates),
                generations=generations,
                initial_best_reward=initial_reward,
                initial_best_weights=initial_weights,
                initial_evaluation_count=1,
                on_generation=on_generation,
                should_stop=should_stop,
            )

    return CMAESResult(
        best_reward=best_reward,
        best_weights=best_weights,
        initial_weights=initial_weights,
        history=history,
        evaluation_count=1 + len(history) * population_size,
        final_sigma=float(history[-1]["sigma"]),
        completed=completed,
        stop_reason=(
            "requested_generation_count_reached"
            if completed
            else "termination_requested_after_completed_generation"
        ),
    )
