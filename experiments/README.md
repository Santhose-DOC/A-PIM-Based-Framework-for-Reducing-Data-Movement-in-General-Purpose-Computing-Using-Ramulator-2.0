# ICETE 2027 correction: robotic workloads and PUM validity

These experiments augment the existing **six-workload** Python/Ramulator analysis. They do not replace or overwrite its archived CSVs.

## The scientific question

The archived baseline predicts ~1.97× PIM speedup using lower **assumed** PIM coefficients. It contains **zero** PUM commands in the six workload traces; the Python 'PIM' functions run on the host CPU. Such a result is not measured hardware acceleration.

We now separate three evidence levels:

| Level | What is checked | What is not demonstrated |
|---|---|---|
| Robotic numerical workload | Synthetic mobile-robot Kalman prediction/update, innovation, gain, Joseph covariance update, deterministic seeds, error metrics | PIM execution or PIM energy benefits |
| Mode decision | Size-dependent illustration including launch, data placement and hybrid sync costs; CPU can win small inputs | Calibrated hardware timing or power |
| Native-command diagnostic | Three different binary-voter request traces; positive `PUM_PMAJ3` sent, completed, controller received and served counts **only if the local Ramulator simulation succeeds** | Correct DRAM majority output bits, equivalent physical mapping, or legitimate CPU/PIM speedup |

The three-sensor binary majority vote is a robotic sensor-fault-tolerance **microkernel**. Its truth table is verified by independent CPU Boolean expressions for all eight input triplets. A PUM request in the official simulator is a target subarray address, not a full mapping of three input rows and the output. Accordingly **no equivalence of CPU and PUM functional execution is established** here. Never use the request-count test alone as evidence of equivalent computation.

## Run (repository root)

```bash
python -m pip install numpy
python -m unittest discover -s experiments/tests -v
python -m experiments.robotic_kalman
python -m experiments.cost_break_even
python -m experiments.sensor_vote_trace --bits 16 --out results/pum_probe
```

To try native command scheduling, install the **specific PUM-enabled Python Ramulator binding** that supports `ramulator.dram.DDR4_PUM`, `ramulator.frontend.PUMTrace` and `ramulator.controller.PUM`:

```bash
python -m experiments.sensor_vote_trace --bits 16 --out results/pum_probe --simulate
```

This command deliberately errors if the import, command support or any of four matching sent/completed/served counters is missing. It never silently substitutes fictional results. No native PUM simulation was executed in the author's ChatGPT runtime; the `ramulator` Python package was not installed there.

### Controlling experiment conditions

- Use the same Ramulator binary/build/commit, `DDR4_8Gb_x8`, `DDR4_2400R`, `rows_per_subarray=1024`, scheduler, refresh and bank configuration across the three modes.
- All modes initialise the same number of input rows; CPU reads three inputs and writes an output; abstract PUM mode emits one `PUM_PMAJ3` then reads the nominal output row; hybrid partitions positions evenly. This is a **trace-traffic diagnostic only**; CPU and PIM semantics are not proven equivalent.
- Current R/W trace lines contain no operand contents; they cannot verify storage placement, row-to-bit mapping, or the result of `PMAJ3`.
- PUM commands are intended to execute an in-DRAM Boolean function as defined by the simulator. **Do not equate a PUM command count with a verified 3-input majority over those particular input bits.**
- Save exact OS, CPU model, RAM, Python/NumPy versions, Ramulator binding version/commit, build flags, layout/mapping, repeated cycles, arrival/completion counters, value-level correctness checks, and energy model before any quantitative acceleration claim.
- For a publishable application-equivalent comparison, implement and validate a row/bit encoding against the underlying PUM operation semantics, compare identical sensor-voting output bits for every vector, and measure equivalent CPU/PUM/hybrid total cycles including initialisation, data placement, I/O and synchronization.
- `PUMTrace` is a scheduling/timing simulator and alone does not certify functional results. If a functional backend or hardware test cannot establish correctness, restrict the paper to command-level feasibility and baseline CPU results.

## Existing source

The original framework and results remain in `src/`, `results/csv/`, `results/graphs/`. The ICETE revision should label the original ~1.97× as a coefficient-dependent analytical estimate; its ordinary-workload PUM counters are zero.

## Literature / simulator reference

The official [Ramulator 2.0 repository](https://github.com/CMU-SAFARI/ramulator2) documents `PUM_AAP`, `PUM_AP`, `PUM_GB_MOV`, `PUM_LC_MOV`, `PUM_PMAJ3`, `PUM_PNOT`, and the `PUMTrace` command format. Installed fork and version still require checking locally.

**Editorial status:** experimental reproducibility improved; PUM request-level probe added, but semantically equivalent native processing, calibrated latency/energy and journal-ready end-to-end speedups remain unverified.
