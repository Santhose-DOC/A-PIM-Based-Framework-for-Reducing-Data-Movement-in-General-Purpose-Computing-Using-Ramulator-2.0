
import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt


# ==========================================
# FILE PATHS
# ==========================================

performance_file = Path(
    "results/csv/performance_results.csv"
)

ramulator_file = Path(
    "results/csv/ramulator_results.csv"
)

output_dir = Path("results/graphs")
output_dir.mkdir(parents=True, exist_ok=True)


# ==========================================
# CHECK INPUT FILES
# ==========================================

if not performance_file.exists():
    raise FileNotFoundError(
        f"Performance CSV not found: {performance_file}"
    )

if not ramulator_file.exists():
    raise FileNotFoundError(
        f"Ramulator CSV not found: {ramulator_file}"
    )


# ==========================================
# READ PERFORMANCE CSV
# ==========================================

with performance_file.open("r", newline="") as file:

    reader = csv.DictReader(file)
    performance_data = list(reader)


# ==========================================
# READ RAMULATOR CSV
# ==========================================

with ramulator_file.open("r", newline="") as file:

    reader = csv.DictReader(file)
    ramulator_data = list(reader)


# ==========================================
# WORKLOADS AND EXECUTION MODES
# ==========================================

workloads = list(dict.fromkeys(
    row["workload"] for row in performance_data
))

modes = [
    "CPU_ONLY",
    "PIM_ONLY",
    "HYBRID"
]


# Validate expected execution modes
for workload in workloads:

    available_modes = {
        row["execution_mode"]
        for row in performance_data
        if row["workload"] == workload
    }

    if not set(modes).issubset(available_modes):
        raise ValueError(
            f"Missing execution mode for {workload}"
        )


# ==========================================
# GRAPH 1: EXECUTION COST
# LOGARITHMIC Y-AXIS
# ==========================================

cost_data = {}

for mode in modes:

    cost_data[mode] = []

    for workload in workloads:

        row = next(
            item for item in performance_data
            if item["workload"] == workload
            and item["execution_mode"] == mode
        )

        cost = float(
            row["modelled_execution_cost"]
        )

        if cost <= 0:
            raise ValueError(
                "Execution cost must be positive for log scale"
            )

        cost_data[mode].append(cost)


x = list(range(len(workloads)))
width = 0.25

plt.figure(figsize=(13, 7))

for i, mode in enumerate(modes):

    positions = [
        value + (i - 1) * width
        for value in x
    ]

    plt.bar(
        positions,
        cost_data[mode],
        width,
        label=mode
    )


# Logarithmic scale improves comparison
# between small and large workloads.
plt.yscale("log")

plt.xticks(
    x,
    workloads,
    rotation=20,
    ha="right"
)

plt.xlabel("Workloads")

plt.ylabel(
    "Modelled Execution Cost (Arbitrary Units)"
)

plt.title(
    "Modelled Execution Cost Comparison (Logarithmic Scale)"
)

plt.legend()
plt.grid(axis="y", which="both")
plt.tight_layout()

plt.savefig(
    output_dir / "execution_cost_comparison.png",
    dpi=300
)

plt.close()


# ==========================================
# GRAPH 2: MODELLED SPEEDUP
# ==========================================

speedup_data = {}

for mode in modes:

    speedup_data[mode] = []

    for workload in workloads:

        row = next(
            item for item in performance_data
            if item["workload"] == workload
            and item["execution_mode"] == mode
        )

        speedup_data[mode].append(
            float(row["modelled_speedup"])
        )


plt.figure(figsize=(13, 7))

for mode in modes:

    plt.plot(
        workloads,
        speedup_data[mode],
        marker="o",
        label=mode
    )


plt.xlabel("Workloads")
plt.ylabel("Modelled Speedup")

plt.title(
    "Modelled Speedup Comparison"
)

plt.xticks(
    rotation=20,
    ha="right"
)

plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig(
    output_dir / "modelled_speedup.png",
    dpi=300
)

plt.close()


# ==========================================
# GRAPH 3: MEMORY TRAFFIC
# ==========================================

traffic_data = []

for workload in workloads:

    row = next(
        item for item in performance_data
        if item["workload"] == workload
        and item["execution_mode"] == "CPU_ONLY"
    )

    traffic_data.append(
        float(row["memory_traffic_bytes"])
    )


plt.figure(figsize=(13, 7))

plt.bar(
    workloads,
    traffic_data
)

plt.xlabel("Workloads")

plt.ylabel(
    "Estimated Memory Traffic (Bytes)"
)

plt.title(
    "Memory Traffic Comparison"
)

plt.xticks(
    rotation=20,
    ha="right"
)

plt.tight_layout()

plt.savefig(
    output_dir / "memory_traffic_comparison.png",
    dpi=300
)

plt.close()


# ==========================================
# GRAPH 4: RAMULATOR SIMULATION CYCLES
# ==========================================

ramulator_workloads = []
simulation_cycles = []

for row in ramulator_data:

    frontend = json.loads(
        row["frontend_stats"]
    )

    cycles = int(frontend["cycles"])

    ramulator_workloads.append(
        row["workload"]
    )

    simulation_cycles.append(cycles)


plt.figure(figsize=(13, 7))

plt.bar(
    ramulator_workloads,
    simulation_cycles
)

plt.xlabel("Workloads")

plt.ylabel(
    "DRAM Simulation Cycles"
)

plt.title(
    "Ramulator 2.0 DRAM Simulation Cycles"
)

plt.xticks(
    rotation=20,
    ha="right"
)

plt.tight_layout()

plt.savefig(
    output_dir / "ramulator_simulation_cycles.png",
    dpi=300
)

plt.close()


# ==========================================
# COMPLETION
# ==========================================

print("\n===== GRAPH GENERATION COMPLETED =====")

print("\nGenerated Graphs:")

for file in sorted(output_dir.glob("*.png")):

    print(
        f"{file.name} - {file.stat().st_size / 1024:.2f} KB"
    )

print("\nAll four graphs generated successfully.")

