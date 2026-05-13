#!/usr/bin/env python3
"""Plot Phase 3b coupled pressure-like path scan."""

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
    return float(row[key])


def rows_for_channel(rows, channel: str, linear_only: bool = False):
    subset = [r for r in rows if r["pairing_channel"] == channel]
    if linear_only:
        subset = [r for r in subset if r["path_node_id"].startswith("linear_lambda_")]
    subset.sort(key=lambda r: (f(r, "pressure_proxy_gpa"), r["path_node_id"]))
    return subset


def first_rows_by_pressure(rows):
    seen = {}
    for row in rows:
        if not row["path_node_id"].startswith("linear_lambda_"):
            continue
        key = row["pressure_proxy_gpa"]
        if key not in seen:
            seen[key] = row
    return [seen[k] for k in sorted(seen, key=float)]


def main() -> int:
    root = project_dir()
    pressure_rows = read_rows(root / "results" / "scan_pressure_path_v1.csv")
    tperp_path = root / "results" / "scan_tperp_v1.csv"
    tperp_rows = read_rows(tperp_path) if tperp_path.exists() else []

    channels = []
    for row in pressure_rows:
        channel = row["pairing_channel"]
        if channel not in channels:
            channels.append(channel)

    colors = {
        "mirror_s_pm": "#1f77b4",
        "d_x2_y2": "#d62728",
        "orbital_selective_s": "#2ca02c",
    }
    labels = {
        "mirror_s_pm": "mirror s+-",
        "d_x2_y2": "d-wave",
        "orbital_selective_s": "orbital selective s",
    }

    fig, axes = plt.subplots(3, 2, figsize=(13, 11), constrained_layout=True)
    ax = axes.ravel()

    for channel in channels:
        linear = rows_for_channel(pressure_rows, channel, linear_only=True)
        anchor = [
            r
            for r in pressure_rows
            if r["pairing_channel"] == channel and r["path_node_id"] == "npj2026_25gpa_anchor"
        ]
        x = [f(r, "pressure_proxy_gpa") for r in linear]
        y = [f(r, "D_phase_twist_mean_xy_offsets") for r in linear]
        yerr = [f(r, "D_phase_twist_std_xy_offsets") for r in linear]
        color = colors.get(channel)
        ax[0].errorbar(
            x,
            y,
            yerr=yerr,
            marker="o",
            capsize=2,
            label=labels.get(channel, channel),
            color=color,
        )
        if anchor:
            ax[0].scatter(
                [f(anchor[0], "pressure_proxy_gpa")],
                [f(anchor[0], "D_phase_twist_mean_xy_offsets")],
                marker="D",
                s=58,
                edgecolor="black",
                linewidth=0.7,
                color=color,
                zorder=5,
            )

        geom = [f(r, "Dxx_phase1_plus_geom_fraction_centered") for r in linear]
        ax[2].plot(x, geom, marker="o", label=labels.get(channel, channel), color=color)

    mirror_linear = rows_for_channel(pressure_rows, "mirror_s_pm", linear_only=True)
    ax[1].plot(
        [f(r, "t_zz_interlayer") for r in mirror_linear],
        [f(r, "D_phase_twist_mean_xy_offsets") for r in mirror_linear],
        marker="o",
        linewidth=2.3,
        label="coupled pressure path",
        color="#1f77b4",
    )
    mirror_anchor = [
        r
        for r in pressure_rows
        if r["pairing_channel"] == "mirror_s_pm" and r["path_node_id"] == "npj2026_25gpa_anchor"
    ]
    if mirror_anchor:
        ax[1].scatter(
            [f(mirror_anchor[0], "t_zz_interlayer")],
            [f(mirror_anchor[0], "D_phase_twist_mean_xy_offsets")],
            marker="D",
            s=65,
            edgecolor="black",
            linewidth=0.7,
            color="#1f77b4",
            label="npj 2026 anchor",
            zorder=5,
        )
    if tperp_rows:
        single = [
            r
            for r in tperp_rows
            if r["pairing_channel"] == "mirror_s_pm"
        ]
        single.sort(key=lambda r: f(r, "t_zz_interlayer"))
        ax[1].plot(
            [f(r, "t_zz_interlayer") for r in single],
            [f(r, "D_phase_twist_mean_xy_offsets") for r in single],
            marker="s",
            linestyle="--",
            linewidth=1.5,
            label="single-axis t_perp scan",
            color="#7f7f7f",
        )

    unique_linear = first_rows_by_pressure(pressure_rows)
    pressure = [f(r, "pressure_proxy_gpa") for r in unique_linear]
    ax[3].plot(
        pressure,
        [f(r, "orbital_weight_z_near_EF") for r in unique_linear],
        marker="o",
        color="#9467bd",
        label="near-EF dz2 weight",
    )
    ax[3].plot(
        pressure,
        [f(r, "mirror_splitting_near_EF") for r in unique_linear],
        marker="s",
        color="#8c564b",
        label="2|t_perp| proxy",
    )

    parameter_series = [
        ("epsilon_x", "epsilon_x", "#1f77b4"),
        ("|t_xx|", "t_xx_nn_x", "#ff7f0e"),
        ("|t_zz|", "t_zz_nn_x", "#2ca02c"),
        ("|t_xz|", "t_xz_nn_x", "#d62728"),
        ("t_perp", "t_zz_interlayer", "#9467bd"),
    ]
    for label, key, color in parameter_series:
        values = [abs(f(r, key)) for r in unique_linear]
        if key == "epsilon_x":
            values = [f(r, key) for r in unique_linear]
        ax[4].plot(pressure, values, marker="o", label=label, color=color)

    mirror = rows_for_channel(pressure_rows, "mirror_s_pm", linear_only=True)
    ax[5].plot(
        [f(r, "pressure_proxy_gpa") for r in mirror],
        [f(r, "D_phase_twist_norm_to_linear_25gpa") for r in mirror],
        marker="o",
        color="#1f77b4",
        label="D / D(linear 25 GPa)",
    )
    if mirror_anchor:
        ax[5].scatter(
            [f(mirror_anchor[0], "pressure_proxy_gpa")],
            [f(mirror_anchor[0], "D_phase_twist_norm_to_linear_25gpa")],
            marker="D",
            s=65,
            edgecolor="black",
            linewidth=0.7,
            color="#1f77b4",
            label="npj anchor / linear 25 GPa",
            zorder=5,
        )
    ax[5].axhline(1.0, color="#777777", linestyle="--", linewidth=1)

    titles = [
        "Phase-Twist Stiffness Along Coupled Path",
        "Coupled Path Versus Single-Axis Scan",
        "Band-Basis Geometric Diagnostic",
        "Near-Fermi dz2 Weight And Splitting",
        "Interpolated Tight-Binding Parameters",
        "Mirror s+- Normalized Stiffness",
    ]
    ylabels = [
        "D phase twist",
        "D phase twist",
        "phase1_plus geom / total",
        "diagnostic value",
        "eV",
        "normalized stiffness",
    ]
    xlabels = [
        "pressure proxy (GPa)",
        "t_zz interlayer (eV)",
        "pressure proxy (GPa)",
        "pressure proxy (GPa)",
        "pressure proxy (GPa)",
        "pressure proxy (GPa)",
    ]
    for axis, title, ylabel, xlabel in zip(ax, titles, ylabels, xlabels):
        axis.set_title(title)
        axis.set_ylabel(ylabel)
        axis.set_xlabel(xlabel)
        axis.grid(True, alpha=0.25)
        axis.legend(frameon=False, fontsize=8)
    for axis in (ax[0], ax[2], ax[3], ax[4], ax[5]):
        axis.axvline(25.0, color="#111111", linestyle="--", linewidth=1, alpha=0.45)

    out = root / "figures" / "phase3_pressure_path_v1.png"
    fig.savefig(out, dpi=180)
    print(f"WROTE {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
