"""Checks of the numerical analysis on a known loss, independent of the solver."""

import numpy as np

from main.plot_landscape import (
    central_gradients,
    gradient_agreement,
    gradient_plane,
    solver_config,
)


def test_central_differences_and_descent_axis_on_quadratic_loss():
    steps = np.array([0.002, 0.001])
    gradient = np.array([0.3, -0.4, 0.0])
    positions = steps[:, None, None] * np.array([-1, 1])
    losses = 0.01 + positions * gradient[None, :, None] + 2 * positions**2
    estimated = central_gradients(losses, steps)
    np.testing.assert_allclose(estimated, [gradient, gradient], atol=1e-13)
    assert gradient_agreement(*estimated)["relative_change"] < 1e-12
    axes = gradient_plane(estimated[1], 17)
    np.testing.assert_allclose(axes @ axes.T, np.eye(2), atol=1e-13)
    np.testing.assert_allclose(axes @ gradient, [-0.5, 0], atol=1e-13)
    np.testing.assert_array_equal(axes, gradient_plane(estimated[1], 17))


def test_flat_gradient_has_no_direction_cosine():
    zeros = np.zeros(4)
    assert gradient_agreement(zeros, zeros)["cosine"] is None
    plane = gradient_plane(zeros, 1)
    np.testing.assert_allclose(plane @ plane.T, np.eye(2), atol=1e-13)


def test_precision_probe_preserves_saved_config():
    config = {
        "model_settings": {
            "cutoff": 20,
            "qutip_opts": {"qutip_atol": 1e-9, "qutip_nsteps": 5000},
        }
    }
    tighter = solver_config(config, 100)
    assert config["model_settings"]["qutip_opts"] == {
        "qutip_atol": 1e-9,
        "qutip_nsteps": 5000,
    }
    options = tighter["model_settings"]["qutip_opts"]
    np.testing.assert_allclose(
        [options["qutip_atol"], options["qutip_rtol"]], [1e-11, 1e-8], atol=0
    )
    assert options["qutip_nsteps"] == 5000


def test_quadratic_fit_predicts_unused_points_and_detects_saddle():
    from source.analysis.landscape import quadratic_check

    axis = np.linspace(-0.001, 0.001, 9)
    x, y = np.meshgrid(axis, axis)
    loss = 0.005 + 0.0001 * x + x * x - 2 * y * y
    result = quadratic_check(axis, loss)
    assert result["fitted_minimum_xy"] is None
    assert result["held_out_points"] == 40
    assert result["held_out_rmse"] < 1e-16
    np.testing.assert_allclose(result["plane_curvatures"], [-4, 2])
    loss[0, 1] += 1e-6
    assert quadratic_check(axis, loss)["held_out_max_absolute_error"] > 9e-7


def test_fitted_minimum_uses_original_coordinates_and_stays_inside_grid():
    from source.analysis.landscape import quadratic_check

    axis = np.linspace(-0.001, 0.001, 9)
    x, y = np.meshgrid(axis, axis)
    loss = (x - 0.0002) ** 2 + 2 * (y + 0.0003) ** 2
    check = quadratic_check(axis, loss)
    np.testing.assert_allclose(check["fitted_minimum_xy"], [0.0002, -0.0003])
    assert quadratic_check(axis, (x - 0.003) ** 2 + y**2)["fitted_minimum_xy"] is None
