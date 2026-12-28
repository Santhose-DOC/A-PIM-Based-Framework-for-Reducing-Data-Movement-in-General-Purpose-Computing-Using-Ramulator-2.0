"""Command-level PUM probe for a three-sensor binary majority voter.

IMPORTANT: This compares three different *DRAM request traces* with equal
software-level majority truth tables. Ramulator DDR4_PUM does not execute or
verify application data values. A PUM_PMAJ3 request contains a target address
vector, not source-row operands. The row-to-operand mapping below is a
HYPOTHESIS, not demonstrated functional mapping. Do not report cycles here as
an application-equivalent hardware speedup.

Usage:
  python -m experiments.sensor_vote_trace --bits 16 --out results/pum_probe
  python -m experiments.sensor_vote_trace --bits 16 --simulate
"""
import argparse
import collections
import hashlib
import json
import platform
import random
import subprocess
from pathlib import Path

MODES = ("CPU_ONLY", "PIM_ONLY", "HYBRID")
PUM_COMMAND = "PUM_PMAJ3"
ROWS_PER_SUBARRAY = 1024
TIMING_ORGANIZATION = "DDR4_8Gb_x8"
TIMING_PRESET = "DDR4_2400R"


def majority_reference(a, b, c):
    """Conventional software voter."""
    return int((a + b + c) >= 2)


def majority_boolean(a, b, c):
    """Boolean majority expression: software logic oracle only."""
    return (a & b) | (a & c) | (b & c)


def address(row, subarray=1, column=1):
    """PUMTrace coordinate order: channel,rank,bankgroup,bank,subarray,row,column."""
    return "0,0,0,0,{},{},{}".format(subarray, row, column)


def create_trace(mode, bits=16):
    """Generate syntactically plausible, not semantically validated, traces."""
    if mode not in MODES:
        raise ValueError("mode must be one of " + ", ".join(MODES))
    if not isinstance(bits, int) or not 1 <= bits <= ROWS_PER_SUBARRAY // 4:
        raise ValueError("bits must be between 1 and 256 for the chosen row layout")

    trace = []
    # Same cold-start placement/write requests for all three modes. The
    # physical values are NOT encoded in PUMTrace R/W commands.
    for i in range(bits):
        for row in range(4 * i, 4 * i + 3):
            trace.append("W " + address(row))
    trace.append("FENCE")

    for i in range(bits):
        use_pum = mode == "PIM_ONLY" or (mode == "HYBRID" and i % 2 == 1)
        base = 4 * i
        if use_pum:
            # One command to the target subarray. The simulator has no
            # mechanism here for specifying the three source rows or
            # checking the resulting output bit.
            trace.append(PUM_COMMAND + " " + address(base + 3, column=0))
            trace.append("FENCE")
            trace.append("R " + address(base + 3))
        else:
            for row in range(base, base + 3):
                trace.append("R " + address(row))
            trace.append("W " + address(base + 3))
    trace.append("FENCE")
    return trace


def count_commands(trace):
    return dict(collections.Counter(
        line.split()[0] for line in trace if line != "FENCE"
    ))


def check_command_counts(mode, bits, counts):
    want_pum = 0 if mode == "CPU_ONLY" else (
        bits if mode == "PIM_ONLY" else bits // 2
    )
    want_cpu = bits - want_pum
    expected = {
        "W": 3 * bits + want_cpu,
        "R": 3 * want_cpu + want_pum,
    }
    if want_pum:
        expected[PUM_COMMAND] = want_pum
    if counts != expected:
        raise AssertionError("trace counts inconsistent: {} != {}".format(counts, expected))
    return want_pum


def _require_equal(actual, expected, key):
    if actual is None:
        raise RuntimeError("Ramulator stat missing: " + key)
    if int(actual) != expected:
        raise RuntimeError("{} expected {}, observed {}".format(key, expected, actual))


