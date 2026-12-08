import marimo

__generated_with = "0.24.2"
app = marimo.App(width="medium")


app._unparsable_cell(
    r"""
    from pathlib import Path
    from qutip import *
    from scqubits import Fluxonium
    """,
    name="_"
)


if __name__ == "__main__":
    app.run()
