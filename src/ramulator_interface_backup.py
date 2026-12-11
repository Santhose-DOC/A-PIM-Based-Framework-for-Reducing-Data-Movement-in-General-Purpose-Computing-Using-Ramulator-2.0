
import tempfile
from pathlib import Path
import ramulator


class RamulatorInterface:

    def __init__(self):
        self.org_preset = "DDR4_8Gb_x8"
        self.timing_preset = "DDR4_2400R"

    def run_trace(self, trace_lines):

        trace_file = None

        try:
            # 1. Create temporary memory trace file
            with tempfile.NamedTemporaryFile(
                mode="w",
                suffix=".trace",
                delete=False
            ) as f:

                f.write("\n".join(trace_lines) + "\n")
                trace_file = Path(f.name)

            # 2. Configure DDR4 PUM memory
            dram = ramulator.dram.DDR4_PUM(
                org_preset=self.org_preset,
                timing_preset=self.timing_preset,
                rank=1,
                rows_per_subarray=1024
            )

            # 3. Resolve organization and timing
            org, timing = dram.resolve()

            # 4. Configure PUM frontend
            frontend = ramulator.frontend.PUMTrace(
                clock_ratio=1,
                path=str(trace_file),
                request_types=list(
                    type(dram).supported_requests
                ),
                level_counts=[
                    org.get(level.lower(), 1)
                    for level in type(dram).levels
                ]
            )

            # 5. Configure memory controller
            controller = ramulator.controller.PUM(
                dram=dram,
                scheduler=ramulator.scheduler.FRFCFS(),
                refresh_manager=ramulator.refresh_manager.AllBank(),
                row_policy=ramulator.row_policy.Open(),
                addr_mapper=ramulator.addr_mapper.PassThroughAddrMapper()
            )

            # 6. Configure memory system
            memory = ramulator.memory_system.GenericDRAM(
                clock_ratio=1,
                controllers=[controller],
                channel_mapper=ramulator.channel_mapper.PassThroughChannelMapper()
            )

            # 7. Run simulation
            sim = ramulator.Simulation(frontend, memory)
            sim.run()

            # 8. Collect statistics
            stats = sim.stats

            return {
                "frontend": stats["frontend"],
                "controller": stats["memory_system"]["controller"]
            }

        finally:
            # 9. Remove temporary trace file
            if trace_file is not None:
                trace_file.unlink(missing_ok=True)

    def run_sample_simulation(self):

        trace = [
            "W 0,0,0,0,0,3,1",
            "W 0,0,0,1,0,3,1",
            "R 0,0,0,2,0,3,1",
            "PUM_AAP 0,0,0,0,1,0,0",
            "FENCE"
        ]

        return self.run_trace(trace)