def simulate_and_validate(trace, expected_pum):
    # Import only when --simulate is explicitly given. Python/NumPy
    # experiments remain runnable on machines without the Ramulator binding.
    from src.ramulator_interface import RamulatorInterface

    driver = RamulatorInterface()
    supported = set(type(driver.create_dram()).supported_requests)
    if expected_pum and PUM_COMMAND not in supported:
        raise RuntimeError(PUM_COMMAND + " not supported by installed binding")
    result = driver.run_trace(trace)
    frontend = result["frontend"]
    controller = result["controller"]

    # Require positive command-level evidence from BOTH frontend and controller.
    _require_equal(frontend.get("num_PUM_PMAJ3_sent"), expected_pum,
                   "num_PUM_PMAJ3_sent")
    _require_equal(frontend.get("num_PUM_PMAJ3_completed"), expected_pum,
                   "num_PUM_PMAJ3_completed")
    _require_equal(controller.get("num_pum_PMAJ3_reqs"), expected_pum,
                   "num_pum_PMAJ3_reqs")
    _require_equal(controller.get("num_pum_PMAJ3_reqs_served"), expected_pum,
                   "num_pum_PMAJ3_reqs_served")

    return {
        "request_counters_verified": True,
        "frontend_cycle_count": frontend.get("cycles"),
        "controller_cycle_count": controller.get("cycles"),
        "frontend_stats": frontend,
        "controller_stats": controller,
        "application_data_semantics_verified": False,
        "speedup_claim_permitted": False
    }


def _git_rev():
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], stderr=subprocess.DEVNULL,
            text=True, timeout=3
        ).strip()
    except (OSError, subprocess.SubprocessError):
        return None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bits", type=int, default=16)
    parser.add_argument("--seed", type=int, default=20261228)
    parser.add_argument("--out", type=Path, default=Path("results/pum_probe"))
    parser.add_argument("--simulate", action="store_true",
                        help="Requires an installed Ramulator DDR4_PUM Python binding")
    args = parser.parse_args(argv)

    args.out.mkdir(parents=True, exist_ok=True)
    rng = random.Random(args.seed)
    inputs = [
        tuple(rng.randint(0, 1) for _ in range(3))
        for _ in range(args.bits)
    ]
    reference = [majority_reference(*v) for v in inputs]
    assert reference == [majority_boolean(*v) for v in inputs]
    summary = {
        "application": "three-sensor binary majority voter; software truth table",
        "scope": "command-level DRAM model / NOT functional PIM validation",
        "seed": args.seed, "bits": args.bits,
        "python_version": platform.python_version(),
        "operating_system": platform.platform(),
        "processor": platform.processor() or "not reported",
        "project_git_commit": _git_rev(),
        "dram_organization": TIMING_ORGANIZATION,
        "dram_timing": TIMING_PRESET,
        "rows_per_subarray": ROWS_PER_SUBARRAY,
        "software_majority_logic_matches_cpu": True,
        "reference_output_sha256": hashlib.sha256(bytes(reference)).hexdigest(),
        "functional_pum_semantics_verified": False,
        "hardware_speedup_measured": False,
        "energy_measured": False,
        "modes": {}
    }

    for mode in MODES:
        trace = create_trace(mode, args.bits)
        counts = count_commands(trace)
        expected_pum = check_command_counts(mode, args.bits, counts)
        target = args.out / (mode.lower() + ".trace")
        target.write_text("\n".join(trace) + "\n", encoding="utf-8")
        record = {
            "trace_file": target.name,
            "commands": counts,
            "expected_pum_requests": expected_pum,
            "simulation_attempted": bool(args.simulate)
        }
        if args.simulate:
            # Deliberately fails rather than silently claiming success.
            record["simulation"] = simulate_and_validate(trace, expected_pum)
        summary["modes"][mode] = record

    output = args.out / "manifest.json"
    output.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "manifest": str(output), "modes": {
            k: v["commands"] for k, v in summary["modes"].items()
        }, "functional_pum_semantics_verified": False
    }, indent=2))
    return summary


if __name__ == "__main__":
    main()
