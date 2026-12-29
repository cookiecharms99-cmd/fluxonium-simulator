# Where does reset optimization spend time, and when does cutoff matter?

## Plan written before the runs

1. Trace the existing benchmark, CMA-ES loop, simulator and audit. Identify which saved 150 ns controls can be replayed with the same calibration, protocol and solver settings.
2. Build a repeatable profiling suite for a saved candidate and a short seeded optimization. Separate initialization, pulse construction, Hamiltonian setup, integration, optimizer work and waiting where measurable. Inspect a function profile to explain the biggest costs. Keep profiled timings separate from ordinary wall time. Verify the profile reproduces ordinary scores.
3. Run the suite first. Use measured timings to explain where the main loop stalls and what to investigate next. Keep the physics unchanged.
4. Test reliability of the objective f = P(g,0) with three frozen pulses, one seeded random draw, a decent saved pulse and a high-scoring saved pulse. Select by existing scores before inspecting cutoff shifts. Match duration, drive, calibration, initial mixture, cavity, time grid and solver settings. Change only fluxonium LC cutoff. Compare 13 and 20 to 40 and check an intermediate high cutoff. Treat 40 as a numerical reference. Check solver precision where it could affect the conclusion.
5. Report signed and absolute population changes, ranking and whether lower quality consistently predicts greater cutoff sensitivity. A three-pulse comparison is exploratory. Save inputs, seeds, settings, counts, runtimes and results. Run both test suites and update the project handoff.

## Experiment design

I selected three saved coefficient vectors by their recorded cutoff-20 scores before running the sweep. This keeps the sample on the 40-flux-coefficient reference protocol. The two better pulses share a starting point, so these are three examples and only two independent starting shapes.

| Pulse | Run under `data/output/cmaes/` | Weights | Seed | Recorded P(g,0) |
| --- | --- | --- | ---: | ---: |
| Random | `flux_only_40D_search_20261201T071412Z` | initial | 1234 | 0.471033375 |
| Decent | `flux_150ns_dimtest_40_4939854` | initial, piecewise least-squares fit | 40 | 0.931547096 |
| Good | `flux_150ns_dimtest_40_4939854` | best, after 4,801 evaluations | 40 | 0.995444271 |

The random weights exactly match the runner's seeded normal draw with standard deviation 0.1. The piecewise initialization itself is deterministic. I checked the file hashes, calibrated device settings, sampled times, fixed charge drive and saved best waveform. The [frozen inputs](2026-12-29/inputs.json) include all 120 coefficients so the experiment can be repeated without the original run directories.

Every pulse lasts 150 ns with 500 sample points, half-flux endpoints and the same calibrated charge tone. The starting state is the 50/50 incoherent mixture of idle |g,0⟩ and |e,0⟩. The cavity retains Fock states 0 and 1 with the same decay operator. Changing the fixed LC cutoff rebuilds the fluxonium operators, initial states and idle projector at that cutoff. The cycles/ns versus radians/ns convention remains unresolved. All runs preserve the stored values, so this comparison only tests numerical consistency within that convention.

I used QuTiP mesolve with SciPy ZVODE Adams and a 20,000-step limit per output interval. Standard absolute and relative tolerances were 1e-8 and 1e-6. The independent precision check used 1e-10 and 1e-8 at every cutoff. A signed shift is P_N(g,0) − P_40(g,0) at the same precision. Positive shifts overstate reset success relative to 40. The magnitude is also the absolute change in the loss 1 − P(g,0).

## Profiling method

The laptop has an Intel Core i5-1235U. Each process uses one numerical library thread. Timings exclude module imports in the parent. The saved-pulse benchmark used the good pulse at cutoff 20. One warmup and three timed repetitions per mode gave medians of 2.47 ms for construction, 3.819 s for a cached solve and 4.001 s for construction plus solve. Those are separate samples. Subtracting the two solve medians would substantially overestimate setup cost. There were eight solves including warmups.

A separate fresh replay gave P(g,0) = 0.9954442714148741 with and without profiling. The 500 samples specify when to record results. Between samples the adaptive solver repeatedly evaluates the master equation. At cutoff 20, the 40-dimensional system has 1,600 density-matrix entries. At cutoff 40 it has 6,400. Each derivative evaluation applies the generator of the open-system dynamics to that state. The profiler sees QuTiP's SciPy callback, including native work inside it. It cannot determine the cost of each compiled operation inside that callback.

For the actual runner I used the piecewise center, seed 1234, fixed sigma 0.01, two generations of four candidates and the same reference settings. This gives nine budgeted evaluations, including the center, plus one independent reproduction. The loop includes generation checkpoints. Both the center and reproduction remain serial with two workers.

## Cutoff result

**Worse pulses did not consistently need a larger cutoff.** The ranking stayed good > decent > random at every cutoff and both tolerance settings. Which pulse moved most depended on the cutoff.

| Pulse | P₁₃ | P₂₀ | P₃₀ | P₄₀ |
| --- | ---: | ---: | ---: | ---: |
| Random | 0.468974196 | 0.471033375 | 0.471043505 | 0.471042428 |
| Decent | 0.932871809 | 0.931547096 | 0.931526761 | 0.931526697 |
| Good | 0.994879616 | 0.995444271 | 0.995445169 | 0.995445169 |

