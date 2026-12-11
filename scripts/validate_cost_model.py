
from src.models import Workload
from src.execution_engine import ExecutionEngine
from src.pim_decision_engine import PIMDecisionEngine


# ==========================================
# INITIALIZE FRAMEWORK COMPONENTS
# ==========================================

engine = ExecutionEngine()

decision_engine = PIMDecisionEngine(engine)


# ==========================================
# DEFINE SIX WORKLOADS
# ==========================================

workloads = [

    Workload(
        "Vector Addition",
        "vector_add",
        (1000,)
    ),

    Workload(
        "Vector Multiplication",
        "vector_mul",
        (1000,)
    ),

    Workload(
        "Vector Subtraction",
        "vector_sub",
        (1000,)
    ),

    Workload(
        "Reduction",
        "reduction",
        (1000,)
    ),

    Workload(
        "Matrix Addition",
        "matrix_add",
        (100, 100)
    ),

    Workload(
        "Matrix Vector Multiplication",
        "matrix_vector_mul",
        (100, 100)
    )

]


# ==========================================
# DISPLAY MODEL PARAMETERS
# ==========================================

print("\n===== COST MODEL PARAMETERS =====")

print(
    "CPU Compute Cost:",
    engine.cpu_compute_time_per_op
)

print(
    "PIM Compute Cost:",
    engine.pim_compute_time_per_op
)

print(
    "CPU Memory Cost:",
    engine.cpu_memory_time_per_byte
)

print(
    "PIM Memory Cost:",
    engine.pim_memory_time_per_byte
)

print(
    "Transfer Cost:",
    engine.transfer_time_per_byte
)

print(
    "Synchronization Overhead:",
    engine.sync_overhead
)

print(
    "Hybrid CPU Ratio:",
    engine.hybrid_cpu_ratio
)


# ==========================================
# VALIDATE ALL WORKLOADS
# ==========================================

print("\n===== COST MODEL VALIDATION =====")

for workload in workloads:

    print("\n----------------------------------")

    print("Workload:", workload.name)

    cpu_result, cpu_cost = engine.execute_cpu(
        workload
    )

    pim_result, pim_cost = engine.execute_pim(
        workload
    )

    hybrid_result, hybrid_cost = engine.execute_hybrid(
        workload
    )

    costs = {
        "CPU_ONLY": cpu_cost,
        "PIM_ONLY": pim_cost,
        "HYBRID": hybrid_cost
    }

    # Validate numerical outputs
    import numpy as np

    assert np.allclose(
        cpu_result,
        pim_result
    ), "CPU and PIM-model outputs differ"

    assert np.allclose(
        cpu_result,
        hybrid_result
    ), "CPU and Hybrid outputs differ"

    # Validate decision
    decision = decision_engine.decide(workload)

    expected_mode = min(
        costs,
        key=costs.get
    )

    assert (
        decision["selected_mode"] == expected_mode
    ), "Decision engine selected an unexpected mode"

    print("\nExecution Costs:")

    for mode, cost in costs.items():

        print(mode, ":", cost)

    print(
        "\nSelected Mode:",
        decision["selected_mode"]
    )

    print("Output Validation: PASSED")

    print("Decision Validation: PASSED")


print("\n==================================")

print("ALL COST MODEL TESTS PASSED")

print("==================================")

