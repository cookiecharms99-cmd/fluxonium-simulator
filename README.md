# Fluxonium Reset Optimization

*(Last updated: 2026-12-29)*

When a superconducting qubit is used in a computation or measurement, resetting it back to its ground state quickly and reliably is essential before the next cycle begins, so we can well use the qubit again! If qubits couldn't be reset imagine how expensive that would be!

This project studies **active reset** of a fluxonium qubit coupled to a lossy microwave cavity, using open-system quantum optimal control (CMA-ES) to maximize the final ground-state population $P(g,0)$—currently targeting $\ge 0.999$—while shrinking the total reset duration.

---

## Latest Results & Showcase

- **Recent numerical studies:** [profiling, cutoff reliability, Powell finishing, and local and wide landscape work](Journal/2026-12-29-optimization-and-landscape.md), plus a [broad random flux survey](Journal/2026-12-29-flux-random-patch.md) now running on the Surface. Check its progress before using interim samples.

- **Best 150 ns reset:** **`0.997539`** final $P(g,0)$ via scaled joint flux + charge CMA-ES (`continue_abc_C_pop32_150ns-20261212T090634Z`, cutoff 20, 144,001 evaluations), building on the 150 ns A/B/C scaling experiment (`0.996873` $\to$ `0.997376` $\to$ `0.997539`).
- **Shortest $> 0.99$ reset:** **`110 ns`** (shortest duration reaching $> 0.99$ fidelity so far).
- **Flux-only baseline:** **`> 0.99`** at `140 ns`.

![Latest 150 ns scaled-joint reset optimization](assets/latest_reset_150ns.png)

*Latest 150 ns scaled-joint run (`continue_abc_C_pop32_150ns-20261212T090634Z`, reproduced at cutoff 20): optimization convergence $\log(1 - P(g,0))$, optimized external flux phase $\varphi_\mathrm{ext}(t)$ starting and ending at the half-flux idle point $\pi$, optimized charge drive, instantaneous bare-fluxonium populations along the $|e,0\rangle \to |f,0\rangle \leftrightarrow |g,1\rangle \to |g,0\rangle$ pathway, and basis-independent cavity occupation $\langle n_c \rangle$ with $\operatorname{Tr}(\rho)=1$.*

---

## Physical Protocol

The practical initial state is modeled as an incoherent 50/50 mixture of the qubit ground and first-excited states with an empty cavity:

$$\rho(0) = \tfrac{1}{2}|g,0\rangle\langle g,0| + \tfrac{1}{2}|e,0\rangle\langle e,0|.$$

The intended active-reset pathway is:

$$|e,0\rangle \xrightarrow{\text{charge drive}} |f,0\rangle \xleftrightarrow{\text{fluxonium-cavity coupling}} |g,1\rangle \xrightarrow{\text{cavity decay}} |g,0\rangle.$$

Each piece of the hardware plays a distinct physical role:

1. **Charge drive** ($H_\mathrm{drive}(t) = f_\mathrm{charge}(t)\,\hat{n} \otimes I_\mathrm{cavity}$): applies a microwave voltage pulse near the $e \leftrightarrow f$ transition frequency $\omega_{ef}$ to the fluxonium Cooper-pair number (charge) operator $\hat{n}$. Because $\langle e|\hat{n}|f\rangle \neq 0$, this dipole-allowed drive pumps population from $|e,0\rangle$ up to $|f,0\rangle$.
2. **Flux modulation** ($\varphi_\mathrm{ext}(t) = 2\pi\,\Phi_\mathrm{ext}(t)/\Phi_0$): tunes the fluxonium transition energies between the **half-flux idle endpoint** ($\Phi_\mathrm{ext} = 0.5\,\Phi_0$, $\varphi_\mathrm{ext} = \pi$) and the **quarter-flux interaction neighborhood** ($\approx 0.25\,\Phi_0$). Near quarter flux, $|f,0\rangle$ comes into resonance with $|g,1\rangle$ so the fluxonium–cavity coupling swaps the excitation into the cavity. (A static model places the bare $g \leftrightarrow f$ cavity resonance near $0.253980967\,\Phi_0$; we keep the experimentally calibrated $0.25\,\Phi_0$ point as the reference.)
3. **Cavity decay** ($\hat{c} = \sqrt{\kappa}\,I_\mathrm{flux} \otimes \hat{a}_c$): irreversibly damps $|g,1\rangle \to |g,0\rangle$ at rate $\kappa$, leaving the qubit in $|g,0\rangle$.

### System Hamiltonian & Numerical Basis

The simulator represents the system in a fixed truncated fluxonium LC basis tensored with the $\{|0\rangle, |1\rangle\}$ cavity Fock basis:

