import marimo

__generated_with = "0.24.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import qutip as qt
    import numpy as np
    import sys
    from pathlib import Path
    import json
    from time import perf_counter
    PROJECT_ROOT = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(PROJECT_ROOT))
    from source.control_expressions import sine_expression, fourier_expression
    import source.simulator as simulator

    return (
        PROJECT_ROOT,
        json,
        mo,
        np,
        perf_counter,
        qt,
        simulator,
        sine_expression,
    )


@app.cell
def _(np, sine_expression):
    N = 20
    weights = np.cumsum(np.ones((N,)))
    T = 150.0
    n_t = 500
    times = np.linspace(0,  T, n_t)
    expression = sine_expression(count = N, prefix = "flux")
    args = {}
    for i in range(N):
        args[f"flux{i}"] = weights[i]
    args["T"] = T

    print(expression)
    return N, args, expression, times, weights


@app.cell
def _(args, expression, qt):
    coeff = qt.coefficient(expression, args=args)
    coeff(20.0)

    return (coeff,)


@app.cell
def _(N, simulator, times, weights):
    sine_basis = simulator.sine_basis(times = times, count = N)
    coeffs_basis = weights @ sine_basis
    return (coeffs_basis,)


@app.cell
def _(coeff, coeffs_basis, times):
    k = 30
    t = times[k]
    print(coeff(t))
    print(coeffs_basis[k])
    return


@app.cell
def _(PROJECT_ROOT, json):
    config_fp = PROJECT_ROOT / "config" / "device_calibrated.json"
    with open(config_fp, "r") as data_file:
        params = json.load(data_file)

    params["model_settings"]["controls"]["charge"]["coefficient_count"] = 20

    print(json.dumps(params, indent=4, sort_keys=True))

    return (params,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Performance Benchmark

    - Scrub the old setup, new one!
    - Compare normal construction & compiled construction runtime
    """)
    return


@app.cell
def _(params, simulator):
    sim = simulator.FluxoniumResetSimulator(params)
    return (sim,)


@app.cell
def _(np, sim):
    rng = np.random.default_rng(42)

    weights_test = rng.normal(
        loc=0.0,
        scale=0.1,
        size=sim.n_flux_controls + sim.n_charge_controls,
    )
    return (weights_test,)


@app.cell
def _(sim, times, weights_test):
    def run_sampled():
        return sim.final_ground_population(weights_test, times)
    def run_compiled():
        return sim.final_ground_population_compiled(weights_test, times)

    return run_compiled, run_sampled


@app.cell
def _():
    return


@app.cell
def _(np, perf_counter):
    def benchmark(func, repeats=10):
        runtimes = []
        results = []

        for _ in range(repeats):
            start = perf_counter()
            results.append(func())
            runtimes.append(perf_counter() - start)

        return np.array(runtimes), np.array(results)

    return (benchmark,)


@app.cell
def _(benchmark, np, run_compiled, run_sampled):
    compiled_times, compiled_results = benchmark(run_compiled)
    print("finished compile!")
    sampled_times, sampled_results = benchmark(run_sampled)
    print("finished sampled!")


    sampled = np.median(sampled_times[1:])
    compiled = np.median(compiled_times[1:])

    print(f"Sampled:  {sampled:.4f} s")
    print(f"Compiled: {compiled:.4f} s")

    print(f"Speedup:  {sampled / compiled:.3f}x")
    print(f"First compiled run: {compiled_times[0]:.4f} s")
    print(f"Fidelity difference: "
          f"{abs(sampled_results[-1] - compiled_results[-1]):.3e}")
    return


if __name__ == "__main__":
    app.run()
