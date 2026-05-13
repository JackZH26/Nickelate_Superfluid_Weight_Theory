#!/usr/bin/env python3
"""Plot Phase 3f orbital-selective eta_z scan."""

from __future__ import annotations

import csv
from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def project_dir() -> Path:
    return Path(__file__).resolve().parents[1]


def read_rows(path: Path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def f(row, key: str) -> float:
    value = row.get(key, "")
    return float(value) if value != "" else float("nan")


def group_order():
    return ["tperp_only", "t_xx_only", "t_xz_only", "all_coupled"]


def label(group_id: str) -> str:
    return {
        "tperp_only": "t_perp only",
        "t_xx_only": "|t_xx| only",
        "t_xz_only": "|t_xz| only",
        "all_coupled": "all coupled",
    }.get(group_id, group_id)


def color_for(group_id: str) -> str:
    return {
        "tperp_only": "#7f7f7f",
        "t_xx_only": "#ff7f0e",
        "t_xz_only": "#d62728",
        "all_coupled": "#000000",
    }.get(group_id, "#444444")


def endpoint_rows(rows, filling: float, group_id: str):
    subset = [
        r
        for r in rows
        if abs(f(r, "target_filling_per_site") - filling) < 1e-12
        and r["attribution_group_id"] == group_id
        and abs(f(r, "lambda_group_path") - 1.0) < 1e-12
    ]
    subset.sort(key=lambda r: f(r, "eta_z"))
    return subset


def main() -> int:
    root = project_dir()
    rows = read_rows(root / "results" / "scan_phase3_eta_z_v1.csv")
    fillings = sorted({f(r, "target_filling_per_site") for r in rows})

    fig, axes = plt.subplots(len(fillings), 3, figsize=(14, 4.1 * len(fillings)), constrained_layout=True)
    if len(fillings) == 1:
        axes = [axes]

    for row_idx, filling in enumerate(fillings):
        for group_id in group_order():
            subset = endpoint_rows(rows, filling, group_id)
            if not subset:
                continue
            eta = [f(r, "eta_z") for r in subset]
            delta = [f(r, "D_phase_twist_delta_from_eta_baseline") for r in subset]
            share = [f(r, "D_phase_twist_share_of_all_coupled_endpoint_gain") for r in subset]
            d_endpoint = [f(r, "D_phase_twist_mean_xy_offsets") for r in subset]
            color = color_for(group_id)
            axes[row_idx][0].plot(eta, delta, marker="o", color=color, label=label(group_id))
            axes[row_idx][1].plot(eta, share, marker="o", color=color, label=label(group_id))
            axes[row_idx][2].plot(eta, d_endpoint, marker="o", color=color, label=label(group_id))

        axes[row_idx][0].set_title(f"Endpoint Gain, filling={filling:.2f}")
        axes[row_idx][0].set_ylabel("Delta D from eta-specific 0 GPa baseline")
        axes[row_idx][1].set_title(f"Gain Share, filling={filling:.2f}")
        axes[row_idx][1].set_ylabel("Delta group / Delta all-coupled")
        axes[row_idx][2].set_title(f"Endpoint Stiffness, filling={filling:.2f}")
        axes[row_idx][2].set_ylabel("D phase twist at lambda=1")
        for col in range(3):
            axes[row_idx][col].set_xlabel("eta_z")
            axes[row_idx][col].grid(True, alpha=0.25)
            axes[row_idx][col].legend(frameon=False, fontsize=8)
        axes[row_idx][0].axhline(0.0, color="#777777", linewidth=1)
        axes[row_idx][1].axhline(1.0, color="#777777", linestyle="--", linewidth=1)
        axes[row_idx][1].axhline(0.0, color="#777777", linewidth=1)

    out = root / "figures" / "phase3_eta_z_scan_v1.png"
    fig.savefig(out, dpi=180)
    print(f"WROTE {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
