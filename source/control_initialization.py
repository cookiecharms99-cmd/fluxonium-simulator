"""
Here we manage the initialization of control vectors for starting.
For now, only a fresh start. Perhaps a more artifact-y util handles 'warm starts'.
"""

from pathlib import Path

import numpy as np


def piecewise_pulse_init(
    times: np.ndarray,
    stop1_pct: float = 10 / 150.0,
    stop2_pct: float = 110 / 150.0,
    idle_flux=np.pi,
):
    """
    Builds a starting point for initial flux pulse!
    Piecewise curve. Starts at idle flux, then heads down near resonance (sorta), then hovers for a while, then heads back up to idle
    """
    if (
        (stop1_pct > stop2_pct)
        or (stop1_pct >= 1)
        or (stop1_pct <= 0)
        or (stop2_pct >= 1)
        or (stop2_pct <= 0)
    ):
        raise ValueError("Stops must be in order and must be in (0,1) :3")

    duration = times[-1]
    stop1 = stop1_pct * duration
    stop2 = stop2_pct * duration
    pulse = np.empty_like(times, dtype=float)
    mask1 = times < stop1
    mask2 = (times >= stop1) & (times < stop2)
    mask3 = times >= stop2

    # go down to resonance, then hover, then head back to idle
    pulse[mask1] = idle_flux * (1 - 0.5 * times[mask1] / stop1)
    pulse[mask2] = idle_flux * 0.5
    pulse[mask3] = idle_flux / 2 * (1 + (times[mask3] - stop2) / (duration - stop2))
    return pulse


def load_saved_flux_waveform(filepath: str | Path, times: np.ndarray) -> np.ndarray:
    """Load a saved flux waveform only when its protocol grid exactly matches.

    A copied array from another duration is not a valid physical warm start by
    itself. Duration transfer should instead use compatible coefficients or an
    explicit projection/resampling experiment.
    """
    with np.load(filepath, allow_pickle=False) as data:
        saved_times = data["times"]
        external_phase = data["external_phase"]
    if not np.array_equal(saved_times, times):
        # Now we are forced to project down!
        #
        print("Code attempt!")

        raise ValueError(
            "Saved flux waveform has a different time grid. Use compatible "
            "coefficient transfer or an explicit projection instead."
        )
    return np.asarray(external_phase, dtype=float)


def lst_sq_projection_flux(pulse: np.ndarray, basis_arr: np.ndarray, idle_phase=np.pi):
    """
    Compute the best fit weight vector for a given flux pulse using least squares.
    Outputs the flux component vector, not the entire weights vector!
    Ex usage:
    ```

    flux_weights = lst_sq_projection(flux_pulse, sim._flux_basis)
    weights[:sim.n_flux_controls] = flux_weights
    ```

    """

    # x * basis + idle = pulse
    # basis = n,t
    # x = 1,n
    # pulse = 1,t?
    pulse_shifted = pulse - idle_phase
    # it says np lstsq solves Ax = b, but i have xB = p, solving for x.
    # I can maybe do umm... solving B.T x.T = p.T -> x,_,_,_ = solve(B.T, p.T), ret x.T? Sure!
    weights_guess, _, _, _ = np.linalg.lstsq(basis_arr.T, pulse_shifted, rcond=None)
    return weights_guess


