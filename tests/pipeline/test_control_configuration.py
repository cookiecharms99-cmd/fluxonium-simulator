"""Checks for configuration parsing, cache reuse, and seeded controls."""

import json
import copy
from pathlib import Path

import numpy as np
import pytest

from source.simulator import FluxoniumResetSimulator

duration = 20.0

project_root = Path(__file__).resolve().parents[2]
params_path = project_root / "config" / "device_calibrated.json"

with open(params_path, "r") as file:
    params = json.load(file)
# Use joint controls to exercise the time-dependent envelope cache.
params["model_settings"]["controls"]["flux"]["coefficient_count"] = 20
params["model_settings"]["controls"]["charge"]["coefficient_count"] = 20
simulator = FluxoniumResetSimulator(params)


def test_runnable_configs_use_explicit_control_blocks() -> None:
    """A new input may not silently fall back to the retired flat schema."""
    for name in (
        "device_calibrated.json",
    ):
        with (project_root / "config" / name).open(encoding="utf-8") as file:
            settings = json.load(file)["model_settings"]
        assert set(settings["controls"]) == {"flux", "charge"}
        assert "n_flux" not in settings
        assert "n_charge" not in settings


def test_simulator_rejects_the_retired_flat_control_schema() -> None:
    legacy_params = copy.deepcopy(params)
    legacy_params["model_settings"].pop("controls")
    legacy_params["model_settings"]["n_flux"] = 40
    legacy_params["model_settings"]["n_charge"] = 0

    with pytest.raises(ValueError, match="model_settings.controls"):
        FluxoniumResetSimulator(legacy_params)


def test_basis_cache_refreshes_for_a_new_duration() -> None:
    """A single simulator may safely be reused during duration continuation."""
    weights = np.zeros(simulator.n_controls)
    weights[simulator.n_flux_controls] = 1.0

    simulator.controls(
        weights,
        np.linspace(0.0, 20.0, params["model_settings"]["num_t_steps"]),
    )
    short_times = np.linspace(0.0, 10.0, params["model_settings"]["num_t_steps"])
    short_controls = simulator.controls(weights, short_times)

    expected_drive = (
        params["physics"]["Omega"] / params["physics"]["n_ef"] + 1.0
    ) * np.sin(float(params["physics"]["omega_ef"]) * short_times)
    np.testing.assert_allclose(short_controls.charge_drive, expected_drive)


def test_simulator_rejects_an_unknown_charge_mode() -> None:
    invalid_params = copy.deepcopy(params)
    invalid_params["model_settings"]["controls"]["charge"]["mode"] = "mystery"

    with pytest.raises(ValueError, match="Unsupported charge-control mode"):
        FluxoniumResetSimulator(invalid_params)


def test_random_sine_fixed_flux_is_seeded_and_deterministic() -> None:
    random_flux_params = copy.deepcopy(params)
    random_flux_params["model_settings"]["controls"]["flux"] = {
        "coefficient_count": 0,
        "fixed_default": "random_sine",
        "fixed_harmonic_count": 4,
        "random_seed": 1234,
        "random_scale": 0.1,
    }
    random_flux_params["model_settings"]["controls"]["charge"]["coefficient_count"] = 0
    random_flux_simulator = FluxoniumResetSimulator(random_flux_params)
    times = np.linspace(0.0, duration, 101)

    first = random_flux_simulator.controls(np.empty(0), times).external_phase
    second = random_flux_simulator.controls(np.empty(0), times).external_phase

    np.testing.assert_allclose(first, second)
    np.testing.assert_allclose(first[[0, -1]], random_flux_simulator.idle_phase)
    assert not np.allclose(first, random_flux_simulator.idle_phase)
