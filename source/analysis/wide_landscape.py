"""Plots for completed levels of the wide charge landscape survey."""

from __future__ import annotations

import numpy as np

from source.analysis.landscape import write_interactive


def plot_plane(folder, axis, population, labels, metadata):
    from matplotlib.figure import Figure

    cutoff = metadata["physics_config"]["model_settings"]["cutoff"]
    settings = {
        "duration_ns": metadata["duration_ns"],
        "cutoff": cutoff,
        "block": "charge",
        "dimension": metadata["physics_config"]["model_settings"]["controls"]["charge"][
            "coefficient_count"
        ],
    }
    write_interactive(folder, axis, 1 - population, settings, labels=labels)
    mid = len(axis) // 2
    delta = population[mid, mid] - population
    x, y = np.meshgrid(axis, axis)
    fig = Figure(figsize=(13, 6.5), layout="constrained")
    fig.suptitle(
        f"Charge-control landscape   /   {metadata['duration_ns']:g} ns   /   "
        f"LC cutoff {cutoff}   /   {len(axis)} × {len(axis)} points",
        fontsize=16,
    )
    surface = fig.add_subplot(121, projection="3d", computed_zorder=False)
    surface.plot_surface(
        x,
        y,
        delta,
        cmap="viridis",
        rstride=1,
        cstride=1,
        linewidth=0.2,
        edgecolor="#23335140",
    )
    surface.view_init(elev=39, azim=-57)
    surface.set_zlabel("Change in reset loss")
    surface.scatter(0, 0, 0, c="#eb5b25", s=50, edgecolors="white", zorder=10)
    contour = fig.add_subplot(122)
    mesh = contour.pcolormesh(x, y, delta, cmap="viridis", shading="nearest")
    contour.set_aspect("equal")
    contour.scatter(0, 0, c="#eb5b25", s=50, edgecolors="white", label="Saved pulse")
    contour.legend(loc="upper right")
    fig.colorbar(mesh, ax=contour, shrink=0.8, label="Change in reset loss")
    for ax in (surface, contour):
        ax.set_xlabel(labels[0], labelpad=8)
        ax.set_ylabel(labels[1], labelpad=8)
    fig.savefig(folder / "landscape.png", dpi=160, bbox_inches="tight")


def plot_rays(output, radii, populations, baseline):
    from matplotlib.figure import Figure

    fig = Figure(figsize=(9, 5), layout="constrained")
    ax = fig.subplots()
    low, median, high = np.quantile(populations, [0.1, 0.5, 0.9], axis=0)
    ax.fill_between(radii, low, high, color="#c1dedc", label="10th–90th percentiles")
    ax.plot(radii, median, marker="o", color="#006b67", label="Median")
    ax.axhline(baseline, color="#ad4521", ls="--", label="Saved pulse")
    ax.set_xscale("log")
    ax.set(
        xlabel="Distance from saved pulse in charge coefficients",
        ylabel="Final P(g,0)",
        title=f"Reset performance across {len(populations)} random directions",
    )
    ax.legend()
    fig.savefig(output / "random_rays.png", dpi=160)
