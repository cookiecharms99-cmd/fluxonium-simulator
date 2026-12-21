import marimo

__generated_with = "0.24.2"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Landscape Explorer 🍥️

    - Here we will first investigate a small neighborhood around our current best (as of the time of writing this notebook [2026 - 12 - 11]) run.

    Some questions to resolve potentially?
    - How to resolve the distinction between a walk in flux and a walk in charge for our landscape? Would it even matter? Perhaps perhaps not!
    - Aha science! We'll test both directly :3
    """)
    return


@app.cell
def _():
    import marimo as mo
    import numpy as np
    import csv
    import json
    from pathlib import Path

    import matplotlib.pyplot as plt
    import numpy as np
    import sys
    PROJECT_ROOT = Path(__file__).resolve().parents[1]
    DEFAULT_RUNS_DIRECTORY = PROJECT_ROOT / "data" / "output" / "cmaes"

    sys.path.insert(0, str(PROJECT_ROOT))
    import source.simulator as simulator
    from source.simulator import FluxoniumResetSimulator 

    return DEFAULT_RUNS_DIRECTORY, FluxoniumResetSimulator, json, mo, np


@app.cell
def _(np):
    rng = np.random.default_rng(seed=1234)
    return (rng,)


@app.cell
def _(DEFAULT_RUNS_DIRECTORY, json, np):
    best_run_fp = DEFAULT_RUNS_DIRECTORY / "restart_from_abc_C_pop32_150ns-20261209T110341Z"
    best_controls_fp = best_run_fp / "controls.npz"
    best_config_fp = best_run_fp / "physics_config.json"
    best_weights_fp = best_run_fp / "best_weights.npy"
    with open(best_config_fp, "r") as conf:
        best_config = json.load(conf)
    with np.load(best_controls_fp, "r") as best_data:
    
        best_flux = best_data["external_phase"]
        best_charge = best_data["charge_drive"]
        best_time_arr = best_data["times"]
    best_weights = np.load(best_weights_fp)

    print(best_flux[:10])
    print(best_time_arr[:10])
    print(best_charge[:10])
    return best_config, best_time_arr, best_weights


@app.cell(hide_code=True)
def _(FluxoniumResetSimulator, best_config):
    best_sim = FluxoniumResetSimulator(best_config)
    return (best_sim,)


@app.cell
def _(best_sim, best_time_arr, best_weights):
    print("Validation Test")

    best_fidelity = best_sim.final_ground_population(best_weights, best_time_arr)
    print(f"Final fidelity is {best_fidelity:.4f}")
    return (best_fidelity,)


@app.cell
def _(best_sim, best_weights, np):
    # obtain means to get a sense of scale for our small steps

    mean_best_flux_weights = np.mean(np.abs(best_weights[:best_sim.n_flux_controls]))
    mean_best_charge_weights = np.mean(np.abs(best_weights[best_sim.n_flux_controls:]))
    print(f"E(|c_flux|) ~ {mean_best_flux_weights:.4f}")
    print(f"E(|c_charge|) ~ {mean_best_charge_weights:.4f}")
    return mean_best_charge_weights, mean_best_flux_weights


@app.cell
def _(
    best_sim,
    best_weights,
    mean_best_charge_weights,
    mean_best_flux_weights,
    rng,
):
    # perhaps there's a more math-y way for this!

    rand_flux_step = rng.normal(best_sim.n_flux_controls,) * mean_best_flux_weights / 300
    rand_charge_step = rng.normal(best_sim.n_charge_controls,) * mean_best_charge_weights / 300

    right_flux_step = best_weights.copy()
    right_flux_step[:best_sim.n_flux_controls] += rand_flux_step
    left_flux_step = best_weights.copy()
    left_flux_step[:best_sim.n_flux_controls] -= rand_flux_step

    # charge time

    right_charge_step = best_weights.copy()
    right_charge_step[best_sim.n_flux_controls:] += rand_charge_step
    left_charge_step = best_weights.copy()
    left_charge_step[best_sim.n_flux_controls:] -= rand_charge_step

    return left_charge_step, left_flux_step, right_charge_step, right_flux_step


@app.cell
def _(
    best_fidelity,
    best_sim,
    best_time_arr,
    left_charge_step,
    left_flux_step,
    right_charge_step,
    right_flux_step,
):
    fidelity_flux_right = best_sim.final_ground_population(right_flux_step, best_time_arr)
    fidelity_flux_left = best_sim.final_ground_population(left_flux_step, best_time_arr)
    fidelity_charge_right = best_sim.final_ground_population(right_charge_step, best_time_arr)
    fidelity_charge_left = best_sim.final_ground_population(left_charge_step, best_time_arr)




    # New note revealed: our cutoff audits might also wish to supply the relative error from 40-cutoff in the produced csv so we can get a quick read table on what the tolerance is :3
    # Note 2: one tiny hitch here is that D(flux) > D(charge) and also the spread is higher as well! 
    # Even accounting for that, it seems to carry a bit more sensitivity which isith the sn't super surprising given everything :3
    print(f"X -> {best_fidelity:.6f}")
    print("Deltas!")
    print(f"X + dflux -> {(fidelity_flux_right -  best_fidelity):.6f}")
    print(f"X - dflux -> {(fidelity_flux_left - best_fidelity):.6f}")
    print(f"X + dcharge -> {(fidelity_charge_right - best_fidelity):.6f}")
    print(f"X - dcharge -> {(fidelity_charge_left - best_fidelity):.6f}")
    return


if __name__ == "__main__":
    app.run()
