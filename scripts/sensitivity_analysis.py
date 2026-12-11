
import csv
from pathlib import Path
from collections import Counter

from src.models import Workload
from src.execution_engine import ExecutionEngine


def create_workloads():

    return [
        Workload("Vector Addition", "vector_add", (1000,)),
        Workload("Vector Multiplication", "vector_mul", (1000,)),
        Workload("Vector Subtraction", "vector_sub", (1000,)),
        Workload("Reduction", "reduction", (1000,)),
        Workload("Matrix Addition", "matrix_add", (100, 100)),
        Workload(
            "Matrix Vector Multiplication",
            "matrix_vector_mul",
            (100, 100)
        )
    ]


def main():

    engine = ExecutionEngine()

    # Store original model parameters
    baseline = {
        "cpu_compute_time_per_op":
            engine.cpu_compute_time_per_op,

        "pim_compute_time_per_op":
            engine.pim_compute_time_per_op,

        "cpu_memory_time_per_byte":
            engine.cpu_memory_time_per_byte,

        "pim_memory_time_per_byte":
            engine.pim_memory_time_per_byte,

        "transfer_time_per_byte":
            engine.transfer_time_per_byte,

        "sync_overhead":
            engine.sync_overhead,

        "hybrid_cpu_ratio":
            engine.hybrid_cpu_ratio
    }

    workloads = create_workloads()
    results = []

    scenarios = []

    # Experiment 1: PIM compute cost
    for value in [0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0]:

        scenarios.append((
            "PIM_COMPUTE_MULTIPLIER",
            value,
            {
                "pim_compute_time_per_op":
                    baseline["pim_compute_time_per_op"] * value
            }
        ))

    # Experiment 2: PIM memory cost
    for value in [0.003, 0.006, 0.009, 0.012]:

        scenarios.append((
            "PIM_MEMORY_COST",
            value,
            {
                "pim_memory_time_per_byte": value
            }
        ))

    # Experiment 3: Hybrid CPU ratio
    for value in [0.0, 0.25, 0.5, 0.75, 1.0]:

        scenarios.append((
            "HYBRID_CPU_RATIO",
            value,
            {
                "hybrid_cpu_ratio": value
            }
        ))

    # Experiment 4: Synchronization overhead
    for value in [0, 50, 100, 200, 500]:

        scenarios.append((
            "SYNC_OVERHEAD",
            value,
            {
                "sync_overhead": value
            }
        ))

    print("\n========================================")
    print("PIM COST MODEL SENSITIVITY ANALYSIS")
    print("========================================")

    for parameter, value, changes in scenarios:

        # Reset parameters before every scenario
        for key, original_value in baseline.items():
            setattr(engine, key, original_value)

        # Apply one parameter change
        for key, new_value in changes.items():
            setattr(engine, key, new_value)

        print("\n----------------------------------------")
        print("Parameter:", parameter)
        print("Value:", value)
        print("----------------------------------------")

        for workload in workloads:

            _, cpu_cost = engine.execute_cpu(workload)
            _, pim_cost = engine.execute_pim(workload)
            _, hybrid_cost = engine.execute_hybrid(workload)

            costs = {
                "CPU_ONLY": cpu_cost,
                "PIM_ONLY": pim_cost,
                "HYBRID": hybrid_cost
            }

            selected_mode = min(
                costs,
                key=costs.get
            )

            cpu_speedup = (
                cpu_cost / cpu_cost
                if cpu_cost > 0 else 0
            )

            pim_speedup = (
                cpu_cost / pim_cost
                if pim_cost > 0 else 0
            )

            hybrid_speedup = (
                cpu_cost / hybrid_cost
                if hybrid_cost > 0 else 0
            )

            results.append({
                "parameter": parameter,
                "parameter_value": value,
                "workload": workload.name,
                "cpu_cost": cpu_cost,
                "pim_cost": pim_cost,
                "hybrid_cost": hybrid_cost,
                "selected_mode": selected_mode,
                "cpu_modelled_speedup": cpu_speedup,
                "pim_modelled_speedup": pim_speedup,
                "hybrid_modelled_speedup": hybrid_speedup
            })

            print("\nWorkload:", workload.name)
            print("CPU Cost:", cpu_cost)
            print("PIM Cost:", pim_cost)
            print("Hybrid Cost:", hybrid_cost)
            print("Selected Mode:", selected_mode)

    # Save experiment results
    path = Path(
        "results/csv/sensitivity_analysis.csv"
    )

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with path.open(
        "w",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "parameter",
                "parameter_value",
                "workload",
                "cpu_cost",
                "pim_cost",
                "hybrid_cost",
                "selected_mode",
                "cpu_modelled_speedup",
                "pim_modelled_speedup",
                "hybrid_modelled_speedup"
            ]
        )

        writer.writeheader()
        writer.writerows(results)

    # Print selection summary
    print("\n========================================")
    print("SENSITIVITY ANALYSIS SUMMARY")
    print("========================================")

    for parameter, value, _ in scenarios:

        selected = [
            row["selected_mode"]
            for row in results
            if row["parameter"] == parameter
            and row["parameter_value"] == value
        ]

        counts = Counter(selected)

        print("\nParameter:", parameter)
        print("Value:", value)
        print("Selected Modes:", dict(counts))

    print("\nTotal Experiment Records:", len(results))
    print("Results saved to:", path)
    print("\nSENSITIVITY ANALYSIS COMPLETED")


if __name__ == "__main__":
    main()
