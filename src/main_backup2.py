
from src.models import Workload
from src.workload_analyzer import WorkloadAnalyzer
from src.data_movement_analyzer import DataMovementAnalyzer
from src.pim_decision_engine import PIMDecisionEngine
from src.execution_engine import ExecutionEngine
from src.ramulator_interface import RamulatorInterface
from src.performance_evaluator import PerformanceEvaluator


class PIMFramework:

    def __init__(self):

        self.workload_analyzer = WorkloadAnalyzer()
        self.data_movement_analyzer = DataMovementAnalyzer()
        self.decision_engine = PIMDecisionEngine()
        self.execution_engine = ExecutionEngine()
        self.ramulator_interface = RamulatorInterface()
        self.performance_evaluator = PerformanceEvaluator()

    def run(self, workload):

        print("\n===================================")
        print(" PIM-BASED COMPUTING FRAMEWORK")
        print("===================================")

        # 1. Workload Analysis
        print("\n[1] WORKLOAD ANALYSIS")

        analysis = self.workload_analyzer.analyze(workload)

        print("Workload:", analysis.name)
        print("Operation:", analysis.operation)
        print("Total Elements:", analysis.total_elements)
        print("Read Elements:", analysis.read_elements)
        print("Write Elements:", analysis.write_elements)
        print("Arithmetic Operations:", analysis.arithmetic_operations)

        # 2. Data Movement Analysis
        print("\n[2] DATA MOVEMENT ANALYSIS")

        movement = self.data_movement_analyzer.analyze(analysis)

        print("Read Bytes:", movement["read_bytes"])
        print("Write Bytes:", movement["write_bytes"])
        print("Total Bytes:", movement["total_bytes"])

        # 3. Execution Mode Traffic
        print("\n[3] EXECUTION MODE TRAFFIC")

        traffic = self.data_movement_analyzer.compare_modes(analysis)

        for mode, value in traffic.items():
            print(mode, ":", value, "bytes")

        # 4. PIM Decision Engine
        print("\n[4] PIM DECISION ENGINE")

        decision = self.decision_engine.decide(
            analysis,
            movement
        )

        selected_mode = decision["selected_mode"]

        print("Estimated Costs:")

        for mode, cost in decision["estimated_costs"].items():
            print(mode, ":", cost)

        print("Selected Mode:", selected_mode)

        # 5. Execution Engine
        print("\n[5] EXECUTION ENGINE")

        execution_results = {}

        for mode in ["CPU_ONLY", "PIM_ONLY", "HYBRID"]:

            result = self.execution_engine.execute(
                workload,
                mode
            )

            execution_results[mode] = result

            print("\nExecution Mode:", mode)

            print(
                "Measured Python Time:",
                result["measured_python_time_seconds"],
                "seconds"
            )

            print(
                "Modelled Execution Cost:",
                result["modelled_execution_cost"]
            )

            output = result["result"]

            if hasattr(output, "__getitem__") and not isinstance(
                output, (str, bytes)
            ):
                print("First 5 Results:", output[:5])
            else:
                print("Result:", output)       
        # 6. Ramulator Simulation
        print("\n[6] RAMULATOR WORKLOAD SIMULATION")

        ramulator_results = (
            self.ramulator_interface.run_workload(workload)
        )

        print(
            "Generated Memory Requests:",
            ramulator_results["trace_request_count"]
        )

        print(
            "Trace Lines:",
            ramulator_results["trace_line_count"]
        )

        print("\nFrontend Statistics:")
        print(ramulator_results["frontend"])

        print("\nController Statistics:")
        print(ramulator_results["controller"])

        print("\nRamulator workload simulation completed.")
  
      # 7. Performance Evaluation
        print("\n[7] PERFORMANCE EVALUATION")

        evaluation = self.performance_evaluator.evaluate(
            workload.name,
            execution_results,
            traffic
        )

        self.performance_evaluator.display_results(
            evaluation
        )

        # 8. Save Results
        self.performance_evaluator.save_csv()

        print("\n===================================")
        print(" FRAMEWORK EXECUTION COMPLETED")
        print("===================================")


if __name__ == "__main__":

    framework = PIMFramework()

    workload = Workload(
        name="Vector Addition",
        operation="vector_add",
        dimensions=(1000,),
        element_size_bytes=4
    )

    framework.run(workload)

