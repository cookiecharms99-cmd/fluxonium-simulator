import marimo

__generated_with = "0.24.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import json
    import os
    from pathlib import Path
    import sys
    import matplotlib.pyplot as plt
    import numpy as np
    import qutip as qt
    from qutip import Qobj, mesolve
    from scqubits import Fluxonium

    return


app._unparsable_cell(
    r"""
    PROJECT_ROOT = Path(__file__).resolve().parents[1]
    DEFAULT_RUNS_DIRECTORY = PROJECT_ROOT / "data" / "output" / "cmaes"

    sys.path.insert(0, str(PROJECT_ROOT))

    from
    """,
    name="_"
)


if __name__ == "__main__":
    app.run()
