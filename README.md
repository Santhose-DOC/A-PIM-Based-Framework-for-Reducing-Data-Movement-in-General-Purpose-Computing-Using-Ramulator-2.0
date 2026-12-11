# A PIM-Based Framework for Reducing Data Movement in General-Purpose Computing Using Ramulator 2.0

**Mini Project – Review 2 | Department of Artificial Intelligence and Data Science | Saveetha Engineering College**

[Project Repository](https://github.com/Santhose-DOC/A-PIM-Based-Framework-for-Reducing-Data-Movement-in-General-Purpose-Computing-Using-Ramulator-2.0)

## 1. Project Overview

Conventional computing systems repeatedly transfer operands between a processor and main memory. For data-intensive workloads, this movement can increase memory-system pressure and energy demand. **Processing-in-Memory (PIM)** is a promising approach for reducing such transfers by performing suitable operations closer to stored data.

This project implements a **Python-based workload analysis and evaluation framework** that:

- Profiles arithmetic operations and logical memory reads/writes.
- Estimates the data volume associated with six numerical workloads.
- Models the execution cost of **CPU_ONLY**, **PIM_ONLY**, and **HYBRID** strategies.
- Selects the execution mode with the lowest *estimated* cost.
- Generates conventional DRAM read/write traces and simulates them using a **Ramulator 2.0-derived PUM-enabled Python interface**.
- Exports experimental CSV files, graphs, and sensitivity-analysis results.

> **Research status:** The PIM and hybrid execution paths currently use CPU-hosted NumPy calculations with an **analytical cost model**. The six normal Ramulator workload traces issue read/write requests, **not native PUM arithmetic operations**. Reported speedups are therefore **model predictions**, not measured PIM hardware acceleration or demonstrated reductions in external memory transfers.

## 2. Problem Statement

The processor–memory separation in conventional systems introduces data-transfer overhead. The problem investigated here is how to characterize general-purpose computational workloads, estimate their memory demands, compare CPU/PIM/hybrid execution policies, and examine DRAM behavior through a reproducible simulation workflow.

### Objectives

1. Characterize operations, read counts, write counts, and logical byte traffic.
2. Support six vector and matrix workloads.
3. Compare three analytical execution strategies and validate numerical output agreement.
4. Implement a cost-based execution-mode decision engine.
5. Integrate trace-driven DRAM simulation and collect controller statistics.
6. Produce repeatable CSV results, graphs, and parameter sensitivity analysis.
7. Identify the work needed to demonstrate real PIM traffic and energy benefits.

## 3. Supported Workloads

| Workload | Operation | Default dimensions |
|---|---|---|
| Vector Addition | `A + B` | 1,000 elements |
| Vector Multiplication | `A * B` (element-wise) | 1,000 elements |
| Vector Subtraction | `A - B` | 1,000 elements |
| Reduction | `sum(A)` | 1,000 elements |
| Matrix Addition | `A + B` | 100 × 100 |
| Matrix–Vector Multiplication | `A @ x` | 100 × 100 matrix |

The default *analytical* element size is **4 bytes**. The existing numerical execution code creates NumPy arrays using its default floating-point dtype unless explicitly changed; consequently, analytical byte counts should **not** be interpreted as the actual in-memory size of those arrays.

## 4. System Architecture

```mermaid
flowchart TD
    A[Six numerical workloads] --> B[WorkloadAnalyzer]
    B --> C[DataMovementAnalyzer]
    C --> D[PIMDecisionEngine]
    D --> E[ExecutionEngine: CPU / PIM model / Hybrid]
    B --> F[RamulatorInterface: R/W trace generation]
    F --> G[DRAM simulation: DDR4_PUM / PUMTrace]
    E --> H[PerformanceEvaluator]
    C --> H
    H --> I[performance_results.csv]
    G --> J[ramulator_results.csv]
    I --> K[Graphs and sensitivity analysis]
    J --> K
```

### Main modules

| File | Purpose |
|---|---|
| `src/models.py` | Defines the `Workload` and `WorkloadAnalysis` data structures. |
| `src/workload_analyzer.py` | Counts arithmetic operations and logical reads/writes. |
| `src/data_movement_analyzer.py` | Calculates workload byte traffic and current mode comparisons. |
| `src/pim_decision_engine.py` | Chooses the least-cost execution strategy. |
| `src/execution_engine.py` | Runs CPU-hosted NumPy computations and estimates the three model costs. |
| `src/ramulator_interface.py` | Generates R/W traces and obtains DRAM simulator statistics. |
| `src/performance_evaluator.py` | Computes modelled speedups and exports per-mode performance records. |
| `src/main.py` | Runs all six workloads and exports the principal CSV files. |
| `scripts/sensitivity_analysis.py` | Tests cost-model parameter changes. |
| `scripts/generate_graphs.py` | Builds performance and DRAM-result graphs. |
| `scripts/validate_cost_model.py` | Checks costs, decisions, and numerical equivalence. |

## 5. Project Structure

```text
.
├── README.md
├── requirements.txt
├── .gitignore
├── configs/                    # Configuration files, if supplied
├── diagrams/                   # Architecture / UML diagrams, if supplied
├── docs/
│   └── research_methodology.md
├── results/
│   ├── csv/
│   │   ├── performance_results.csv
│   │   ├── ramulator_results.csv
│   │   └── sensitivity_analysis.csv
│   └── graphs/
│       ├── execution_cost_comparison.png
│       ├── modelled_speedup.png
│       ├── memory_traffic_comparison.png
│       └── ramulator_simulation_cycles.png
├── scripts/
│   ├── generate_graphs.py
│   ├── sensitivity_analysis.py
│   └── validate_cost_model.py
├── src/
│   ├── main.py
│   ├── models.py
│   ├── workload_analyzer.py
│   ├── data_movement_analyzer.py
│   ├── pim_decision_engine.py
│   ├── execution_engine.py
│   ├── ramulator_interface.py
│   └── performance_evaluator.py
├── terminal_logs/
├── tests/                      # Additional tests, if supplied
├── workloads/                  # Optional workload assets
├── test_execution.py
├── test_decision.py
├── test_hybrid.py
├── test_all_hybrid.py
└── test_ramulator_workload.py
```

Some local checkouts also have a `ramulator2/` directory. **A folder with that name does not by itself install the Python binding** required by `src/ramulator_interface.py`. Backup source files or temporary build artifacts are not part of the documented execution path.

## 6. Software and Hardware Environment

| Component | Environment used / required |
|---|---|
| Operating system | Ubuntu Linux (project development environment) |
| Programming language | Python 3 (Python 3.10 documented in project methodology) |
| Numerical calculations | NumPy |
| Plots | Matplotlib |
| Simulation | Compatible Ramulator-derived `ramulator` Python binding with PUM interfaces |
| DRAM organization | `DDR4_8Gb_x8` |
| DRAM timing preset | `DDR4_2400R` |
| DRAM model | `DDR4_PUM`, 1 rank, 1,024 rows per subarray |
| Simulator frontend/controller | `PUMTrace` / `PUM` |
| Hardware | Linux development laptop; physical PIM hardware not required |

**Important compatibility note:** This project's `ramulator_interface.py` directly imports `ramulator` and expects `ramulator.dram.DDR4_PUM`, `ramulator.frontend.PUMTrace`, and `ramulator.controller.PUM`. A standard upstream Ramulator 2.0 command-line build or an arbitrary PyPI package may **not** expose these Python classes. Use the compatible binding/fork configured in the original project environment. The exact binding build and revision should be documented for fully reproducible installation.

The upstream project is available at [CMU-SAFARI/ramulator2](https://github.com/CMU-SAFARI/ramulator2), but upstream installation alone is **not guaranteed** to satisfy the modified Python API used here.

## 7. Installation and Setup

From the **repository root** in Ubuntu:

```bash
git clone https://github.com/Santhose-DOC/A-PIM-Based-Framework-for-Reducing-Data-Movement-in-General-Purpose-Computing-Using-Ramulator-2.0.git
cd A-PIM-Based-Framework-for-Reducing-Data-Movement-in-General-Purpose-Computing-Using-Ramulator-2.0

python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

For the Python-only modules and graph generation, **NumPy** and **Matplotlib** are needed. If they are not listed in your `requirements.txt`, install them and update that file:

```bash
python -m pip install numpy matplotlib
```

Before running the complete pipeline, verify that your active Python environment can load the compatible Ramulator binding:

```bash
python -c "import ramulator; print('ramulator import successful')"
```

A successful import is only the first check: the binding must also implement the specific PUM interfaces listed above. Without that binding, run the CPU-hosted numerical tests first; the complete pipeline and `test_ramulator_workload.py` will not run.

## 8. How to Run the Project

Execute the following commands from the repository root, using the Python environment with the compatible Ramulator binding.

### Run all six workloads and DRAM simulations

```bash
python -m src.main
```

The program reports workload profiling, memory traffic, cost-based mode selection, execution results, DRAM statistics, and then saves:

- `results/csv/performance_results.csv`
- `results/csv/ramulator_results.csv`

### Generate the four result graphs

```bash
python -m scripts.generate_graphs
```

This script reads the two existing CSV files above and saves four PNG images in `results/graphs/`.

### Run sensitivity analysis

```bash
python -m scripts.sensitivity_analysis
```

This writes `results/csv/sensitivity_analysis.csv`.

### Validate the cost model

```bash
python -m scripts.validate_cost_model
```

## 9. Testing

Run the source-level tests from the repository root:

```bash
python test_execution.py
python test_decision.py
python test_hybrid.py
python test_all_hybrid.py
python -m scripts.validate_cost_model
```

These cover numerical result equivalence, selected execution costs, hybrid partition handling, and all six supported operations.

Run the simulation integration test only after the required Ramulator binding has been installed:

```bash
python test_ramulator_workload.py
```

For the default vector-addition case, the expected *generated trace* contains **3,000 read/write requests plus one `FENCE` line**. Successful simulation also depends on a compatible DRAM configuration and binding.

## 10. Analytical Execution Cost Model

The implementation uses illustrative, **uncalibrated arbitrary cost units**. Let:

- `O` = number of arithmetic operations.
- `B` = total estimated logical read/write bytes.
- `O_CPU`, `O_PIM` = arithmetic operations allocated to each hybrid partition.

Then the nominal equations are:

```text
CPU_cost    = O × 1.0 + B × 0.010
PIM_cost    = O × 0.5 + B × 0.006
HYBRID_cost = O_CPU × 1.0 + O_PIM × 0.5
              + B × 0.006 + B × 0.002 + 100
```

The hybrid CPU fraction is `0.5` by default. Reduction workloads may include an additional modelled operation to combine partition results. The decision engine selects the mode with the minimum analytical cost; **it does not predict measured wall-clock time from calibrated hardware parameters**.

## 11. Experimental Results

The checked-in baseline experiment files contain **18 execution-mode rows (6 workloads × 3 modes)**, **6 workload-level Ramulator records**, and **126 sensitivity-analysis records**.

### Baseline workload results

| Workload | Logical traffic (bytes) | CPU cost | PIM-model cost | Hybrid cost | PIM-model speedup | DRAM cycles |
|---|---:|---:|---:|---:|---:|---:|
| Vector Addition | 12,000 | 1,120.00 | 572.00 | 946.00 | 1.958× | 23,723 |
| Vector Multiplication | 12,000 | 1,120.00 | 572.00 | 946.00 | 1.958× | 23,723 |
| Vector Subtraction | 12,000 | 1,120.00 | 572.00 | 946.00 | 1.958× | 23,723 |
| Reduction | 4,004 | 1,039.04 | 523.52 | 881.53 | 1.985× | 6,031 |
| Matrix Addition | 120,000 | 11,200.00 | 5,720.00 | 8,560.00 | 1.958× | 240,248 |
| Matrix–Vector Multiplication | 40,800 | 20,308.00 | 10,194.80 | 15,351.40 | 1.992× | 64,289 |

**Mean modelled speedup over the six workloads:**

- **CPU_ONLY:** 1.000× (baseline)
- **PIM_ONLY:** approximately **1.968×**
- **HYBRID:** approximately **1.227×**

Under the default coefficients, `PIM_ONLY` is the analytically selected minimum-cost mode for all six workloads.

**Interpretation:** These speedups are ratios of **analytical cost values**, not hardware measurements. Ramulator records **one conventional DRAM read/write trace per workload**, rather than separate CPU/PIM/hybrid traces; its cycle counts therefore cannot establish a mode-specific hardware speedup.

### Modelled execution cost

![Modelled execution costs](results/graphs/execution_cost_comparison.png)

### Modelled relative speedup

![Modelled speedup comparison](results/graphs/modelled_speedup.png)

### Logical workload memory traffic

![Logical memory traffic](results/graphs/memory_traffic_comparison.png)

### Ramulator DRAM simulation cycles

![Ramulator simulation cycles](results/graphs/ramulator_simulation_cycles.png)

### Sensitivity analysis

The experiment includes **21 model-parameter scenarios across six workloads**, resulting in **126 records**. It changes PIM compute-cost multipliers, PIM memory cost, hybrid CPU partition ratios, and synchronization overhead. In the supplied CSV, all 126 scenarios select `PIM_ONLY`. This outcome reflects the tested ranges and model assumptions, rather than a universal claim about PIM systems.

## 12. Current Limitations and Research Integrity

- **No demonstrated external data-movement reduction:** `DataMovementAnalyzer.compare_modes()` currently reports **equal logical byte traffic** for CPU_ONLY, PIM_ONLY, and HYBRID. The mode-specific reduction under this metric is **0%**.
- **No native workload-level PUM computation:** The normal six-workload traces use `R`, `W`, and `FENCE`; their native PUM operation counters are **zero**. The separate `run_sample_simulation()` method includes a `PUM_AAP` example, but it is not used as the computational path for the reported workloads.
- **No physical PIM speedup or energy measurement:** The PIM and hybrid paths compute with NumPy on the host CPU. Performance advantages follow assumed cost coefficients.
- **Trace limitations:** The existing experiment models one DRAM trace per workload, not a distinct memory-traffic trace for each execution mode.
- **Data type consistency:** The default analytical element size is 4 bytes while the existing NumPy constructors use their default dtype; these assumptions should be aligned in future experiments.
- **Reproducibility:** Pin Python dependencies, record the exact Ramulator binding/fork and build instructions, and document the development machine's specifications.

## 13. Future Enhancements

1. Generate distinct CPU-only, PIM-only, and hybrid memory traces, separating host–DRAM transfers from internal DRAM activity.
2. Implement and validate supported native PUM operations and accurate data placement.
3. Calibrate execution and transfer-cost coefficients against validated simulation or hardware evidence.
4. Add explicit energy models and compare energy per operation and per workload.
5. Investigate dynamic workload-aware scheduling and adaptive CPU/PIM partitioning.
6. Expand workloads and strengthen automated, repeatable benchmarking.
7. Document the simulator build, environment versions, and full setup in a reproducible deployment guide.

## 14. Literature Survey and References

The project was informed by three selected studies:

1. Y. Zhao *et al.*, **“Tradeoff Performance and Energy Efficiency by Optimizing the Data Flow for PIM Architectures,”** 2025 — weight-stationary, input-stationary, and hybrid dataflow strategies.
2. H. Luo *et al.*, **“Ramulator 2.0: A Modern, Modular, and Extensible DRAM Simulator,”** 2024 — modular simulation of DRAM memory systems.
3. M. Zhang *et al.*, **“GraphP: Reducing Communication for PIM-based Graph Processing with Efficient Data Partition,”** 2018 — graph partitioning and cross-cube communication reduction.

**Additional documentation:** [Research Methodology](docs/research_methodology.md).

## 15. Academic Submission

Prepared for **Mini Project (Review 2)**, Department of Artificial Intelligence and Data Science, Saveetha Engineering College, Chennai.

**Repository owner:** [Santhose-DOC](https://github.com/Santhose-DOC)

This repository is intended for academic research and Review 2 project evaluation. Add the approved team information, mentor details, and final project-report link before submission. Third-party simulator code remains subject to its own license.
