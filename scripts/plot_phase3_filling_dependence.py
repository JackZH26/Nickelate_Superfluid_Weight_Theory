#!/usr/bin/env python3
"""Plot Phase 3d filling-dependent parameter attribution."""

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


def group_order():
    return ["tperp_only", "t_xx_only", "t_xz_only", "all_coupled"]


def endpoint_rows(rows):
    return [r for r in rows if abs(f(r, "lambda_group_path") - 1.0) < 1e-12]


def rows_for_group(rows, group_id: str):
    subset = [r for r in endpoint_rows(rows) if r["attribution_group_id"] == group_id]
    subset.sort(key=lambda r: f(r, "target_filling_per_site"))
    return subset


def main() -> int:
    root = project_dir()
    rows = read_rows(root / "results" / "scan_phase3_filling_dependence_v1.csv")
    rows = [r for r in rows if r["pairing_channel"] == "mirror_s_pm"]

    fig, axes = plt.subplots(2, 2, figsize=(13, 8.5), constrained_layout=True)
    ax = axes.ravel()

    for group_id in group_order():
        subset = rows_for_group(rows, group_id)
        if not subset:
            continue
        x = [f(r, "target_filling_per_site") for r in subset]
        d_endpoint = [f(r, "D_phase_twist_mean_xy_offsets") for r in subset]
        delta = [f(r, "D_phase_twist_delta_from_filling_baseline") for r in subset]
        share = [f(r, "D_phase_twist_share_of_all_coupled_endpoint_gain") for r in subset]
        z_weight = [f(r, "orbital_weight_z_near_EF") for r in subset]
        color = color_for(group_id)
        ax[0].plot(x, d_endpoint, marker="o", label=label(group_id), color=color)
        ax[1].plot(x, delta, marker="o", label=label(group_id), color=color)
        ax[2].plot(x, share, marker="o", label=label(group_id), color=color)
        ax[3].plot(x, z_weight, marker="o", label=label(group_id), color=color)

    ax[0].set_title("Endpoint Stiffness Versus Filling")
    ax[0].set_ylabel("D phase twist at lambda=1")
    ax[1].set_title("Endpoint Gain/Loss Versus Filling")
    ax[1].set_ylabel("Delta D from same-filling 0 GPa baseline")
    ax[2].set_title("Share Of All-Coupled Endpoint Gain")
    ax[2].set_ylabel("Delta group / Delta all-coupled")
    ax[3].set_title("Endpoint Near-Fermi dz2 Weight")
    ax[3].set_ylabel("near-EF dz2 weight")

    for axis in ax:
        axis.set_xlabel("target filling per site")
        axis.grid(True, alpha=0.25)
        axis.legend(frameon=False, fontsize=8)
    ax[1].axhline(0.0, color="#777777", linewidth=1)
    ax[2].axhline(1.0, color="#777777", linestyle="--", linewidth=1)
    ax[2].axhline(0.0, color="#777777", linewidth=1)

    out = root / "figures" / "phase3_filling_dependence_v1.png"
    fig.savefig(out, dpi=180)
    print(f"WROTE {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