All three standard cutoff-20 scores exactly reproduced their saved values. Signed changes below use the unrounded results. The last column shows how much the cutoff-13 discrepancy matters compared with the reset error still left at 40.

| Pulse | P₁₃ − P₄₀ | P₂₀ − P₄₀ | P₃₀ − P₄₀ | Absolute 13 shift / (1 − P₄₀) |
| --- | ---: | ---: | ---: | ---: |
| Random | −2.068e-3 | −9.053e-6 | +1.077e-6 | 0.39% |
| Decent | +1.345e-3 | +2.040e-5 | +6.482e-8 | 1.96% |
| Good | −5.656e-4 | −8.978e-7 | +2.097e-10 | 12.42% |

- At 13 the worst pulse had the largest absolute shift, but the good pulse's smaller shift was a much larger fraction of its remaining error. For example, a 0.995 threshold would reject the good pulse at 13 and accept it at 40.
- At 20 the decent pulse was about 2.25 times as sensitive as the random pulse. Tightening tolerances gave signed shifts of −8.972e-6, +2.048e-5 and −8.976e-7 for random, decent and good. The ordering survives the precision check.
- At 30 all three absolute shifts were below 1.1e-6. The good pulse's tiny shift moved from 2.1e-10 to 1.4e-9 on tightening. Treat it as unresolved at that scale. Cutoff 40 is a comparison point, with no claim of exact convergence.

### Why might pulse quality be a weak predictor?

In the tight cutoff-40 trajectories, the peak probability in LC indices 20–39, summed over both photon states, was 4.76e-7 for random, 6.14e-7 for decent and 1.06e-6 for good. The good pulse visited that sector most yet had the smallest final score shift at 20. This measurement uses the 500 output times and can miss peaks between them. It measures LC basis weight, distinct from population in instantaneous fluxonium energy eigenstates.

A possible explanation is that truncation changes transition energies and accumulated phases. The final population can depend on when and how population moves through the reset pathway. The peak omitted probability alone does not capture that. These runs did not isolate a mechanism.

For these three pulses, cutoff 20 was adequate at an absolute resolution of 1e-4. I would recheck close calls at 30 and 40 before claiming gains of order 1e-5. To test a broader trend, sample several independent seeds at multiple stages of optimization and compare errors within each protocol and duration.

The [24 evaluations](2026-12-29/results.json) took 246.76 s with six processes, including worker startup. Per-row solve times exclude simulator construction and include concurrent resource contention. The cutoff-40 solves also recorded three extra expectations. Use the separate performance benchmark for timing comparisons.

## Profiling results

**The main loop waits for time evolution.** Across two serial generations, evaluating the eight candidates took 35.614 of 35.620 s (99.98%). Asking CMA-ES for candidates and updating it took about 2 ms combined. Both checkpoints together took 3.3 ms. Checkpoint cost can grow in longer campaigns because each write includes the whole history.

| Measurement | Time | Interpretation |
| --- | ---: | --- |
| Saved pulse, fresh simulator | 4.244 s unprofiled, 4.440 s profiled | Two independent solves with identical scores |
| Integration in that profile | 4.406 s | 99.2% of the profiled replay |
| Derivative callback in integration | 3.522 s | 43,050 calls, 79.3% of replay time |
| Serial runner, including final reproduction | 44.211 s | 43.908 s in integration across ten solves |
| Two-worker runner, including final reproduction | 30.591 s | 21.343 s inside the two population maps |
| Unprofiled serial loop from history | 35.729 s | Through the second generation, before the last checkpoint |

The serial profile used cProfile. In a preliminary two-worker run cProfile mixed pool management thread activity into the parent call stack. It reported more time in the population map than in the whole loop. The suite now uses the standard library's thread-specific profile with a wall clock for multiprocessing. That measured 21.371 s for the loop, consistent with the last pre-checkpoint timestamp at 21.354 s. The parent waits for every candidate before updating CMA-ES. Map time includes useful worker work, startup, scheduling and communication. These profiles do not separate individual workers' times. The two profiler implementations have different overhead, so these totals are diagnostic rather than a controlled speedup estimate.

The unprofiled serial, profiled serial and profiled two-worker runs produced identical generation statistics apart from time, identical best weights, and final P(g,0) = 0.9430217762413663. Fresh reproduction matched in all three cases. The original saved good pulse remains unchanged.

**Next performance experiment.** Compare integrator methods at matched settings on these pulses. Record derivative counts where available, unprofiled wall times, final scores and representative population trajectories. The measured cost of the Python optimizer and control setup leaves little room for a rewrite there. This study changed no simulator physics or solver defaults.

[Profile summaries and raw benchmark samples](2026-12-29/profiles.json) are archived alongside the audit. Local function listings and pstats files are in `local_scratch/dec29/{replay,loop,parent}/`. The [manual](../commands.md#find-where-time-goes) has the commands. The test run passed 39 pipeline and 15 physics checks. One previously skipped legacy charge-basis test remains skipped.
