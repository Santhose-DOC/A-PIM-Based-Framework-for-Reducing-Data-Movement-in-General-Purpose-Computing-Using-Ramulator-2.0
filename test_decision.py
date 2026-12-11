
from src.models import Workload
from src.execution_engine import ExecutionEngine
from src.pim_decision_engine import PIMDecisionEngine


execution_engine = ExecutionEngine()

decision_engine = PIMDecisionEngine(
    execution_engine
)

workload = Workload(
    name="Vector Addition",
    operation="vector_add",
    dimensions=(1000,),
    element_size_bytes=4
)

result = decision_engine.decide(workload)

print("\n===== PIM DECISION ENGINE TEST =====")

print("\nEstimated Costs:")

for mode, cost in result["estimated_costs"].items():
    print(mode, ":", cost)

print("\nSelected Mode:", result["selected_mode"])

print("\n===== VALIDATION =====")

assert result["estimated_costs"]["CPU_ONLY"] == 1120.0
assert result["estimated_costs"]["PIM_ONLY"] == 572.0
assert result["estimated_costs"]["HYBRID"] == 946.0

print("Decision engine and execution engine costs match.")
