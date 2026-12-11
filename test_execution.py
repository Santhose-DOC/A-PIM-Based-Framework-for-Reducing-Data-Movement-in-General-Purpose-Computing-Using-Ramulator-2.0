
import numpy as np

from src.models import Workload
from src.execution_engine import ExecutionEngine


engine = ExecutionEngine()

workload = Workload(
    name="Vector Addition",
    operation="vector_add",
    dimensions=(1000,),
    element_size_bytes=4
)

results = {}

for mode in ["CPU_ONLY", "PIM_ONLY", "HYBRID"]:

    output = engine.execute(workload, mode)

    results[mode] = output["result"]

    print("\nMode:", mode)
    print("First 5 Results:", output["result"][:5])
    print(
        "Measured Python Time:",
        output["measured_python_time_seconds"]
    )
    print(
        "Modelled Execution Cost:",
        output["modelled_execution_cost"]
    )

print("\n===== RESULT VALIDATION =====")

assert np.allclose(results["CPU_ONLY"], results["PIM_ONLY"])
assert np.allclose(results["CPU_ONLY"], results["HYBRID"])

print("All three modes produce equivalent results.")
