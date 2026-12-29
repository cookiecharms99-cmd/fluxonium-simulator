"""Verify what is held fixed and what is measured in the cutoff audit."""

import copy
import json
from pathlib import Path

import numpy as np
import qutip as qt

from scripts.cutoff_reliability import evaluate, omitted_sector
from source.simulator import FluxoniumResetSimulator

ROOT = Path(__file__).resolve().parents[2]


def test_omitted_lc_probability_counts_both_photon_states():
    projector = omitted_sector(6, 4)
    for level in range(6):
        for photon in (0, 1):
            state = qt.tensor(qt.basis(6, level), qt.basis(2, photon))
            assert qt.expect(projector, state) == float(level >= 4)


def test_frozen_reference_pulses_keep_identical_waveforms_across_cutoffs():
    inputs = json.loads((ROOT / "Journal/2026-12-29/inputs.json").read_text())
    config = copy.deepcopy(inputs["physics_config"])
    times = np.linspace(
        0, inputs["duration_ns"], config["model_settings"]["num_t_steps"]
    )
    physics = config["physics"]
    drive = physics["Omega"] / physics["n_ef"] * np.sin(physics["omega_ef"] * times)
    phases = {}
    for cutoff in (13, 20, 30, 40):
        config["model_settings"]["cutoff"] = cutoff
        simulator = FluxoniumResetSimulator(config)
        assert (simulator.n_flux_controls, simulator.n_charge_controls) == (40, 0)
        for label, pulse in inputs["pulses"].items():
            controls = simulator.controls(pulse["weights"], times)
            np.testing.assert_allclose(
                controls.external_phase[[0, -1]], np.pi, atol=1e-12, rtol=0
            )
            np.testing.assert_array_equal(controls.charge_drive, drive)
            np.testing.assert_array_equal(
                controls.external_phase,
                phases.setdefault(label, controls.external_phase),
            )


def test_optimized_reference_converges_toward_archived_cutoff_40():
    """Recompute two cheaper solves against the matched 150 ns reference."""
    study = ROOT / "Journal/2026-12-29"
    inputs = json.loads((study / "inputs.json").read_text())
    rows = json.loads((study / "results.json").read_text())["rows"]
    reference = next(
        row["population"]
        for row in rows
        if row["pulse"] == "good" and row["cutoff"] == 40 and not row["tight"]
    )
    coarse = evaluate(inputs, "good", 13, tight=False)["population"]
    standard = evaluate(inputs, "good", 20, tight=False)["population"]
    # A 1e-4 score comparison resolves the cutoff-13 shift on this pulse.
    assert abs(standard - reference) < 1e-4 < abs(coarse - reference)
