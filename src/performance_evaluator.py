
import csv
from pathlib import Path


class PerformanceEvaluator:

    def __init__(self):
        self.results = []

    def evaluate(
        self,
        workload_name,
        execution_results,
        movement_results
    ):

        cpu_cost = execution_results["CPU_ONLY"][
            "modelled_execution_cost"
        ]

        evaluation = {}

        for mode in ["CPU_ONLY", "PIM_ONLY", "HYBRID"]:

            result = execution_results[mode]

            python_time = result[
                "measured_python_time_seconds"
            ]

            model_cost = result[
                "modelled_execution_cost"
            ]

            memory_traffic = movement_results[mode]

            if model_cost > 0:
                speedup = cpu_cost / model_cost
            else:
                speedup = 0

            evaluation[mode] = {
                "measured_python_time_seconds": python_time,
                "modelled_execution_cost": model_cost,
                "memory_traffic_bytes": memory_traffic,
                "modelled_speedup": speedup
            }

            self.results.append({
                "workload": workload_name,
                "execution_mode": mode,
                "measured_python_time_seconds": python_time,
                "modelled_execution_cost": model_cost,
                "memory_traffic_bytes": memory_traffic,
                "modelled_speedup": speedup
            })

        return evaluation

    def display_results(self, evaluation):

        print("\n===== PERFORMANCE EVALUATION =====")

        for mode, metrics in evaluation.items():

            print("\nExecution Mode:", mode)

            print(
                "Measured Python Time:",
                metrics["measured_python_time_seconds"],
                "seconds"
            )

            print(
                "Modelled Execution Cost:",
                metrics["modelled_execution_cost"]
            )

            print(
                "Memory Traffic:",
                metrics["memory_traffic_bytes"],
                "bytes"
            )

            print(
                "Modelled Speedup:",
                metrics["modelled_speedup"],
                "x"
            )

    def save_csv(
        self,
        filename="results/csv/performance_results.csv"
    ):

        path = Path(filename)
        path.parent.mkdir(parents=True, exist_ok=True)

        if not self.results:
            raise ValueError("No performance results to save")

        with path.open(
            mode="w",
            newline=""
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=[
                    "workload",
                    "execution_mode",
                    "measured_python_time_seconds",
                    "modelled_execution_cost",
                    "memory_traffic_bytes",
                    "modelled_speedup"
                ]
            )

            writer.writeheader()
            writer.writerows(self.results)

        print("\nResults saved to:", path)

