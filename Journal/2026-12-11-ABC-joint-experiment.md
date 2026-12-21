# ABC joint experiment findings!

We ran this experiment from the same saved flux form!


```
## Next priority: fair joint-control refinement

**Question:** Does joint flux-plus-charge CMA-ES fail because joint control is
intrinsically difficult, or because our initial parameter scaling/search setup
is poor?

Start all arms from the same saved 150-ns reference flux waveform, with the calibrated charge drive and cutoff 20.
Use the same total **objective-evaluation** budget, not merely the same number
of generations.

- [x] **A. Charge-only refinement** — hold the saved flux waveform fixed;
  optimize 20 calibrated charge-correction coefficients. This is the positive
  control; the earlier result reached about 0.995930.
- [x] **B. Naive joint refinement** — activate 40 flux + 20 charge
  coefficients from that same physical starting pulse, using one shared CMA-ES
  scale. This establishes the cost of the current parameterization.
- [x] **C. Scaled joint refinement** — same as B, but use independent initial
  flux and charge coordinate scales chosen from physical waveform RMS changes.
  This is the main engineering test.

Interpretation:

- If C beats B and approaches A, scaling/initialization was the major issue. -> CONCLUSION!! 
- If A remains better than C, staged optimization matches the conditional
  physics better than one-shot joint CMA-ES.
- If none improve from the reference pulse, investigate charge-basis limits or
  a local gradient/SPSA method before adding more CMA-ES complexity.


```

Findings: 

Indeed, it seems scaling *was* the issue! Our scaled run did the best, B did not improve at all, and A improved marginally.
