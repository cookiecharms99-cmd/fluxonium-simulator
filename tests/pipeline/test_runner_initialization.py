"""Regression checks for runner-selected CMA-ES initialization schemes."""

from __future__ import annotations

import json
from types import SimpleNamespace

import numpy as np
import pytest

from main.run_cmaes import (
    DEFAULT_DURATION,
    apply_control_overrides,
    build_parser,
    evaluate_protocol_center,
    fill_initial_weights,
    load_parent_final_sigma,
    load_warm_start_controls,
    select_sigma0,
)
from source.simulator import charge_fourier_basis, sine_basis


class TinySimulator:
    """Only the runner-facing simulator attributes needed for this fast test."""

    n_controls = 6
    n_flux_controls = 4
    idle_phase = np.pi

    def final_ground_population(self, weights, times) -> float:
        return 0.11


class ProjectionSimulator:
    """Small analytic control model for runner-level waveform-transfer tests."""

    idle_phase = np.pi
    physics = {"Omega": 0.213, "n_ef": 0.304437775, "omega_ef": 1.78991881}

    def __init__(self, n_flux: int, n_charge: int, charge_mode: str):
        self.n_flux_controls = n_flux
        self.n_charge_controls = n_charge
        self.n_controls = n_flux + n_charge
        self.control_settings = {"charge": {"mode": charge_mode}}

    def controls(self, weights: np.ndarray, times: np.ndarray):
        flux = np.full_like(times, self.idle_phase)
        if self.n_flux_controls:
            flux += weights[: self.n_flux_controls] @ sine_basis(
                times, self.n_flux_controls
            )

        amplitude = self.physics["Omega"] / self.physics["n_ef"]
        carrier = np.sin(self.physics["omega_ef"] * times)
        if not self.n_charge_controls:
            charge = amplitude * carrier
        else:
            signal = weights[self.n_flux_controls :] @ charge_fourier_basis(
                times, self.n_charge_controls
            )
            mode = self.control_settings["charge"]["mode"]
            if mode == "free_fourier":
                charge = signal
            elif mode == "calibrated_plus_fourier_correction":
                charge = (amplitude + signal) * carrier
            else:
                charge = amplitude * (1.0 + signal) * carrier
        return SimpleNamespace(external_phase=flux, charge_drive=charge)


def write_warm_start_artifact(
    directory,
    *,
    source_flux_count: int,
    source_charge_count: int,
    times: np.ndarray,
    external_phase: np.ndarray,
    charge_drive: np.ndarray,
):
    """Write the minimal self-contained artifact required by a projected start."""
    (directory / "physics_config.json").write_text(
        json.dumps(
            {
                "model_settings": {
                    "controls": {
                        "flux": {"coefficient_count": source_flux_count},
                        "charge": {"coefficient_count": source_charge_count},
                    }
                }
            }
        ),
        encoding="utf-8",
    )
    path = directory / "best_weights.npy"
    np.save(path, np.zeros(source_flux_count + source_charge_count))
    np.savez(
        directory / "controls.npz",
        times=times,
        external_phase=external_phase,
        charge_drive=charge_drive,
    )
    return path


def test_runner_builds_piecewise_projected_center() -> None:
    """Catch API drift between the runner and pulse/basis helper functions."""
    simulator = TinySimulator()
    times = np.linspace(0.0, DEFAULT_DURATION, 501)
    weights = np.zeros(simulator.n_controls)

    fill_initial_weights(
        initialization="piecewise_lstsq",
        seed=1234,
        simulator=simulator,
        times=times,
        initial_weights=weights,
    )

    reconstructed_phase = simulator.idle_phase + weights[: simulator.n_flux_controls] @ sine_basis(
        times, count=simulator.n_flux_controls
    )
    np.testing.assert_allclose(
        reconstructed_phase[[0, -1]], simulator.idle_phase, atol=1e-12
    )
    np.testing.assert_array_equal(weights[simulator.n_flux_controls :], 0.0)


def test_runner_piecewise_center_keeps_joint_charge_weights_zero() -> None:
    """The same flux guess may seed joint control without enabling charge tuning."""
    simulator = TinySimulator()
    weights = np.zeros(simulator.n_controls)

    fill_initial_weights(
        initialization="piecewise_lstsq",
        seed=1234,
        simulator=simulator,
        times=np.linspace(0.0, DEFAULT_DURATION, 11),
        initial_weights=weights,
    )

    assert np.any(weights[: simulator.n_flux_controls] != 0.0)
    np.testing.assert_array_equal(weights[simulator.n_flux_controls :], 0.0)


def test_runner_can_seed_random_flux_without_a_charge_correction() -> None:
    simulator = TinySimulator()
    weights = np.zeros(simulator.n_controls)

    fill_initial_weights(
        initialization="random_flux_zero_charge",
        seed=1234,
        simulator=simulator,
        times=np.linspace(0.0, DEFAULT_DURATION, 11),
        initial_weights=weights,
    )

    assert np.any(weights[: simulator.n_flux_controls] != 0.0)
    np.testing.assert_array_equal(weights[simulator.n_flux_controls :], 0.0)


