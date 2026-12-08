"""Checks for physically meaningful and numerically sound pulse initialization."""

import numpy as np

from source.control_initialization import (
    lst_sq_projection_charge_drive,
    lst_sq_projection_flux,
    piecewise_pulse_init,
    resample_protocol_waveform,
)
from source.simulator import charge_fourier_basis, sine_basis


def test_legacy_piecewise_pulse_has_expected_150_ns_schedule() -> None:
    """The professor-inspired pulse ramps, holds at quarter flux, then returns."""
    times = np.array([0.0, 5.0, 10.0, 50.0, 110.0, 130.0, 150.0])

    pulse = piecewise_pulse_init(times)

    np.testing.assert_allclose(
        pulse,
        [np.pi, 3 * np.pi / 4, np.pi / 2, np.pi / 2, np.pi / 2, 3 * np.pi / 4, np.pi],
        atol=1e-12,
    )


def test_least_squares_projection_recovers_known_sine_weights() -> None:
    """Projection exactly recovers a target phase already in the chosen basis."""
    times = np.linspace(0.0, 150.0, 501)
    basis = sine_basis(times, count=4)
    known_weights = np.array([0.2, -0.1, 0.05, 0.03])
    target_external_phase = np.pi + known_weights @ basis

    recovered_weights = lst_sq_projection_flux(target_external_phase, basis)

    np.testing.assert_allclose(recovered_weights, known_weights, atol=1e-12)


def test_normalized_time_resampling_preserves_protocol_progress() -> None:
    source_times = np.linspace(0.0, 150.0, 101)
    source_waveform = np.sin(np.pi * source_times / source_times[-1])
    target_times = np.linspace(0.0, 120.0, 301)

    resampled = resample_protocol_waveform(
        source_times, source_waveform, target_times
    )

    np.testing.assert_allclose(
        resampled,
        np.sin(np.pi * target_times / target_times[-1]),
        atol=2e-3,
    )


def test_charge_projection_recovers_a_known_multiplicative_drive() -> None:
    times = np.linspace(0.0, 150.0, 501)
    basis = charge_fourier_basis(times, count=3)
    carrier = np.sin(1.78991881 * times)
    amplitude = 0.213 / 0.304437775
    known_weights = np.array([0.2, -0.1, 0.05])
    drive = amplitude * (1.0 + known_weights @ basis) * carrier

    recovered = lst_sq_projection_charge_drive(
        drive,
        basis,
        carrier,
        amplitude,
        "calibrated_times_one_plus_fourier_correction",
    )

    np.testing.assert_allclose(recovered, known_weights, atol=1e-12)
