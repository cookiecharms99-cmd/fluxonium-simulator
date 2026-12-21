"""Checks for independent flux and full-Fourier charge-control bases."""

import json
import copy
from pathlib import Path

import numpy as np
import pytest

from source.simulator import FluxoniumResetSimulator, charge_fourier_basis

duration = 20.0

project_root = Path(__file__).resolve().parents[2]
params_path = project_root / "config" / "device_calibrated.json"

with open(params_path, "r") as file:
    params = json.load(file)
# The active JSON is the fixed-charge reference. These waveform tests need a
# small joint-control fixture, derived in memory so it is not another config.
params["model_settings"]["controls"]["flux"]["coefficient_count"] = 20
params["model_settings"]["controls"]["charge"]["coefficient_count"] = 20
simulator = FluxoniumResetSimulator(params)


def test_first_charge_coefficient_is_the_unconstrained_constant_envelope() -> None:
    time_arr = np.linspace(0.0, duration, params["model_settings"]["num_t_steps"])
    test_weights = np.zeros(simulator.n_controls)
    test_weights[simulator.n_flux_controls] = 1
    # x =  [00000...100000...]
    controls = simulator.controls(test_weights, time_arr)

    flux_pulse = controls.external_phase
    expected_pulse = simulator.idle_phase * np.ones_like(time_arr)
    np.testing.assert_allclose(flux_pulse, expected_pulse)
    drive = controls.charge_drive
    expected_drive = (
        params["physics"]["Omega"] / params["physics"]["n_ef"] + 1.0
    ) * np.sin(float(params["physics"]["omega_ef"]) * time_arr)
    np.testing.assert_allclose(drive, expected_drive)

    # Flux returns to its idle phase, while charge has no matching constraint.
    np.testing.assert_allclose(
        controls.external_phase[[0, -1]],
        simulator.idle_phase,
        rtol=0.0,
        atol=1e-12,
    )
    assert controls.charge_drive[-1] != pytest.approx(0.0)


def test_charge_fourier_basis_alternates_sine_and_cosine() -> None:
    time_arr = np.linspace(0.0, duration, 101)
    basis = charge_fourier_basis(time_arr, count=5)

    np.testing.assert_allclose(basis[0], 1.0)
    np.testing.assert_allclose(basis[1], np.sin(2.0 * np.pi * time_arr / duration))
    np.testing.assert_allclose(basis[2], np.cos(2.0 * np.pi * time_arr / duration))
    np.testing.assert_allclose(basis[3], np.sin(4.0 * np.pi * time_arr / duration))
    np.testing.assert_allclose(basis[4], np.cos(4.0 * np.pi * time_arr / duration))


def test_config_can_select_charge_only_controls_with_idle_flux() -> None:
    """A zero-size flux block means a declared fixed flux waveform, not an error."""
    charge_only_params = copy.deepcopy(params)
    charge_only_params["model_settings"]["controls"]["flux"]["coefficient_count"] = 0
    charge_only_params["model_settings"]["controls"]["charge"]["coefficient_count"] = 2
    charge_only_simulator = FluxoniumResetSimulator(charge_only_params)
    times = np.linspace(0.0, duration, 101)

    controls = charge_only_simulator.controls(np.array([0.3, -0.1]), times)
    expected_envelope = (
        params["physics"]["Omega"] / params["physics"]["n_ef"]
        + 0.3
        - 0.1 * np.sin(2.0 * np.pi * times / duration)
    )
    np.testing.assert_allclose(controls.external_phase, charge_only_simulator.idle_phase)
    np.testing.assert_allclose(
        controls.charge_drive,
        expected_envelope * np.sin(params["physics"]["omega_ef"] * times),
    )


@pytest.mark.parametrize(
    "charge_mode",
    (
        "free_fourier",
        "calibrated_plus_fourier_correction",
        "calibrated_times_one_plus_fourier_correction",
    ),
)
def test_zero_size_charge_block_keeps_the_calibrated_reference_drive(
    charge_mode: str,
) -> None:
    """Fixed-charge runs retain the professor's calibrated carrier in every mode."""
    fixed_charge_params = copy.deepcopy(params)
    fixed_charge_params["model_settings"]["controls"]["flux"]["coefficient_count"] = 0
    fixed_charge_params["model_settings"]["controls"]["charge"] = {
        "coefficient_count": 0,
        "mode": charge_mode,
    }
    fixed_charge_simulator = FluxoniumResetSimulator(fixed_charge_params)
    times = np.linspace(0.0, duration, 101)

    controls = fixed_charge_simulator.controls(np.empty(0), times)
    calibrated_drive = (
        params["physics"]["Omega"] / params["physics"]["n_ef"]
    ) * np.sin(params["physics"]["omega_ef"] * times)
    np.testing.assert_allclose(controls.charge_drive, calibrated_drive)


def test_free_fourier_charge_mode_directly_represents_the_physical_drive() -> None:
    free_params = copy.deepcopy(params)
    free_params["model_settings"]["controls"]["flux"]["coefficient_count"] = 0
    free_params["model_settings"]["controls"]["charge"] = {
        "coefficient_count": 2,
        "mode": "free_fourier",
    }
    free_simulator = FluxoniumResetSimulator(free_params)
    times = np.linspace(0.0, duration, 101)

    controls = free_simulator.controls(np.array([0.3, -0.1]), times)
    expected_drive = 0.3 - 0.1 * np.sin(2.0 * np.pi * times / duration)
    np.testing.assert_allclose(controls.charge_drive, expected_drive)


def test_multiplicative_charge_mode_modulates_the_calibrated_envelope() -> None:
    multiplicative_params = copy.deepcopy(params)
    multiplicative_params["model_settings"]["controls"]["flux"]["coefficient_count"] = 0
    multiplicative_params["model_settings"]["controls"]["charge"] = {
        "coefficient_count": 2,
        "mode": "calibrated_times_one_plus_fourier_correction",
    }
    multiplicative_simulator = FluxoniumResetSimulator(multiplicative_params)
    times = np.linspace(0.0, duration, 101)

    controls = multiplicative_simulator.controls(np.array([0.3, -0.1]), times)
    modulation = 0.3 - 0.1 * np.sin(2.0 * np.pi * times / duration)
    expected_drive = (
        params["physics"]["Omega"]
        / params["physics"]["n_ef"]
        * (1.0 + modulation)
        * np.sin(params["physics"]["omega_ef"] * times)
    )
    np.testing.assert_allclose(controls.charge_drive, expected_drive)
