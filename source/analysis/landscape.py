"""Render a sampled loss surface without additional open-system solves."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np


def quadratic_check(axis, loss):
    """Fit alternating grid points and measure prediction error on the rest."""
    if len(axis) < 5:
        return None
    radius = axis[-1]
    x, y = np.meshgrid(axis / radius, axis / radius)
    design = np.stack([np.ones_like(x), x, y, x * x, x * y, y * y], axis=-1)
    train = np.indices(loss.shape).sum(axis=0) % 2 == 0
    delta = loss - loss[len(axis) // 2, len(axis) // 2]
    fit = np.linalg.lstsq(design[train], delta[train], rcond=None)[0]
    residual = design[~train] @ fit - delta[~train]
    curvature = np.array([[2 * fit[3], fit[4]], [fit[4], 2 * fit[5]]]) / radius**2
    curvatures = np.linalg.eigvalsh(curvature)
    minimum = None
    if curvatures[0] > 0:
        stationary = np.linalg.solve(curvature, -fit[1:3] / radius)
        if np.max(np.abs(stationary)) <= radius:
            minimum = stationary.tolist()
    return {
        "fitted_minimum_xy": minimum,
        "training_points": int(train.sum()),
        "held_out_points": int(residual.size),
        "held_out_rmse": float(np.sqrt(np.mean(residual**2))),
        "held_out_max_absolute_error": float(np.max(np.abs(residual))),
        "loss_range": float(np.ptp(loss)),
        "plane_curvatures": curvatures.tolist(),
    }


def plot_landscape(output: Path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MaxNLocator

    metadata = json.loads((output / "metadata.json").read_text())
    summary = json.loads((output / "summary.json").read_text())
    with np.load(output / "grid.npz") as data:
        axis = data["axis"]
        loss = data["loss"]
    check = quadratic_check(axis, loss)
    if check is not None:
        (output / "quadratic_check.json").write_text(json.dumps(check, indent=2) + "\n")
    mid = len(axis) // 2
    # One part per million here means an absolute probability change of 1e-6.
    delta = (loss - loss[mid, mid]) * 1e6
    x, y = np.meshgrid(axis * 1000, axis * 1000)
    ink, subdued, highlight = "#162d42", "#516677", "#c33e19"
    style = {
        "text.color": ink,
        "axes.labelcolor": ink,
        "xtick.color": subdued,
        "ytick.color": subdued,
        "font.size": 10,
        "font.family": "DejaVu Sans",
    }
    with plt.rc_context(style):
        fig = plt.figure(figsize=(13, 7.4), facecolor="white")
        fig.text(
            0.046,
            0.93,
            f"Local reset loss around the saved {metadata['duration_ns']:g} ns pulse",
            fontsize=20,
            weight="bold",
        )
        fig.text(
            0.046,
            0.88,
            f"{metadata['dimension']} {metadata['block']} coefficients   /   "
            f"LC cutoff {metadata['cutoff']}   /   {len(axis)} × {len(axis)} simulated points"
            f"   /   Center P(g,0) = {summary['grid_center_population']:.10f}",
            fontsize=11,
            color=subdued,
        )
        ax = fig.add_axes(
            [0.005, 0.13, 0.565, 0.71], projection="3d", computed_zorder=False
        )
        ax.view_init(elev=40, azim=-60)
        ax.set_box_aspect((1, 1, 0.55), zoom=1.03)
        ax.plot_surface(
            x,
            y,
            delta,
            rstride=1,
            cstride=1,
            cmap="viridis",
            edgecolor="#213a4e88",
            linewidth=0.65,
            alpha=0.92,
            antialiased=True,
        )
        ax.scatter(
            0,
            0,
            0,
            s=64,
            color=highlight,
            edgecolor="white",
            linewidth=1.5,
            depthshade=False,
            zorder=8,
        )
        ax.set_xlabel("Descent axis  × 10⁻³", labelpad=9)
        ax.set_ylabel("Perpendicular axis  × 10⁻³", labelpad=9)
        ax.set_zlabel("Change in loss  × 10⁻⁶", labelpad=8)
        for direction in (ax.xaxis, ax.yaxis, ax.zaxis):
            direction.set_major_locator(MaxNLocator(5))
            direction.set_pane_color((0.956, 0.966, 0.978, 1))
            direction.line.set_color("#c0cbd5")
        ax.tick_params(labelsize=9)
        ax.set_xticks(np.linspace(x.min(), x.max(), 5))
        ax.set_yticks(np.linspace(y.min(), y.max(), 5))
        ax.set_xlim(x.min(), x.max())
        ax.set_ylim(y.min(), y.max())
        probe = fig.add_axes([0.64, 0.50, 0.31, 0.265])
        probe.set_title(
            "Along the estimated descent direction",
            loc="left",
            pad=12,
            fontsize=12,
            weight="bold",
        )
        steps = np.array(summary["probe_steps"])
        changes = np.array(summary["probe_loss_changes_minus_plus"])
        displacements = np.r_[-steps, 0, steps[::-1]] * 1e3
        probe.axhline(0, color="#9dafbd", lw=0.9)
        probe.axvline(0, color="#d4dfe6", lw=0.9)
        for samples, label, color, marker in zip(
            changes,
            ["Saved", "100× tighter", "10,000× tighter"],
            ["#8597ac", "#137b80", "#253356"],
            ["s", "o", "x"],
        ):
            values = np.r_[samples[:, 0], 0, samples[::-1, 1]] * 1e9
            probe.plot(
                displacements,
                values,
                marker=marker,
                ms=5,
                lw=1.4,
                color=color,
                label=label,
            )
        probe.scatter([0], [0], color=highlight, edgecolor="white", s=48, zorder=6)
        probe.set_ylabel("Change in loss  × 10⁻⁹")
        probe.set_xlabel("Coefficient displacement  × 10⁻³")
        probe.xaxis.set_major_locator(MaxNLocator(5))
        probe.spines[["right", "top"]].set_visible(False)
        probe.spines[["left", "bottom"]].set_color("#c0cbd5")
        probe.legend(
            loc="upper center",
            bbox_to_anchor=(0.5, -0.32),
            ncol=3,
            frameon=False,
            fontsize=9,
            handlelength=1.5,
            columnspacing=1.3,
        )
        fig.text(0.64, 0.274, "Gradient stability", fontsize=12, weight="bold")
        agreement = summary["gradient_agreement"]
        cosine = agreement["cosine"]
        change = agreement["relative_change"]
        values = [
            (
                "Direction cosine",
                f"{cosine:.5f}" if cosine is not None else "undefined",
            ),
            (
                "Relative change in gradient",
                f"{change:.2%}" if change is not None else "undefined",
            ),
        ]
        for i, (label, value) in enumerate(values):
            fig.text(0.64, 0.224 - i * 0.044, label, color=subdued)
            fig.text(0.95, 0.224 - i * 0.044, value, ha="right", weight="bold")
        fig.text(
            0.046,
            0.067,
            "The orange point marks the saved pulse. Lower loss means a better reset. "
            "Each curve uses its own center as zero.",
            color=ink,
            fontsize=10,
        )
        fig.text(
            0.046,
            0.032,
            "Surface and gradient use 100× tighter solver tolerances. "
            "Gradient comparison uses central differences at steps "
            f"{steps[0]:g} and {steps[1]:g}.",
            color=subdued,
            fontsize=9.5,
        )
        fig.savefig(
            output / "landscape.png", dpi=180, bbox_inches="tight", pad_inches=0.22
        )
        plt.close(fig)
    print(f"Saved {output / 'landscape.png'}")
    write_interactive(output, axis, loss, metadata)


def write_interactive(output, axis, loss, metadata, labels=None):
    template = Path(__file__).with_suffix(".html").read_text()
    payload = {
        "labels": labels,
        "axis": axis.tolist(),
        "loss": loss.tolist(),
        "duration": metadata["duration_ns"],
        "cutoff": metadata["cutoff"],
        "block": metadata["block"],
        "dimension": metadata["dimension"],
    }
    (output / "landscape.html").write_text(
        template.replace("__LANDSCAPE_DATA__", json.dumps(payload))
    )