$$\text{fluxonium LC basis} \otimes \{|0\rangle, |1\rangle\}_\mathrm{cavity}.$$

At the standard full-physics cutoff of $20$, the combined Hilbert-space dimension is $20 \times 2 = 40$. The full time-dependent Hamiltonian in `source/simulator.py` is:

$$H(t) = H_\mathrm{flux}(t) + H_\mathrm{cavity} + H_\mathrm{int} + H_\mathrm{drive}(t),$$

where:
- $H_\mathrm{flux}(t) = H_\mathrm{LC} - E_J \cos\hat{\phi}\cos\varphi_\mathrm{ext}(t) + E_J \sin\hat{\phi}\sin\varphi_\mathrm{ext}(t)$
- $H_\mathrm{cavity} = \omega_c\,\hat{n}_c$
- $H_\mathrm{int} = g\,\hat{n} \otimes \hat{\sigma}_y$
- $H_\mathrm{drive}(t) = f_\mathrm{charge}(t)\,\hat{n} \otimes I_\mathrm{cavity}$

*(Note: verify whether parameters/rates are interpreted in cycles/ns vs. radians/ns when comparing absolute drive amplitudes with external references.)*

---

## Controls & Objective

- **Flux control:** parameterized as a sine series around the half-flux idle point:
  $$\varphi_\mathrm{ext}(t) = \pi + \sum_{k} c_k^\Phi \sin\!\left(\frac{k\pi t}{T}\right),$$
  which automatically starts and ends at $\varphi_\mathrm{ext}(0) = \varphi_\mathrm{ext}(T) = \pi$.
- **Charge control:**
  - *Reference protocol:* optimizes only the 40 flux coefficients while holding the calibrated charge drive fixed at $(\Omega / n_{ef}) \sin(\omega_{ef} t)$.
  - *Joint protocol (`calibrated_plus_fourier_correction`):* adds an independent full-Fourier envelope (constant + sine/cosine pairs) multiplying $\sin(\omega_{ef} t)$, deliberately unconstrained at the pulse endpoints.
- **Optimization objective:** maximize the final ground-state population at time $T$:
  $$P_{g0}(T) = \operatorname{Tr}\!\left[|g,0\rangle\langle g,0|\,\rho(T)\right].$$

---

## Setup & Quick Start

