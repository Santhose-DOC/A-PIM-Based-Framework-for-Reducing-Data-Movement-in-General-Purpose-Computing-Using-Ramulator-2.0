"""Reproducible CPU/NumPy mobile-robot Kalman-filter benchmark.

This is a complete prediction/update experiment, NOT a PUM implementation.
All reported wall-clock times measure host Python + NumPy execution only.
Run: python -m experiments.robotic_kalman
"""
import csv
import json
import platform
import time
from pathlib import Path

import numpy as np

SEED = 20261228
DT = 0.1
STEPS = 600
MEAS_STD = 0.22
ACCEL_STD = 0.60


def evaluate(robots=1, seed=SEED, steps=STEPS):
    if robots < 1 or steps < 2:
        raise ValueError("robots must be positive and steps >= 2")
    rng = np.random.default_rng(seed + robots)
    F0 = np.array([[1, 0, DT, 0], [0, 1, 0, DT],
                   [0, 0, 1, 0], [0, 0, 0, 1]], dtype=np.float64)
    G0 = np.array([[DT * DT / 2, 0], [0, DT * DT / 2],
                   [DT, 0], [0, DT]], dtype=np.float64)
    H0 = np.array([[1, 0, 0, 0], [0, 1, 0, 0]], dtype=np.float64)
    F = np.kron(np.eye(robots), F0)
    G = np.kron(np.eye(robots), G0)
    H = np.kron(np.eye(robots), H0)
    Q = ACCEL_STD**2 * (G @ G.T) + 1e-8 * np.eye(4 * robots)
    R = MEAS_STD**2 * np.eye(2 * robots)
    state = np.zeros(4 * robots)
    truth = np.zeros_like(state)
    P = np.eye(4 * robots)
    I = np.eye(4 * robots)
    filtered_errors = []
    measured_errors = []
    max_asymmetry = 0.0
    start = time.perf_counter()
    for t in range(steps):
        accel = rng.normal(0, ACCEL_STD, 2 * robots)
        accel += np.tile(
            [0.25 * np.sin(t * DT / 5), 0.15 * np.cos(t * DT / 7)], robots
        )
        truth = F @ truth + G @ accel
        measurement = H @ truth + rng.normal(0, MEAS_STD, 2 * robots)

        # Kalman prediction
        predicted_state = F @ state
        predicted_cov = F @ P @ F.T + Q

        # Kalman update using solve(), not an explicit matrix inverse
        innovation = measurement - H @ predicted_state
        innovation_cov = H @ predicted_cov @ H.T + R
        gain = np.linalg.solve(
            innovation_cov, (predicted_cov @ H.T).T
        ).T
        state = predicted_state + gain @ innovation
        # Joseph covariance update reduces numerical asymmetry
        remaining = I - gain @ H
        P = remaining @ predicted_cov @ remaining.T + gain @ R @ gain.T

        filtered_errors.extend(((H @ state - H @ truth) ** 2).tolist())
        measured_errors.extend(((measurement - H @ truth) ** 2).tolist())
        max_asymmetry = max(max_asymmetry, float(np.abs(P - P.T).max()))
    elapsed = time.perf_counter() - start
    final_eig_min = float(np.linalg.eigvalsh(P).min())
    raw_rmse = float(np.sqrt(np.mean(measured_errors)))
    filt_rmse = float(np.sqrt(np.mean(filtered_errors)))

    if final_eig_min < -1e-8 or max_asymmetry > 1e-7:
        raise AssertionError("Kalman covariance lost positive semidefiniteness")
    return {
        "robot_count": robots, "steps": steps, "seed": seed + robots,
        "state_dimension": 4 * robots,
        "measurement_dimension": 2 * robots,
        "raw_position_RMSE": round(raw_rmse, 8),
        "filtered_position_RMSE": round(filt_rmse, 8),
        "RMSE_reduction_percent": round(100 * (1 - filt_rmse / raw_rmse), 4),
        "max_covariance_asymmetry": round(max_asymmetry, 12),
        "final_covariance_min_eigenvalue": round(final_eig_min, 12),
        "host_numpy_seconds_nonportable": round(elapsed, 6)
    }


def main(out=Path("results/robotics_cpu")):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rows = [evaluate(k) for k in (1, 2, 4, 8)]
    with (out / "kalman_results.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    manifest = {
        "experiment_type": "CPU/NumPy synthetic robotics Kalman filter",
        "python": platform.python_version(),
        "numpy": np.__version__,
        "platform": platform.platform(),
        "processor": platform.processor() or "not reported",
        "seed": SEED, "steps": STEPS,
        "dt_seconds": DT,
        "acceleration_std": ACCEL_STD,
        "measurement_std": MEAS_STD,
        "dtype": "float64",
        "physical_pim_used": False,
        "native_pum_requests": 0,
        "energy_measured": False,
        "exact_ramulator_version": "not applicable to this CPU experiment"
    }
    (out / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(rows, indent=2))
    return rows


if __name__ == "__main__":
    main()