def test_runner_rejects_wrong_vector_length() -> None:
    with pytest.raises(ValueError, match="Expected 6 initial weights"):
        fill_initial_weights(
            initialization="zero",
            seed=1234,
            simulator=TinySimulator(),
            times=np.linspace(0.0, DEFAULT_DURATION, 11),
            initial_weights=np.zeros(4),
        )


def test_runner_evaluates_the_configured_center() -> None:
    simulator = TinySimulator()
    weights = np.zeros(simulator.n_controls)
    times = np.linspace(0.0, DEFAULT_DURATION, 11)

    assert evaluate_protocol_center(simulator, weights, times) == 0.11


def test_runner_control_flags_create_a_saved_flux_charge_experiment() -> None:
    """Scenario choices belong to the recorded effective config, not new JSON files."""
    physics_config = {
        "model_settings": {
            "controls": {
                "flux": {"coefficient_count": 40, "fixed_default": "idle"},
                "charge": {
                    "coefficient_count": 0,
                    "mode": "calibrated_plus_fourier_correction",
                },
            }
        }
    }
    args = build_parser().parse_args(
        [
            "--flux-count",
            "0",
            "--charge-count",
            "20",
            "--fixed-flux",
            "saved_controls",
            "--saved-flux-controls",
            "parent/controls.npz",
        ]
    )

    apply_control_overrides(physics_config, args)

    assert physics_config["model_settings"]["controls"] == {
        "flux": {
            "coefficient_count": 0,
            "fixed_default": "saved_controls",
            "saved_controls_path": "parent/controls.npz",
        },
        "charge": {
            "coefficient_count": 20,
            "mode": "calibrated_plus_fourier_correction",
        },
    }


def test_runner_rejects_incomplete_fixed_random_flux_flags() -> None:
    physics_config = {
        "model_settings": {
            "controls": {
                "flux": {"coefficient_count": 0, "fixed_default": "idle"},
                "charge": {
                    "coefficient_count": 0,
                    "mode": "calibrated_plus_fourier_correction",
                },
            }
        }
    }
    args = build_parser().parse_args(
        ["--fixed-flux", "random_sine", "--fixed-flux-seed", "7"]
    )

    with pytest.raises(ValueError, match="needs --fixed-flux-harmonic-count"):
        apply_control_overrides(physics_config, args)


def test_parent_final_sigma_prefers_recorded_metadata(tmp_path) -> None:
    warm_start_path = tmp_path / "best_weights.npy"
    np.save(warm_start_path, np.zeros(4))
    (tmp_path / "metadata.json").write_text('{"final_sigma": 0.0125}')

    sigma0, source = load_parent_final_sigma(warm_start_path)

    assert sigma0 == 0.0125
    assert source.name == "metadata.json"


def test_parent_final_sigma_falls_back_to_old_history(tmp_path) -> None:
    warm_start_path = tmp_path / "best_weights.npy"
    np.save(warm_start_path, np.zeros(4))
    (tmp_path / "history.csv").write_text(
        "generation,sigma\n1,0.1\n2,0.003\n", encoding="utf-8"
    )

    sigma0, source = load_parent_final_sigma(warm_start_path)

    assert sigma0 == 0.003
    assert source.name == "history.csv"


def test_sigma0_modes_are_explicit_and_recordable(tmp_path) -> None:
    parent_weights = tmp_path / "best_weights.npy"
    np.save(parent_weights, np.zeros(4))
    (tmp_path / "summary.json").write_text('{"final_sigma": 0.004}')

    sqrt_sigma, sqrt_source = select_sigma0(
        "sqrt_loss",
        initial_fidelity=0.995,
        fixed_sigma0=None,
        warm_start_path=None,
    )
    fixed_sigma, fixed_source = select_sigma0(
        "fixed",
        initial_fidelity=0.995,
        fixed_sigma0=0.005,
        warm_start_path=None,
    )
    parent_sigma, parent_source = select_sigma0(
        "parent_final",
        initial_fidelity=0.995,
        fixed_sigma0=None,
        warm_start_path=parent_weights,
    )

    assert sqrt_sigma == pytest.approx(0.03)
    assert sqrt_source == "sqrt_loss(initial_center_population)"
    assert fixed_sigma == 0.005
    assert fixed_source == "explicit --sigma0"
    assert parent_sigma == 0.004
    assert "summary.json" in parent_source


