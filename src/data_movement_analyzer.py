
from src.models import WorkloadAnalysis


class DataMovementAnalyzer:

    def __init__(self, hybrid_cpu_ratio=0.5):

        if not 0 <= hybrid_cpu_ratio <= 1:
            raise ValueError("Hybrid ratio must be between 0 and 1")

        self.hybrid_cpu_ratio = hybrid_cpu_ratio

    def analyze(self, workload):

        read_bytes = workload.read_bytes
        write_bytes = workload.write_bytes

        total_bytes = read_bytes + write_bytes

        return {
            "read_bytes": read_bytes,
            "write_bytes": write_bytes,
            "total_bytes": total_bytes,
            "total_kb": total_bytes / 1024,
            "total_mb": total_bytes / (1024 * 1024)
        }

    def compare_modes(self, workload):

        total_bytes = (
            workload.read_bytes + workload.write_bytes
        )

        cpu_traffic = total_bytes

        pim_traffic = total_bytes

        cpu_ratio = self.hybrid_cpu_ratio
        pim_ratio = 1 - cpu_ratio

        # Each partition processes its own input and output elements.
        hybrid_traffic = (
            total_bytes * cpu_ratio
            + total_bytes * pim_ratio
        )

        return {
            "CPU_ONLY": cpu_traffic,
            "PIM_ONLY": pim_traffic,
            "HYBRID": hybrid_traffic
        }

