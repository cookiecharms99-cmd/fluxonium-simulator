"""Profiling must exercise the real runner and leave scores unchanged."""

import json
import pstats

import numpy as np
import pytest

from main import profile_reset, run_cmaes
from scripts.cutoff_reliability import compare


@pytest.mark.parametrize("workers", [1, 2])
def test_profile_loop_matches_plain_campaign(tmp_path, workers):
    output = tmp_path / "profile"
    options = [
        "--generations",
        "1",
        "--popsize",
        "3",
        "--workers",
        str(workers),
        "--seed",
        "1234",
        "--duration",
        "0.5",
        "--charge-count",
        "3",
    ]
    profile_reset.main(["--output-dir", str(output), "loop", "--", *options])
    report = json.loads((output / "profile.json").read_text())
    stages = report["inclusive_stages"]
    assert report["summary"]["objective_evaluations"] == 4
    assert report["run_parameters"]["workers"] == workers
    assert stages["ask"]["calls"] == stages["tell"]["calls"] == 1
    assert stages["checkpoint"]["calls"] == 1
    # The initial center and fresh reproduction are local, even with workers.
    assert stages["objective"]["calls"] == (5 if workers == 1 else 2)
    population = "serial_population" if workers == 1 else "pool_map_including_wait"
    assert stages[population]["calls"] == 1
    assert stages["generations"]["seconds"] >= stages[population]["seconds"]
    assert pstats.Stats(str(output / "calls.prof")).total_calls > 0
    assert "Ordered by" in (output / "functions.txt").read_text()

    plain = tmp_path / "plain"
    run_cmaes.main([*options, "--workers", "1", "--out-dir", str(plain)])
    np.testing.assert_array_equal(
        np.load(plain / "best_weights.npy"),
        np.load(output / "campaign/best_weights.npy"),
    )
    expected = json.loads((plain / "summary.json").read_text())
    assert (
        report["summary"]["best_final_ground_population"]
        == expected["best_final_ground_population"]
    )
    if workers == 1:
        solve = tmp_path / "solve"
        profile_reset.main(["--output-dir", str(solve), "solve", str(plain)])
        replay = json.loads((solve / "profile.json").read_text())
        assert (
            replay["baseline_population"]
            == replay["profiled_population"]
            == expected["best_final_ground_population"]
        )
        assert replay["inclusive_stages"]["mesolve"]["calls"] == 1
        with pytest.raises(FileExistsError):
            profile_reset.main(["--output-dir", str(solve), "solve", str(plain)])


def test_cutoff_shifts_use_the_same_pulse_and_tolerance():
    rows = [
        {"pulse": label, "tight": tight, "cutoff": n, "population": base + offset}
        for label, base in (("a", 0.3), ("b", 0.8))
        for tight, shifts in ((False, (0.01, 0)), (True, (-0.02, 0.001)))
        for n, offset in zip((20, 40), shifts)
    ]
    for row in compare(rows):
        expected = -0.021 if row["tight"] else 0.01
        if row["cutoff"] == 40:
            expected = 0
        assert row["shift"] == pytest.approx(expected)
        assert row["absolute_shift"] == pytest.approx(abs(expected))
        assert row["tight_minus_standard"] == pytest.approx(
            0.001 if row["cutoff"] == 40 else -0.03
        )
