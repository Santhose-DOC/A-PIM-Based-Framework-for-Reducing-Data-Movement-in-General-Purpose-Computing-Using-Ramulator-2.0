
import csv
import json
from pathlib import Path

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

        self.execution_engine = ExecutionEngine()

        self.decision_engine = PIMDecisionEngine(
            self.execution_engine
        )

        self.ramulator_interface = RamulatorInterface()

        self.performance_evaluator = PerformanceEvaluator()

        self.ramulator_results = []

    # ==========================================
    # RUN ONE WORKLOAD
    # ==========================================

    def run(self, workload):

        print("\n")
        print("=" * 60)
        print("WORKLOAD:", workload.name)
        print("=" * 60)

        # 1. Workload analysis

        analysis = self.workload_analyzer.analyze(workload)

        print("\n===== WORKLOAD ANALYSIS =====")

        print("Operation:", analysis.operation)
        print("Total Elements:", analysis.total_elements)
        print("Read Elements:", analysis.read_elements)
        print("Write Elements:", analysis.write_elements)
        print("Arithmetic Operations:", analysis.arithmetic_operations)
        print("Read Bytes:", analysis.read_bytes)
        print("Write Bytes:", analysis.write_bytes)
        print(
            "Total Data Movement:",
            analysis.total_data_movement_bytes,
            "bytes"
        )

        # 2. Data movement analysis

        movement = self.data_movement_analyzer.analyze(
            analysis
        )

        traffic = self.data_movement_analyzer.compare_modes(
            analysis
        )

        print("\n===== DATA MOVEMENT ANALYSIS =====")

        print("Read Traffic:", movement["read_bytes"], "bytes")
        print("Write Traffic:", movement["write_bytes"], "bytes")
        print("Total Traffic:", movement["total_bytes"], "bytes")

        for mode, value in traffic.items():

            print(mode, ":", value, "bytes")

        # 3. PIM decision engine

        decision = self.decision_engine.decide(workload)

        print("\n===== EXECUTION DECISION =====")

        for mode, cost in decision["estimated_costs"].items():

            print(mode, "Cost:", cost)

        print(
            "Selected Execution Mode:",
            decision["selected_mode"]
        )

        # 4. Execute all three modes

        execution_results = {}

        print("\n===== EXECUTION RESULTS =====")

        for mode in [
            "CPU_ONLY",
            "PIM_ONLY",
            "HYBRID"
        ]:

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

        # 5. Ramulator 2.0 simulation

        print("\n===== RAMULATOR 2.0 SIMULATION =====")

        ramulator_result = self.ramulator_interface.run_workload(
            workload
        )

        print(
            "Trace Requests:",
            ramulator_result["trace_request_count"]
        )

        print(
            "Trace Lines:",
            ramulator_result["trace_line_count"]
        )

        print(
            "Frontend Statistics:",
            ramulator_result["frontend"]
        )

        print(
            "Controller Statistics:",
            ramulator_result["controller"]
        )

        self.ramulator_results.append({

            "workload": workload.name,

            "trace_request_count":
                ramulator_result["trace_request_count"],

            "trace_line_count":
                ramulator_result["trace_line_count"],

            "frontend_stats":
                json.dumps(
                    ramulator_result["frontend"],
                    default=str
                ),

            "controller_stats":
                json.dumps(
                    ramulator_result["controller"],
                    default=str
                )

        })

        # 6. Performance evaluation

        evaluation = self.performance_evaluator.evaluate(
            workload.name,
            execution_results,
            traffic
        )

        self.performance_evaluator.display_results(
            evaluation
        )

    # ==========================================
    # RUN ALL SIX WORKLOADS
    # ==========================================

    def run_all(self):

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

        print("\n")
        print("#" * 60)
        print("PIM-BASED FRAMEWORK")
        print("ALL SIX WORKLOADS")
        print("#" * 60)

        # Run every workload

        for workload in workloads:

            self.run(workload)

        # Save performance results

        self.performance_evaluator.save_csv(
            "results/csv/performance_results.csv"
        )

        # Save Ramulator results

        self.save_ramulator_csv()

        print("\n")
        print("=" * 60)
        print("ALL WORKLOADS COMPLETED SUCCESSFULLY")
        print("=" * 60)

    # ==========================================
    # SAVE RAMULATOR RESULTS
    # ==========================================

    def save_ramulator_csv(self):

        path = Path(
            "results/csv/ramulator_results.csv"
        )

        path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        if not self.ramulator_results:

            print("No Ramulator results available.")

            return

        with path.open(
            mode="w",
            newline=""
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=[
                    "workload",
                    "trace_request_count",
                    "trace_line_count",
                    "frontend_stats",
                    "controller_stats"
                ]
            )

            writer.writeheader()

            writer.writerows(
                self.ramulator_results
            )

        print(
            "\nRamulator results saved to:",
            path
        )


# ==========================================
# MAIN PROGRAM
# ==========================================

if __name__ == "__main__":

    framework = PIMFramework()

    framework.run_all()

