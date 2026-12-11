
from src.models import WorkloadAnalysis


class DataMovementAnalyzer:

    def analyze(self, workload: WorkloadAnalysis):

        read_bytes = workload.read_bytes
        write_bytes = workload.write_bytes

        total_bytes = read_bytes + write_bytes

        result = {
            "read_bytes": read_bytes,
            "write_bytes": write_bytes,
            "total_bytes": total_bytes,
            "total_kb": total_bytes / 1024,
            "total_mb": total_bytes / (1024 * 1024)
        }

        return result

    def compare_modes(self, workload: WorkloadAnalysis):

        total_bytes = (
            workload.read_bytes + workload.write_bytes
        )

        # Initial simplified traffic model
        cpu_traffic = total_bytes

        # Assumption: PIM reads inputs and writes outputs
        # without transferring intermediate data to the CPU.
        pim_traffic = total_bytes

        # Hybrid mode uses a configurable fraction of traffic
        # for this initial model.
        hybrid_traffic = total_bytes * 0.75

        return {
            "CPU_ONLY": cpu_traffic,
            "PIM_ONLY": pim_traffic,
            "HYBRID": hybrid_traffic
        }
