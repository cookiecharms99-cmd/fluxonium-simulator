"""Check nested sampling and partial results independently of solver accuracy."""

import json
from types import SimpleNamespace

import numpy as np

from main import survey_landscape as survey


def test_survey_reuses_center_and_coarse_grid(monkeypatch, tmp_path):
    snapshot = survey.load_json(survey.DEFAULT_INPUT)
    center, planes, rays = survey.survey_directions(snapshot, 1234, 2)
    np.testing.assert_array_equal(planes["gradient"], snapshot["directions"])
    np.testing.assert_allclose(np.linalg.norm(rays, axis=1), 1)
    np.testing.assert_array_equal(rays, survey.survey_directions(snapshot, 1234, 2)[2])

    # A linear test score makes swapped axes and misplaced coarse samples visible.
    def score(weights):
        return 0.5 + 0.1 * weights[0] - 0.2 * weights[1]

    evaluations = []

    class Pool:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def map_async(self, function, weights, chunksize):
            evaluations.extend(weights)
            return SimpleNamespace(get=lambda timeout: list(map(score, weights)))

    monkeypatch.setattr(
        survey.mp,
        "get_context",
        lambda method: SimpleNamespace(Pool=lambda *a, **kw: Pool()),
    )
    monkeypatch.setattr(
        survey.FluxoniumResetSimulator,
        "final_ground_population",
        lambda self, weights, times: score(weights),
    )
    monkeypatch.setattr(survey, "plot_plane", lambda *args: None)
    monkeypatch.setattr(survey, "plot_rays", lambda *args: None)
    snapshot["center_population"] = score(center)
    source = tmp_path / "input.json"
    source.write_text(json.dumps(snapshot))
    args = SimpleNamespace(
        input=source,
        seed=1234,
        rays=2,
        radius=0.8,
        workers=2,
        seconds=30,
        points=17,
        output_dir=tmp_path / "survey",
    )
    survey.survey(args)
    progress = survey.load_json(args.output_dir / "progress.json")
    assert progress["status"] == "completed"
    assert (
        progress["objective_evaluations"]
        == len(evaluations) + 1
        == 3 * (17**2 - 1) + 1 + 18
    )
    assert progress["completed_grids"] == dict.fromkeys(planes, 17)
    with np.load(args.output_dir / "samples.npz") as samples:
        axis = np.linspace(-0.8, 0.8, 17)
        expected = score(center) + 0.1 * axis[None, :] - 0.2 * axis[:, None]
        np.testing.assert_allclose(samples["fourier"], expected)
        with np.load(args.output_dir / "fourier/9/grid.npz") as coarse:
            np.testing.assert_allclose(coarse["loss"], 1 - expected[::2, ::2])

    args.output_dir = tmp_path / "expired"
    args.seconds = 0
    survey.survey(args)
    partial = survey.load_json(args.output_dir / "progress.json")
    assert partial["status"] == "time_budget_reached"
    assert partial["objective_evaluations"] == 1
