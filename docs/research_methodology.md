
# Research Methodology

## 1. Research Title

A PIM-Based Framework for Reducing Data Movement in General-Purpose Computing.

## 2. Introduction

Processor-in-Memory (PIM) is an architectural approach that aims to reduce data movement between the processor and main memory by supporting computation closer to memory.

In conventional computing systems, data must be transferred between the processor and memory during computation. These transfers contribute to memory traffic and can affect system performance.

This research develops a Python-based framework to analyze computational workloads, estimate data movement, model CPU-only, PIM-only and Hybrid CPU-PIM execution costs, and evaluate memory-system behavior using Ramulator 2.0.

## 3. Problem Statement

General-purpose computing workloads frequently access large amounts of data from memory.

Moving data between the processor and memory can introduce performance overhead.

The research explores a framework that analyzes workload characteristics and compares different execution approaches using a configurable cost model and memory-system simulation.

## 4. Research Objectives

1. Analyze different general-purpose computational workloads.
2. Estimate memory read and write traffic.
3. Model CPU-only, PIM-only and Hybrid execution.
4. Develop a cost-based execution decision mechanism.
5. Integrate Ramulator 2.0 for DRAM memory-system simulation.
6. Compare execution costs and memory-system statistics.
7. Perform sensitivity analysis on model parameters.

## 5. Proposed Workloads

The framework supports six workloads:

| Workload | Operation |
|---|---|
| Vector Addition | A[i] + B[i] |
| Vector Multiplication | A[i] * B[i] |
| Vector Subtraction | A[i] - B[i] |
| Reduction | Sum of vector elements |
| Matrix Addition | A[i][j] + B[i][j] |
| Matrix-Vector Multiplication | Matrix multiplied by vector |

## 6. Proposed Architecture

The framework consists of the following modules:

1. Workload Analyzer
2. Data Movement Analyzer
3. PIM Decision Engine
4. Execution Engine
5. Ramulator Interface
6. Performance Evaluator

The Workload Analyzer identifies workload characteristics and estimates the number of arithmetic operations.

The Data Movement Analyzer estimates read traffic, write traffic and total memory traffic.

The PIM Decision Engine compares estimated execution costs for the available execution modes.

The Execution Engine implements CPU-only, PIM-model and Hybrid execution paths.

The Ramulator Interface generates memory access traces and runs DRAM simulations.

The Performance Evaluator collects modelled execution costs, estimated memory traffic and simulation statistics.

## 7. Experimental Methodology

The experiments use three execution modes:

### 7.1 CPU_ONLY

The workload is calculated using NumPy in the CPU execution path. Its modelled cost is calculated using CPU compute and memory coefficients.

### 7.2 PIM_ONLY

The workload result is calculated using NumPy on the CPU, while the execution cost is calculated using the abstract PIM cost model.

This is a modelled PIM execution path, not execution on physical PIM hardware.

### 7.3 HYBRID

The workload is divided between CPU and PIM-model partitions. The framework combines the partition results and estimates compute, memory, transfer and synchronization costs.

The current implementation executes these partitions sequentially in Python. It does not demonstrate simultaneous CPU and PIM hardware execution.

## 8. Ramulator 2.0 Integration

Ramulator 2.0 is integrated to simulate DRAM memory-system behavior.

The framework generates read and write memory traces for each workload.

The configured simulation uses the DDR4_PUM memory model with the DDR4_8Gb_x8 organization and DDR4_2400R timing preset.

The PUMTrace frontend processes the generated traces.

The collected statistics include simulation cycles, read and write requests, read latency, row hits and row misses.

The current workload traces contain ordinary read and write requests. They do not issue PUM computation requests.

Therefore, Ramulator results represent DRAM memory-system simulation, not execution of the framework's arithmetic operations inside memory.

## 9. Cost Model

The framework estimates execution costs using configurable coefficients.

CPU cost:

CPU Cost = (Arithmetic Operations × CPU Compute Cost) + (Memory Traffic × CPU Memory Cost)

PIM cost:

PIM Cost = (Arithmetic Operations × PIM Compute Cost) + (Memory Traffic × PIM Memory Cost)

Hybrid cost:

Hybrid Cost = CPU Partition Compute Cost
            + PIM Partition Compute Cost
            + PIM Memory Cost
            + Transfer Cost
            + Synchronization Overhead

The reduction workload also includes a modelled partial-result combination operation when both partitions are active.

The coefficients used in the current experiments are illustrative model parameters and have not been calibrated against physical PIM hardware.

## 10. Sensitivity Analysis

A sensitivity analysis was conducted to evaluate how changes in model parameters affect estimated execution costs and execution-mode selection.

The tested parameters were:

- PIM compute-cost multiplier: 0.25 to 2.0
- PIM memory cost: 0.003 to 0.012
- Hybrid CPU ratio: 0.0 to 1.0
- Synchronization overhead: 0 to 500

The analysis tested 21 parameter scenarios across six workloads, producing 126 experiment records.

PIM_ONLY was selected in all tested scenarios.

This outcome reflects the current model coefficients and assumptions. It should not be interpreted as proof that PIM is universally faster than CPU execution.

## 11. Experimental Environment

Operating System: Ubuntu Linux

Programming Language: Python 3.10

Numerical Library: NumPy

Memory Simulator: Ramulator 2.0

DRAM Model: DDR4_PUM

DRAM Organization: DDR4_8Gb_x8

DRAM Timing: DDR4_2400R

Graph Library: Matplotlib

## 12. Result Collection

The framework generates:

- performance_results.csv
- ramulator_results.csv
- sensitivity_analysis.csv

It also generates four graphs:

- Execution Cost Comparison
- Modelled Speedup
- Memory Traffic Comparison
- Ramulator Simulation Cycles

## 13. Research Limitations

The current framework uses an abstract PIM cost model.

The PIM execution path uses NumPy on the CPU to calculate numerical results.

The Ramulator workload traces contain read and write requests but no PUM computation requests.

The model parameters are illustrative and require calibration.

The Hybrid execution path is sequential and does not represent actual parallel CPU-PIM hardware execution.

The current data movement model reports equal estimated traffic across CPU-only, PIM-only and Hybrid modes.

Consequently, the current experiments do not establish a measured reduction in memory traffic or a real hardware PIM speedup.

## 14. Conclusion

The research implements a modular framework for workload analysis, data movement estimation, execution-cost modelling, execution-mode comparison and DRAM memory-system simulation.

Six computational workloads have been implemented and tested across three execution modes.

Ramulator 2.0 successfully simulates the generated DRAM read and write traces.

The sensitivity analysis evaluates the effect of different model parameters on execution-cost estimates.

Further work is required to calibrate the model, represent actual PIM computation and validate the proposed framework against appropriate PIM hardware or validated architectural models.
