"""Sensitivity study: mode choice with positive setup and placement overhead.

The coefficients below are illustrative dimensionless cost units, NOT measured
latency, power, or calibrated energy. CPU can win for small sizes.
This module does not modify the legacy main.py or its archived results.

Run: python -m experiments.cost_break_even
"""
import argparse
import csv
import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class Model:
    cpu_compute_per_op: float = 1.0
    cpu_memory_per_byte: float = 0.010
    pim_compute_per_op: float = 0.5
    pim_memory_per_byte: float = 0.006
    pim_placement_per_byte: float = 0.002
    pim_launch: float = 1000.0
    hybrid_compute_per_op: float = 0.75
    hybrid_memory_per_byte: float = 0.008
    hybrid_placement_per_byte: float = 0.001
    hybrid_sync: float = 250.0


def evaluate(size: int, coefficients: Model = Model()):
    if not isinstance(size, int) or size <= 0:
        raise ValueError("size must be a positive integer")
    ops = size
    # Logical traffic for an elementwise binary operator, float32 reference
    bytes_total = size * 3 * 4
    cpu = ops * coefficients.cpu_compute_per_op + (
        bytes_total * coefficients.cpu_memory_per_byte
    )
    pim = (
        ops * coefficients.pim_compute_per_op
        + bytes_total * coefficients.pim_memory_per_byte
        + bytes_total * coefficients.pim_placement_per_byte
        + coefficients.pim_launch
    )
    hybrid = (
        ops * coefficients.hybrid_compute_per_op
        + bytes_total * coefficients.hybrid_memory_per_byte
        + bytes_total * coefficients.hybrid_placement_per_byte
        + coefficients.hybrid_sync
    )
    costs = {
        "CPU_ONLY": round(cpu, 8),
        "PIM_MODEL_ONLY": round(pim, 8),
        "HYBRID_MODEL": round(hybrid, 8),
    }
    return {
        "elements": size, "arithmetic_ops": ops,
        "logical_operand_bytes": bytes_total,
        "CPU_ONLY_cost": costs["CPU_ONLY"],
        "PIM_MODEL_ONLY_cost": costs["PIM_MODEL_ONLY"],
        "HYBRID_MODEL_cost": costs["HYBRID_MODEL"],
        "predicted_choice": min(costs, key=costs.get),
        "PIM_model_speedup_illustrative": round(cpu / pim, 6),
        "is_hardware_speedup": False,
    }


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=Path("results/cost_sweep"))
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    sizes = [16, 32, 64, 128, 256, 512, 1000, 1024, 2048, 4096,
             8192, 16384, 32768, 65536]
    rows = [evaluate(size) for size in sizes]
    with (args.out / "break_even.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    manifest = {
        "model": asdict(Model()),
        "units": "illustrative dimensionless cost; NOT measured cycles",
        "matched_work": "N elementwise operations, same logical operand count",
        "pim_data_placement_included": True,
        "hardware_calibrated": False,
        "energy_calibrated": False,
        "source_note": "Original CPU=1.0, PIM=0.5 illustrative rates; nonzero overhead is a what-if assumption",
        "experimental_speedup_claim_permitted": False
    }
    (args.out / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(rows, indent=2))
    return rows


if __name__ == "__main__":
    main()