def resample_protocol_waveform(
    source_times: np.ndarray,
    source_waveform: np.ndarray,
    target_times: np.ndarray,
) -> np.ndarray:
    """Resample one control waveform by normalized protocol time.

    A source pulse on ``[0, T_source]`` is interpreted at equal fractional
    progress through a target protocol on ``[0, T_target]``.  Consequently,
    cross-duration warm starts are an explicit *time-warped waveform guess*,
    not a claim that the original physical waveform was preserved in absolute
    time.
    """
    source_times = np.asarray(source_times, dtype=float)
    source_waveform = np.asarray(source_waveform, dtype=float)
    target_times = np.asarray(target_times, dtype=float)
    if (
        source_times.ndim != 1
        or source_waveform.ndim != 1
        or target_times.ndim != 1
        or len(source_times) != len(source_waveform)
        or len(source_times) < 2
        or len(target_times) < 2
    ):
        raise ValueError(
            "Control waveforms and their time grids must be matching 1-D arrays."
        )
    # if (
    #     not np.all(np.isfinite(source_times))
    #     or not np.all(np.isfinite(source_waveform))
    #     or not np.all(np.isfinite(target_times))
    #     or source_times[-1] <= source_times[0]
    #     or target_times[-1] <= target_times[0]
    #     or not np.all(np.diff(source_times) > 0.0)
    #     or not np.all(np.diff(target_times) > 0.0)
    # ):
    #     raise ValueError("Warm-start control grids must be finite and strictly increasing.")

    source_progress = (source_times - source_times[0]) / (
        source_times[-1] - source_times[0]
    )
    target_progress = (target_times - target_times[0]) / (
        target_times[-1] - target_times[0]
    )
    return np.interp(target_progress, source_progress, source_waveform)


def lst_sq_projection_charge_drive(
    drive: np.ndarray,
    basis_arr: np.ndarray,
    carrier: np.ndarray,
    calibrated_amplitude: float,
    charge_mode: str,
) -> np.ndarray:
    """Fit a sampled physical charge drive into one declared target mode.

    ``drive`` is the full Hamiltonian coefficient, not a source envelope. This
    is intentional: a warm-start artifact transfers what was physically
    applied, even when source and destination charge parameterizations differ.
    """
    drive = np.asarray(drive, dtype=float)
    basis_arr = np.asarray(basis_arr, dtype=float)
    carrier = np.asarray(carrier, dtype=float)
    if basis_arr.ndim != 2 or basis_arr.shape[1] != len(drive):
        raise ValueError(
            "Charge basis must have one row per coefficient and one column per sample."
        )
    if carrier.shape != drive.shape:
        raise ValueError("Charge carrier and drive must share the same sampled grid.")

    calibrated_drive = calibrated_amplitude * carrier
    if charge_mode == "free_fourier":
        baseline = np.zeros_like(drive)
        response_basis = basis_arr
    elif charge_mode == "calibrated_plus_fourier_correction":
        baseline = calibrated_drive
        response_basis = basis_arr * carrier
    elif charge_mode == "calibrated_times_one_plus_fourier_correction":
        baseline = calibrated_drive
        response_basis = calibrated_amplitude * basis_arr * carrier
    else:
        raise ValueError(f"Unknown charge-control mode: {charge_mode!r}.")

    weights_guess, _, _, _ = np.linalg.lstsq(
        response_basis.T, drive - baseline, rcond=None
    )
    return weights_guess


if __name__ == "__main__":
    import matplotlib.pyplot as plt

    from source.simulator import sine_basis

    times = np.linspace(0, 150, 500)
    duration = times[-1]
    pulse = piecewise_pulse_init(times)
    idle_phase = np.pi

    # Now we will see how well least squares reconstructs pulse, using a blunt verison to make things visible!
    flux_basis_blunt = sine_basis(times, count=7)
    flux_basis_fine = sine_basis(times, count=40)
    weights_blunt = lst_sq_projection_flux(pulse, flux_basis_blunt)
    weights_fine = lst_sq_projection_flux(pulse, flux_basis_fine)
    approx_pulse_blunt = idle_phase + weights_blunt @ flux_basis_blunt
    approx_pulse_fine = idle_phase + weights_fine @ flux_basis_fine
    plt.title("Least Squares Projection onto initial pulse array (n = 7,40)")
    plt.xlabel("time")
    plt.ylabel("phase")
    plt.plot(times, pulse)
    plt.plot(times, approx_pulse_blunt)
    plt.plot(times, approx_pulse_fine)
    plt.show()
