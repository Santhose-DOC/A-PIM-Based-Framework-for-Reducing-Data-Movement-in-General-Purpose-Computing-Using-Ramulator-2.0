
import time
import numpy as np


class ExecutionEngine:

    def __init__(self):

        # Illustrative execution model parameters
        self.cpu_compute_time_per_op = 1.0
        self.pim_compute_time_per_op = 0.5

        self.cpu_memory_time_per_byte = 0.01
        self.pim_memory_time_per_byte = 0.006

        self.transfer_time_per_byte = 0.002
        self.sync_overhead = 100.0

        self.hybrid_cpu_ratio = 0.5

    # ==========================================
    # MAIN EXECUTION FUNCTION
    # ==========================================

    def execute(self, workload, selected_mode):

        start_time = time.perf_counter()

        if selected_mode == "CPU_ONLY":

            result, model_cost = self.execute_cpu(workload)

        elif selected_mode == "PIM_ONLY":

            result, model_cost = self.execute_pim(workload)

        elif selected_mode == "HYBRID":

            result, model_cost = self.execute_hybrid(workload)

        else:

            raise ValueError(
                f"Unsupported execution mode: {selected_mode}"
            )

        end_time = time.perf_counter()

        return {
            "execution_mode": selected_mode,
            "result": result,
            "measured_python_time_seconds": end_time - start_time,
            "modelled_execution_cost": model_cost
        }

    # ==========================================
    # CPU EXECUTION
    # ==========================================

    def execute_cpu(self, workload):

        result = self.perform_operation(workload)

        operations = self.get_operations(workload)
        traffic = self.get_traffic(workload)

        compute_cost = (
            operations * self.cpu_compute_time_per_op
        )

        memory_cost = (
            traffic * self.cpu_memory_time_per_byte
        )

        model_cost = compute_cost + memory_cost

        return result, model_cost

    # ==========================================
    # PIM MODEL EXECUTION
    # ==========================================

    def execute_pim(self, workload):

        # NumPy performs the actual calculation on the CPU.
        # This represents the PIM result in the abstract model.

        result = self.perform_operation(workload)

        operations = self.get_operations(workload)
        traffic = self.get_traffic(workload)

        compute_cost = (
            operations * self.pim_compute_time_per_op
        )

        memory_cost = (
            traffic * self.pim_memory_time_per_byte
        )

        model_cost = compute_cost + memory_cost

        return result, model_cost

    # ==========================================
    # HYBRID EXECUTION
    # ==========================================

    def execute_hybrid(self, workload):

        operation = workload.operation
        dimensions = workload.dimensions

        supported_operations = (
            "vector_add",
            "vector_mul",
            "vector_sub",
            "reduction",
            "matrix_add",
            "matrix_vector_mul"
        )

        if operation not in supported_operations:

            raise ValueError(
                f"Unsupported hybrid workload: {operation}"
            )

        # Create input data

        if operation in (
            "vector_add",
            "vector_mul",
            "vector_sub",
            "reduction"
        ):

            a = np.ones(dimensions[0])
            b = np.ones(dimensions[0])

        elif operation == "matrix_add":

            a = np.ones(dimensions)
            b = np.ones(dimensions)

        else:

            m, n = dimensions

            a = np.ones((m, n))
            b = np.ones(n)

        # Divide workload between CPU and PIM model

        total = dimensions[0]

        cpu_count = int(
            total * self.hybrid_cpu_ratio
        )

        # CPU partition

        cpu_result = self.perform_partition(
            operation,
            a,
            b,
            0,
            cpu_count
        )

        # PIM-model partition

        pim_result = self.perform_partition(
            operation,
            a,
            b,
            cpu_count,
            total
        )

        # Combine results

        if operation == "reduction":

            result = cpu_result + pim_result

        else:

            result = np.concatenate(
                (cpu_result, pim_result),
                axis=0
            )

        # Calculate modelled execution cost

        operations = self.get_operations(workload)
        traffic = self.get_traffic(workload)

        cpu_operations = int(
            operations * self.hybrid_cpu_ratio
        )

        pim_operations = operations - cpu_operations

        cpu_cost = (
            cpu_operations * self.cpu_compute_time_per_op
        )

        pim_cost = (
            pim_operations * self.pim_compute_time_per_op
        )

        memory_cost = (
            traffic * self.pim_memory_time_per_byte
        )

        transfer_cost = (
            traffic * self.transfer_time_per_byte
        )

        # One additional operation combines two reduction results.
        if operation == "reduction" and cpu_count > 0 and cpu_count < total:
            pim_cost += self.pim_compute_time_per_op

        model_cost = (
            cpu_cost
            + pim_cost
            + memory_cost
            + transfer_cost
            + self.sync_overhead
        )

        return result, model_cost

    # ==========================================
    # PARTITION OPERATION
    # ==========================================

    def perform_partition(
        self,
        operation,
        a,
        b,
        start,
        end
    ):

        if operation == "vector_add":

            return a[start:end] + b[start:end]

        elif operation == "vector_mul":

            return a[start:end] * b[start:end]

        elif operation == "vector_sub":

            return a[start:end] - b[start:end]

        elif operation == "reduction":

            return np.sum(a[start:end])

        elif operation == "matrix_add":

            return a[start:end, :] + b[start:end, :]

        elif operation == "matrix_vector_mul":

            return np.dot(
                a[start:end, :],
                b
            )

        else:

            raise ValueError(
                f"Unsupported partition operation: {operation}"
            )

    # ==========================================
    # ARITHMETIC OPERATION COUNT
    # ==========================================

    def get_operations(self, workload):

        operation = workload.operation
        dimensions = workload.dimensions

        if operation in (
            "vector_add",
            "vector_mul",
            "vector_sub"
        ):

            return dimensions[0]

        elif operation == "reduction":

            return max(0, dimensions[0] - 1)

        elif operation == "matrix_add":

            m, n = dimensions

            return m * n

        elif operation == "matrix_vector_mul":

            m, n = dimensions

            return (2 * m * n) - m

        else:

            raise ValueError(
                f"Unsupported workload: {operation}"
            )

    # ==========================================
    # MEMORY TRAFFIC CALCULATION
    # ==========================================

    def get_traffic(self, workload):

        operation = workload.operation
        dimensions = workload.dimensions
        size = workload.element_size_bytes

        if operation in (
            "vector_add",
            "vector_mul",
            "vector_sub"
        ):

            n = dimensions[0]

            return 3 * n * size

        elif operation == "reduction":

            n = dimensions[0]

            return (n + 1) * size

        elif operation == "matrix_add":

            m, n = dimensions

            return 3 * m * n * size

        elif operation == "matrix_vector_mul":

            m, n = dimensions

            return (m * n + n + m) * size

        else:

            raise ValueError(
                f"Unsupported workload: {operation}"
            )

    # ==========================================
    # COMPLETE WORKLOAD OPERATION
    # ==========================================

    def perform_operation(self, workload):

        operation = workload.operation
        dimensions = workload.dimensions

        if operation == "vector_add":

            a = np.ones(dimensions[0])
            b = np.ones(dimensions[0])

            return a + b

        elif operation == "vector_mul":

            a = np.ones(dimensions[0])
            b = np.ones(dimensions[0])

            return a * b

        elif operation == "vector_sub":

            a = np.ones(dimensions[0])
            b = np.ones(dimensions[0])

            return a - b

        elif operation == "reduction":

            a = np.ones(dimensions[0])

            return np.sum(a)

        elif operation == "matrix_add":

            a = np.ones(dimensions)
            b = np.ones(dimensions)

            return a + b

        elif operation == "matrix_vector_mul":

            m, n = dimensions

            a = np.ones((m, n))
            b = np.ones(n)

            return np.dot(a, b)

        else:

            raise ValueError(
                f"Unsupported workload: {operation}"
            )

