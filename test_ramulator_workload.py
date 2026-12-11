
from src.models import Workload
from src.ramulator_interface import RamulatorInterface


interface = RamulatorInterface()

workload = Workload(
    name="Vector Addition",
    operation="vector_add",
    dimensions=(1000,),
    element_size_bytes=4
)

print("\n===== WORKLOAD TRACE GENERATION =====")

trace = interface.generate_workload_trace(workload)

print("Workload:", workload.name)
print("Total Trace Lines:", len(trace))
print("Memory Requests:", len(trace) - 1)

print("\nFirst 6 Trace Entries:")

for line in trace[:6]:
    print(line)

print("\nLast Trace Entry:")
print(trace[-1])

print("\n===== RAMULATOR WORKLOAD SIMULATION =====")

results = interface.run_workload(workload)

print("Trace Requests:", results["trace_request_count"])
print("Trace Lines:", results["trace_line_count"])

print("\nFrontend Statistics:")
print(results["frontend"])

print("\nController Statistics:")
print(results["controller"])

print("\nWorkload simulation completed.")

