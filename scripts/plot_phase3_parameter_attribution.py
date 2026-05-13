#!/usr/bin/env python3
"""Plot Phase 3c parameter-attribution scan."""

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
    if value == "":
        return float("nan")
    return float(value)


def label(row) -> str:
    labels = {
        "tperp_only": "t_perp only",
        "t_xx_only": "|t_xx| only",
        "t_zz_inplane_only": "|t_zz| only",
        "t_xz_only": "|t_xz| only",
        "epsilon_x_only": "epsilon_x only",
        "all_except_tperp": "all except t_perp",
        "all_coupled": "all coupled",
    }
    return labels.get(row["attribution_group_id"], row["attribution_group_id"])


def group_order() -> list:
    return [
        "tperp_only",
        "t_xx_only",
        "t_zz_inplane_only",
        "t_xz_only",
        "epsilon_x_only",
        "all_except_tperp",
        "all_coupled",
    ]


def color_for(group_id: str) -> str:
    colors = {
        "tperp_only": "#7f7f7f",
        "t_xx_only": "#ff7f0e",
        "t_zz_inplane_only": "#2ca02c",
        "t_xz_only": "#d62728",
        "epsilon_x_only": "#1f77b4",
        "all_except_tperp": "#9467bd",
        "all_coupled": "#000000",
    }
    return colors.get(group_id, "#444444")


def sorted_subset(rows, group_id: str):
    subset = [r for r in rows if r["attribution_group_id"] == group_id]
    subset.sort(key=lambda r: f(r, "lambda_group_path"))
    return subset


def endpoint_rows(rows):
    out = []
    for group_id in group_order():
        subset = [
            r
            for r in rows
            if r["attribution_group_id"] == group_id
            and abs(f(r, "lambda_group_path") - 1.0) < 1e-12
        ]
        if subset:
            out.append(subset[0])
    return out


def main() -> int:
    root = project_dir()
    rows = read_rows(root / "results" / "scan_phase3_parameter_attribution_v1.csv")
    rows = [r for r in rows if r["pairing_channel"] == "mirror_s_pm"]

    fig, axes = plt.subplots(2, 2, figsize=(13, 8.5), constrained_layout=True)
    ax = axes.ravel()

    for group_id in group_order():
        subset = sorted_subset(rows, group_id)
        if not subset:
            continue
        x = [f(r, "lambda_group_path") for r in subset]
        y = [f(r, "D_phase_twist_mean_xy_offsets") for r in subset]
        yerr = [f(r, "D_phase_twist_std_xy_offsets") for r in subset]
        ax[0].errorbar(
            x,
            y,
            yerr=yerr,
            marker="o",
            capsize=2,
            linewidth=2.0 if group_id in {"all_coupled", "all_except_tperp"} else 1.5,
            linestyle="-" if group_id != "tperp_only" else "--",
            color=color_for(group_id),
            label=label(subset[0]),
        )
        ax[2].plot(
            x,
            [f(r, "D_phase_twist_pct_change_from_0gpa") for r in subset],
            marker="o",
            linewidth=2.0 if group_id in {"all_coupled", "all_except_tperp"} else 1.5,
            linestyle="-" if group_id != "tperp_only" else "--",
            color=color_for(group_id),
            label=label(subset[0]),
        )

    endpoints = endpoint_rows(rows)
    endpoint_labels = [label(r) for r in endpoints]
    endpoint_delta = [f(r, "D_phase_twist_delta_from_0gpa") for r in endpoints]
    endpoint_share = [f(r, "D_phase_twist_fraction_of_full_endpoint_gain") for r in endpoints]
    bar_colors = [color_for(r["attribution_group_id"]) for r in endpoints]
    ax[1].bar(endpoint_labels, endpoint_delta, color=bar_colors)
    ax[1].axhline(0.0, color="#666666", linewidth=1)
    ax[1].tick_params(axis="x", rotation=35)

    ax[3].bar(endpoint_labels, endpoint_share, color=bar_colors)
    ax[3].axhline(1.0, color="#666666", linestyle="--", linewidth=1)
    ax[3].axhline(0.0, color="#666666", linewidth=1)
    ax[3].tick_params(axis="x", rotation=35)

    ax[0].set_title("Phase-Twist Stiffness By Parameter Group")
    ax[0].set_ylabel("D phase twist")
    ax[0].set_xlabel("group-path lambda")
    ax[0].grid(True, alpha=0.25)
    ax[0].legend(frameon=False, fontsize=8)

    ax[1].set_title("Endpoint Gain/Loss From 0 GPa Baseline")
    ax[1].set_ylabel("Delta D phase twist")
    ax[1].grid(True, axis="y", alpha=0.25)

    ax[2].set_title("Percent Change Along Each Group Path")
    ax[2].set_ylabel("% change from 0 GPa baseline")
    ax[2].set_xlabel("group-path lambda")
    ax[2].grid(True, alpha=0.25)

    ax[3].set_title("Endpoint Share Of Full Coupled Gain")
    ax[3].set_ylabel("Delta group / Delta all-coupled")
    ax[3].grid(True, axis="y", alpha=0.25)

    out = root / "figures" / "phase3_parameter_attribution_v1.png"
    fig.savefig(out, dpi=180)
    print(f"WROTE {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