def test_runner_warm_start_projects_flux_across_basis_sizes(tmp_path) -> None:
    source_times = np.linspace(0.0, 150.0, 1001)
    source_flux_weights = np.array([0.2, -0.1])
    external_phase = np.pi + source_flux_weights @ sine_basis(source_times, 2)
    simulator = ProjectionSimulator(4, 0, "calibrated_plus_fourier_correction")
    target_times = np.linspace(0.0, 150.0, 501)
    calibrated_charge = simulator.controls(np.zeros(simulator.n_controls), target_times).charge_drive
    source_path = write_warm_start_artifact(
        tmp_path,
        source_flux_count=2,
        source_charge_count=0,
        times=source_times,
        external_phase=external_phase,
        charge_drive=simulator.controls(
            np.zeros(simulator.n_controls), source_times
        ).charge_drive,
    )
    child_weights = np.zeros(simulator.n_controls)

    transfer = fill_initial_weights(
        initialization="warm_start",
        seed=1234,
        simulator=simulator,
        times=target_times,
        initial_weights=child_weights,
        warm_start_path=source_path,
    )

    assert transfer == "same_duration_waveform_projection"
    np.testing.assert_allclose(
        simulator.controls(child_weights, target_times).external_phase,
        np.pi + source_flux_weights @ sine_basis(target_times, 2),
        atol=2e-5,
    )
    np.testing.assert_allclose(
        simulator.controls(child_weights, target_times).charge_drive,
        calibrated_charge,
    )


@pytest.mark.parametrize(
    "charge_mode",
    (
        "free_fourier",
        "calibrated_plus_fourier_correction",
        "calibrated_times_one_plus_fourier_correction",
    ),
)
def test_runner_warm_start_projects_physical_charge_drive(charge_mode, tmp_path) -> None:
    simulator = ProjectionSimulator(0, 3, charge_mode)
    source_times = np.linspace(0.0, 150.0, 1001)
    target_times = np.linspace(0.0, 150.0, 501)
    known_weights = np.array([0.2, -0.1, 0.05])
    source_drive = simulator.controls(known_weights, source_times).charge_drive
    source_path = write_warm_start_artifact(
        tmp_path,
        source_flux_count=0,
        source_charge_count=1,
        times=source_times,
        external_phase=np.full_like(source_times, np.pi),
        charge_drive=source_drive,
    )
    child_weights = np.zeros(simulator.n_controls)

    fill_initial_weights(
        initialization="warm_start",
        seed=1234,
        simulator=simulator,
        times=target_times,
        initial_weights=child_weights,
        warm_start_path=source_path,
    )

    expected_drive = simulator.controls(known_weights, target_times).charge_drive
    np.testing.assert_allclose(
        simulator.controls(child_weights, target_times).charge_drive,
        expected_drive,
        atol=2e-5,
    )


def test_runner_warm_start_rejects_missing_or_incomplete_artifact(tmp_path) -> None:
    simulator = TinySimulator()
    common_arguments = {
        "initialization": "warm_start",
        "seed": 1234,
        "simulator": simulator,
        "times": np.linspace(0.0, DEFAULT_DURATION, 11),
        "initial_weights": np.zeros(simulator.n_controls),
    }

    with pytest.raises(ValueError, match="--warm-start is required"):
        fill_initial_weights(**common_arguments)

    incomplete_path = tmp_path / "wrong_size.npy"
    np.save(incomplete_path, np.zeros(simulator.n_controls - 1))
    with pytest.raises(FileNotFoundError, match="physics_config.json"):
        fill_initial_weights(**common_arguments, warm_start_path=incomplete_path)


def test_runner_warm_start_accepts_legacy_metadata_counts(tmp_path) -> None:
    times = np.linspace(0.0, DEFAULT_DURATION, 21)
    weights = np.array([0.2, -0.1, 0.05])
    weights_path = tmp_path / "best_weights.npy"
    np.save(weights_path, weights)
    (tmp_path / "metadata.json").write_text(
        json.dumps({"physics_config": {"model_settings": {"n_flux": 3, "n_charge": 0}}}),
        encoding="utf-8",
    )
    np.savez(
        tmp_path / "controls.npz",
        times=times,
        external_phase=np.full_like(times, np.pi),
        charge_drive=np.zeros_like(times),
    )

    loaded_times, loaded_flux, loaded_charge = load_warm_start_controls(weights_path)
    np.testing.assert_allclose(loaded_times, times)
    np.testing.assert_allclose(loaded_flux, np.pi)
    np.testing.assert_allclose(loaded_charge, 0.0)


def test_cmaes_validates_and_accepts_coordinate_scales() -> None:
    from source.optimization.cmaes import run_cmaes

    class QuadraticSimulator:
        n_controls = 3

        @staticmethod
        def final_ground_population(weights, times):
            return float(1.0 - np.sum(np.asarray(weights) ** 2))

    sim = QuadraticSimulator()
    times = np.linspace(0.0, 1.0, 5)
    with pytest.raises(ValueError, match="coordinate_scales"):
        run_cmaes(
            sim,
            {},
            times,
            generations=1,
            population_size=4,
            sigma0=0.1,
            seed=1,
            coordinate_scales=[1.0, 0.0, 1.0],
        )

    result = run_cmaes(
        sim,
        {},
        times,
        generations=1,
        population_size=4,
        sigma0=0.1,
        seed=1,
        initial_weights=np.zeros(3),
        coordinate_scales=[0.25, 0.25, 1.0],
    )
    assert np.isfinite(result.best_reward)
