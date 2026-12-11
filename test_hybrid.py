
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

cpu = engine.execute(workload, "CPU_ONLY")
pim = engine.execute(workload, "PIM_ONLY")
hybrid = engine.execute(workload, "HYBRID")

print("\n===== HYBRID PARTITION TEST =====")

print("CPU first 5:", cpu["result"][:5])
print("PIM first 5:", pim["result"][:5])
print("HYBRID first 5:", hybrid["result"][:5])

print("\nHybrid output size:", len(hybrid["result"]))

print("\n===== VALIDATION =====")

assert len(hybrid["result"]) == 1000

assert np.allclose(
    cpu["result"],
    hybrid["result"]
)

assert np.allclose(
    pim["result"],
    hybrid["result"]
)

print("Hybrid partition result is correct.")
print("All three execution modes produce equivalent results.")

