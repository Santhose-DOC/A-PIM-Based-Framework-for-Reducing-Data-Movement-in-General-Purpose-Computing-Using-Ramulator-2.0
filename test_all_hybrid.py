
import numpy as np

from src.models import Workload
from src.execution_engine import ExecutionEngine


def main():

    engine = ExecutionEngine()

    # Define all six workloads
    workloads = [

        Workload(
            name="Vector Addition",
            operation="vector_add",
            dimensions=(1000,)
        ),

        Workload(
            name="Vector Multiplication",
            operation="vector_mul",
            dimensions=(1000,)
        ),

        Workload(
            name="Vector Subtraction",
            operation="vector_sub",
            dimensions=(1000,)
        ),

        Workload(
            name="Reduction",
            operation="reduction",
            dimensions=(1000,)
        ),

        Workload(
            name="Matrix Addition",
            operation="matrix_add",
            dimensions=(100, 100)
        ),

        Workload(
            name="Matrix Vector Multiplication",
            operation="matrix_vector_mul",
            dimensions=(100, 100)
        )

    ]

    print("\n===== ALL HYBRID WORKLOAD TESTS =====")

    # Test every workload
    for workload in workloads:

        print("\nWorkload:", workload.name)

        # Execute using all three modes
        cpu = engine.execute(
            workload,
            "CPU_ONLY"
        )

        pim = engine.execute(
            workload,
            "PIM_ONLY"
        )

        hybrid = engine.execute(
            workload,
            "HYBRID"
        )

        # Validate CPU and PIM-model results
        assert np.allclose(
            cpu["result"],
            pim["result"]
        ), "CPU and PIM-model results do not match"

        # Validate CPU and Hybrid results
        assert np.allclose(
            cpu["result"],
            hybrid["result"]
        ), "CPU and Hybrid results do not match"

        print("Output validation: PASSED")

        print(
            "Output shape:",
            np.shape(hybrid["result"])
        )

    print("\n======================================")
    print("ALL SIX HYBRID WORKLOAD TESTS PASSED")
    print("======================================")


if __name__ == "__main__":
    main()