The project requires **Python 3.12+** and uses [`uv`](https://docs.astral.sh/uv/) for a reproducible environment:

```bash
uv sync
```

Run the fast simulator smoke test:

```bash
uv run python source/test.py
```

Run the automated test suites with `just` or `uv run pytest`:

| Suite | Command | What it checks |
| --- | --- | --- |
| All tests | `just test` (or `uv run pytest`) | Both software pipeline and physics validation suites. |
| Software pipeline | `just test-pipeline` | Config parsing, warm starts, optimizer/worker behavior, and saved artifacts. |
| Physics validation | `just test-physics` | Pulse definitions, calibrated reference drive, initial populations, and numerical invariants. |

---

## Friendly Commands (`just`)

The [justfile](justfile) provides convenient shortcuts for daily work. View the full manual anytime with:

```bash
just manual
```

Common workflows:

```bash
# List saved runs or show the 10 most recent runs
just list-runs
just latest_data 10

# Inspect, audit across cutoffs, or benchmark a specific saved run
just plot continue_abc_C_pop32_150ns-20261212T090634Z -- --population-cutoff 20
just audit continue_abc_C_pop32_150ns-20261212T090634Z -- --cutoffs 20 40
just benchmark continue_abc_C_pop32_150ns-20261212T090634Z -- --repetitions 3 --warmups 1

# Profile a saved solve or the full CMA-ES runner with checkpoints
just profile solve flux_150ns_dimtest_40_4939854
just profile loop -- --full-physics --generations 2 --popsize 4 --workers 1 --initialization piecewise_lstsq

# Interactive fzf helpers (requires fzf; batcat optional for `just manual`)
just ez_plot --population-cutoff 20
just ez_cutoff_audit
just ez_benchmark_run
```

---

## Running Optimizations

Run an inexpensive smoke optimization:

```bash
uv run python main/run_cmaes.py
```

Pass `--full-physics` when running at the configured cutoff (20) and time grid (500 steps):

```bash
just run -- --physics-config config/device_calibrated.json --full-physics \
  --generations 5 --popsize 4 --workers 2
```

Run the fixed-charge, flux-only reference protocol:

```bash
uv run python main/run_cmaes.py \
  --physics-config config/device_calibrated.json \
  --initialization piecewise_lstsq \
  --generations 5 --popsize 4 --workers 2
```

Local experiment scripts live in [scripts/](scripts/), and cluster SLURM scripts live in [jobs_to_send/](jobs_to_send/).

---

## Repository Structure

| Path | Purpose |
| --- | --- |
| `source/simulator.py` | Active refactored fluxonium–cavity simulator (`FluxoniumResetSimulator`). |
| `source/control_initialization.py` | Physical pulse guesses and pulse-to-CMA-ES-coefficient initialization helpers. |
| `source/optimization/cmaes.py` | Reusable serial and multiprocessing CMA-ES machinery. |
| `source/audit_controls.py` | Re-evaluates saved pulses across Hilbert-space cutoffs. |
| `source/old_sim.py` / `source/test.py` | Earlier simulator (retained for comparison) and simulator smoke/timing test. |
| `main/run_cmaes.py` | CLI entry point for small smoke runs or full-physics CMA-ES campaigns. |
| `main/plot_run.py` / `main/analyze_run.py` | Plotting, pathway diagnostics, and convergence-rate analysis for saved runs. |
| `main/benchmark_simulator.py` | Timing benchmark for setup vs. `mesolve` solve overhead. |
| `main/profile_reset.py` | Function profiles for saved weights and the real serial or parallel CMA-ES runner. See [usage](commands.md#find-where-time-goes). |
| `scripts/cutoff_reliability.py` | Repeat the [three-pulse cutoff experiment](Journal/2026-12-29-profiling-and-cutoff.md) from frozen inputs or local data. |
| `config/device_calibrated.json` | Active calibrated-device and full-physics baseline config; CLI flags declare each experiment. |
| `config/legacy_configs/baseline_reset.json` | Historical pre-refactor baseline description (not a runnable simulator config). |
| `tests/` | Automated `tests/pipeline/` and `tests/physics/` suites. |
| `Journal/` | Experiment summaries and findings writeups. |
| `playzone/` | Marimo notebooks, exploratory calculations, and learning experiments. |
| `scripts/` & `jobs_to_send/` | Local experiment runners and SLURM scripts for cluster runs. |
| `References/` | Professor-provided reference code (`References/Code/`), papers, and background reading. |
| `assets/` | Curated figures embedded in this README (raw `data/` and `plot_photos/` stay gitignored). |

---

## Confirmed Findings & Notes

### Simulated Physics Findings
- **Static & calibrated spectrum:** At half flux, the audited static model gives $g \to e \approx 0.697075\text{ GHz}$ and $e \to f \approx 4.323951\text{ GHz}$. At quarter flux, calculated charge matrix elements closely match the stored calibrated values: $|\langle e|n|f\rangle| \approx 0.3044204$ and $|\langle g|n|f\rangle| \approx 0.3748523$.
- **Interaction neighborhood:** At $0.25\,\Phi_0$, the bare $g \to f$ transition is ~31.23 MHz detuned from the configured cavity frequency, and the coupled spectrum shows the expected avoided crossing between $|f,0\rangle$- and $|g,1\rangle$-dominated states.

### Model Behavior & Code Findings
- **Cutoff behavior:** Cutoff 8 is only for fast pipeline smoke checks (not physically accurate). Use 13 for coarse screening and 20 for the standard baseline. In a [three-pulse audit](Journal/2026-12-29-profiling-and-cutoff.md#cutoff-result), the maximum absolute shift from 40 was 0.00207 at 13 and 0.0000204 at 20. The largest shift at 20 came from the middle-quality pulse. Recheck small gains and borderline scores at higher cutoffs.
- **Joint optimization scaling:** Earlier joint flux + charge runs struggled because of coordinate scaling, not because joint control doesn't work. In the 150 ns A/B/C comparison (`Journal/2026-12-11-ABC-joint-experiment.md`), scaling flux steps relative to charge steps (`flux_scale = 0.25`, `charge_scale = 1.0`) beat both naive joint (`0.995657`) and charge-only (`0.995930`) at 9,601 evaluations (`0.996873`), and continued to `0.997539` with warm-start continuation.

## Performance findings

- A [150 ns cutoff-20 profile](Journal/2026-12-29-profiling-and-cutoff.md#profiling-results) spent 35.614 of 35.620 serial generation seconds evaluating candidates. Integration dominated the solve. The two-worker profile measures time waiting for the population, including worker computation.
- Caching static operators and using sparse operators improves objective-evaluation speed.
- Using qutip's Cython string formulation for hamiltonian construction seemed to *deter* performance somewhat.


Explore the interactive static-model audit notebook in [playzone/fluxonium_audit.py](playzone/fluxonium_audit.py):

```bash
uv run marimo edit playzone/fluxonium_audit.py
```
