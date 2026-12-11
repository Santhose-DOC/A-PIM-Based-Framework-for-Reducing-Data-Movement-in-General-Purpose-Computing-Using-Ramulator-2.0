
class PIMDecisionEngine:

    def __init__(self, execution_engine):
        self.execution_engine = execution_engine

    def decide(self, workload):

        costs = {}

        for mode in ["CPU_ONLY", "PIM_ONLY", "HYBRID"]:

            if mode == "CPU_ONLY":
                _, cost = self.execution_engine.execute_cpu(
                    workload
                )

            elif mode == "PIM_ONLY":
                _, cost = self.execution_engine.execute_pim(
                    workload
                )

            else:
                _, cost = self.execution_engine.execute_hybrid(
                    workload
                )

            costs[mode] = cost

        selected_mode = min(costs, key=costs.get)

        return {
            "selected_mode": selected_mode,
            "estimated_costs": costs
        }

