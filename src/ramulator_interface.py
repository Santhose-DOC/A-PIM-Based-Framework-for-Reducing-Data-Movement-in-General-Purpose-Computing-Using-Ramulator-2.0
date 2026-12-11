
import tempfile
from pathlib import Path
import ramulator


class RamulatorInterface:

    def __init__(self):

        self.org_preset = "DDR4_8Gb_x8"
        self.timing_preset = "DDR4_2400R"

        self.rank = 1
        self.rows_per_subarray = 1024

    def create_dram(self):

        return ramulator.dram.DDR4_PUM(
            org_preset=self.org_preset,
            timing_preset=self.timing_preset,
            rank=self.rank,
            rows_per_subarray=self.rows_per_subarray
        )

    def get_level_counts(self, dram):

        org, timing = dram.resolve()

        return [
            int(org.get(level.lower(), 1))
            for level in type(dram).levels
        ]

    def convert_address(self, address, level_counts):

        coordinates = [0] * len(level_counts)

        value = address

        # Convert linear address into DRAM address coordinates
        for i in range(len(level_counts) - 1, -1, -1):

            coordinates[i] = value % level_counts[i]
            value = value // level_counts[i]

        if value > 0:
            raise ValueError(
                "Workload exceeds configured DRAM address capacity"
            )

        return ",".join(str(x) for x in coordinates)

    def generate_workload_trace(self, workload):

        dram = self.create_dram()

        level_counts = self.get_level_counts(dram)

        capacity = 1

        for count in level_counts:
            capacity *= count

        trace = []

        operation = workload.operation.lower()
        dimensions = workload.dimensions

        def add_request(request_type, address):

            if address >= capacity:
                raise ValueError(
                    "Workload exceeds configured DRAM capacity"
                )

            address_vector = self.convert_address(
                address,
                level_counts
            )

            trace.append(
                f"{request_type} {address_vector}"
            )

        # Vector addition, multiplication and subtraction
        if operation in (
            "vector_add",
            "vector_mul",
            "vector_sub"
        ):

            n = dimensions[0]

            for i in range(n):
                add_request("R", i)
                add_request("R", n + i)
                add_request("W", (2 * n) + i)

        # Reduction
        elif operation == "reduction":

            n = dimensions[0]

            for i in range(n):
                add_request("R", i)

            add_request("W", n)

        # Matrix addition
        elif operation == "matrix_add":

            m, n = dimensions
            total = m * n

            for i in range(total):
                add_request("R", i)
                add_request("R", total + i)
                add_request("W", (2 * total) + i)

        # Matrix-vector multiplication
        elif operation == "matrix_vector_mul":

            m, n = dimensions

            matrix_size = m * n
            vector_base = matrix_size
            output_base = matrix_size + n

            # Read matrix elements
            for i in range(matrix_size):
                add_request("R", i)

            # Read vector elements
            for i in range(n):
                add_request("R", vector_base + i)

            # Write output elements
            for i in range(m):
                add_request("W", output_base + i)

        else:

            raise ValueError(
                f"Unsupported workload: {operation}"
            )

        # Wait for all outstanding requests
        trace.append("FENCE")

        return trace

    def run_trace(self, trace_lines):

        trace_file = None

        try:

            # Create temporary trace file
            with tempfile.NamedTemporaryFile(
                mode="w",
                suffix=".trace",
                delete=False
            ) as f:

                f.write("\n".join(trace_lines) + "\n")
                trace_file = Path(f.name)

            # Create DRAM
            dram = self.create_dram()

            org, timing = dram.resolve()

            # Configure PUM frontend
            frontend = ramulator.frontend.PUMTrace(
                clock_ratio=1,
                path=str(trace_file),
                request_types=list(
                    type(dram).supported_requests
                ),
                level_counts=self.get_level_counts(dram)
            )

            # Configure controller
            controller = ramulator.controller.PUM(
                dram=dram,
                scheduler=ramulator.scheduler.FRFCFS(),
                refresh_manager=ramulator.refresh_manager.AllBank(),
                row_policy=ramulator.row_policy.Open(),
                addr_mapper=ramulator.addr_mapper.PassThroughAddrMapper()
            )

            # Configure memory system
            memory = ramulator.memory_system.GenericDRAM(
                clock_ratio=1,
                controllers=[controller],
                channel_mapper=ramulator.channel_mapper.PassThroughChannelMapper()
            )

            # Run simulation
            sim = ramulator.Simulation(frontend, memory)

            sim.run()

            stats = sim.stats

            return {
                "frontend": stats["frontend"],
                "controller": stats["memory_system"]["controller"]
            }

        finally:

            if trace_file is not None:
                trace_file.unlink(missing_ok=True)

    def run_workload(self, workload):

        trace = self.generate_workload_trace(workload)

        memory_requests = sum(
            1 for line in trace
            if line != "FENCE"
        )

        results = self.run_trace(trace)

        results["trace_request_count"] = memory_requests
        results["trace_line_count"] = len(trace)

        return results

    def run_sample_simulation(self):

        trace = [
            "W 0,0,0,0,0,3,1",
            "W 0,0,0,1,0,3,1",
            "R 0,0,0,2,0,3,1",
            "PUM_AAP 0,0,0,0,1,0,0",
            "FENCE"
        ]

        return self.run_trace(trace)

