from src.models import Workload, WorkloadAnalysis


class WorkloadAnalyzer:

    def analyze(self, workload: Workload) -> WorkloadAnalysis:

        operation = workload.operation.lower()
        dimensions = workload.dimensions
        size = workload.element_size_bytes

        if size <= 0:
            raise ValueError("Element size must be positive")

        if not dimensions or any(d <= 0 for d in dimensions):
            raise ValueError("Dimensions must contain positive integers")

        if any(not isinstance(d, int) for d in dimensions):
            raise ValueError("Dimensions must be integers")

        if operation in ("vector_add", "vector_mul", "vector_sub"):
            if len(dimensions) != 1:
                raise ValueError("Vector workload requires one dimension")

            n = dimensions[0]

            total = n
            reads = 2 * n
            writes = n
            operations = n

        elif operation == "reduction":
            if len(dimensions) != 1:
                raise ValueError("Reduction requires one dimension")

            n = dimensions[0]

            total = n
            reads = n
            writes = 1
            operations = max(0, n - 1)

        elif operation == "matrix_add":
            if len(dimensions) != 2:
                raise ValueError("Matrix addition requires two dimensions")

            m, n = dimensions

            total = m * n
            reads = 2 * total
            writes = total
            operations = total

        elif operation == "matrix_vector_mul":
            if len(dimensions) != 2:
                raise ValueError("Matrix-vector multiplication requires two dimensions")

            m, n = dimensions

            total = m * n
            reads = (m * n) + n
            writes = m
            operations = (2 * m * n) - m

        else:
            raise ValueError(f"Unsupported workload: {operation}")

        read_bytes = reads * size
        write_bytes = writes * size

        return WorkloadAnalysis(
            name=workload.name,
            operation=operation,
            total_elements=total,
            read_elements=reads,
            write_elements=writes,
            arithmetic_operations=operations,
            read_bytes=read_bytes,
            write_bytes=write_bytes,
            total_data_movement_bytes=read_bytes + write_bytes
        )
