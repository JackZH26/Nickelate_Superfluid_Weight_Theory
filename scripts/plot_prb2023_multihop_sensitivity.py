#!/usr/bin/env python3
"""Plot Phase PRB-2 multihop local-sensitivity scan."""

from __future__ import annotations

import csv
from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


GROUP_ORDER = [
    "t1_xx_magnitude",
    "t1_xz_magnitude",
    "t1_zz_magnitude",
    "remote_hoppings_all",
    "crystal_field_delta",
    "t0z_zz_magnitude",
]


def project_dir() -> Path:
    return Path(__file__).resolve().parents[1]


def read_rows(path: Path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def f(row, key: str) -> float:
    value = row.get(key, "")
    return float(value) if value != "" else float("nan")


def label(group_id: str) -> str:
    labels = {
        "t1_xx_magnitude": "|t1_xx|",
        "t1_zz_magnitude": "|t1_zz|",
        "t1_xz_magnitude": "|t1_xz|",
        "t0z_zz_magnitude": "|t0z_zz|",
        "crystal_field_delta": "crystal field",
        "remote_hoppings_all": "remote",
    }
    return labels.get(group_id, group_id)


def color_for(group_id: str) -> str:
    colors = {
        "t1_xx_magnitude": "#ff7f0e",
        "t1_zz_magnitude": "#2ca02c",
        "t1_xz_magnitude": "#d62728",
        "t0z_zz_magnitude": "#7f7f7f",
        "crystal_field_delta": "#1f77b4",
        "remote_hoppings_all": "#9467bd",
    }
    return colors.get(group_id, "#444444")


def baseline_rows(rows):
    out = []
    for group_id in GROUP_ORDER:
        subset = [
            r
            for r in rows
            if r["sensitivity_group_id"] == group_id
            and abs(f(r, "perturbation_fraction")) < 1e-12
        ]
        if subset:
            out.append(subset[0])
    return out


def rows_for(rows, group_id: str, filling: float):
    subset = [
        r
        for r in rows
        if r["sensitivity_group_id"] == group_id
        and abs(f(r, "target_filling_per_site") - filling) < 1e-12
    ]
    subset.sort(key=lambda r: f(r, "perturbation_fraction"))
    return subset


def main() -> int:
    root = project_dir()
    rows = read_rows(root / "results" / "prb2023_multihop_sensitivity_v1.csv")
    rows = [r for r in rows if r["pairing_channel"] == "mirror_s_pm"]
    refine_path = root / "results" / "prb2023_multihop_sensitivity_refine_1p50_v1.csv"
    refine = read_rows(refine_path) if refine_path.exists() else []

    fig, axes = plt.subplots(2, 2, figsize=(13, 8.5), constrained_layout=True)
    ax = axes.ravel()

    filling_focus = 1.50
    focus_rows = [
        r for r in rows if abs(f(r, "target_filling_per_site") - filling_focus) < 1e-12
    ]
    for group_id in GROUP_ORDER:
        subset = rows_for(rows, group_id, filling_focus)
        if not subset:
            continue
        ax[0].plot(
            [100.0 * f(r, "perturbation_fraction") for r in subset],
            [f(r, "D_phase_twist_mean_xy_offsets") for r in subset],
            marker="o",
            color=color_for(group_id),
            label=label(group_id),
        )

    bases = baseline_rows(focus_rows)
    x = np.arange(len(bases))
    slopes = [f(r, "central_slope_per_fraction") for r in bases]
    ax[1].bar(
        x,
        slopes,
        color=[color_for(r["sensitivity_group_id"]) for r in bases],
        alpha=0.85,
    )
    if refine:
        refine_focus = [
            r
            for r in refine
            if abs(f(r, "target_filling_per_site") - filling_focus) < 1e-12
        ]
        refine_by_group = {
            r["sensitivity_group_id"]: f(r, "central_slope_per_fraction")
            for r in refine_focus
            if abs(f(r, "perturbation_fraction")) < 1e-12
        }
        ax[1].scatter(
            x,
            [refine_by_group.get(r["sensitivity_group_id"], np.nan) for r in bases],
            color="black",
            marker="D",
            s=36,
            label="nk=32 five-offset",
            zorder=3,
        )
    ax[1].set_xticks(x)
    ax[1].set_xticklabels([label(r["sensitivity_group_id"]) for r in bases], rotation=35, ha="right")
    ax[1].axhline(0.0, color="#666666", linewidth=1)

    fillings = sorted({f(r, "target_filling_per_site") for r in rows})
    for group_id in GROUP_ORDER:
        y = []
        for filling in fillings:
            subset = [
                r
                for r in rows
                if r["sensitivity_group_id"] == group_id
                and abs(f(r, "target_filling_per_site") - filling) < 1e-12
                and abs(f(r, "perturbation_fraction")) < 1e-12
            ]
            y.append(f(subset[0], "normalized_central_slope_per_fraction") if subset else np.nan)
        ax[2].plot(fillings, y, marker="o", color=color_for(group_id), label=label(group_id))

    heat = np.full((len(fillings), len(GROUP_ORDER)), np.nan)
    for i, filling in enumerate(fillings):
        for j, group_id in enumerate(GROUP_ORDER):
            subset = [
                r
                for r in rows
                if r["sensitivity_group_id"] == group_id
                and abs(f(r, "target_filling_per_site") - filling) < 1e-12
                and abs(f(r, "perturbation_fraction")) < 1e-12
            ]
            if subset:
                heat[i, j] = f(subset[0], "central_slope_per_fraction")
    vmax = float(np.nanmax(np.abs(heat)))
    im = ax[3].imshow(heat, cmap="coolwarm", vmin=-vmax, vmax=vmax, aspect="auto")
    ax[3].set_xticks(np.arange(len(GROUP_ORDER)))
    ax[3].set_xticklabels([label(g) for g in GROUP_ORDER], rotation=35, ha="right")
    ax[3].set_yticks(np.arange(len(fillings)))
    ax[3].set_yticklabels([f"{v:.2f}" for v in fillings])
    for i in range(len(fillings)):
        for j in range(len(GROUP_ORDER)):
            ax[3].text(j, i, f"{heat[i, j]:+.3f}", ha="center", va="center", fontsize=8)
    fig.colorbar(im, ax=ax[3], fraction=0.046, pad=0.04, label="central slope")

    ax[0].set_title("Local Sensitivity At Filling 1.50")
    ax[0].set_xlabel("parameter perturbation (%)")
    ax[0].set_ylabel("D phase twist")
    ax[0].grid(True, alpha=0.25)
    ax[0].legend(frameon=False, fontsize=8)

    ax[1].set_title("Central Slopes At Filling 1.50")
    ax[1].set_ylabel("dD / d(fraction)")
    ax[1].grid(True, axis="y", alpha=0.25)
    ax[1].legend(frameon=False, fontsize=8)

    ax[2].set_title("Normalized Slopes Versus Filling")
    ax[2].set_xlabel("target filling per site")
    ax[2].set_ylabel("(dD / d fraction) / D0")
    ax[2].axhline(0.0, color="#666666", linewidth=1)
    ax[2].grid(True, alpha=0.25)
    ax[2].legend(frameon=False, fontsize=8)

    ax[3].set_title("Central-Slope Ranking")
    ax[3].set_ylabel("target filling per site")

    out = root / "figures" / "prb2023_multihop_sensitivity_v1.png"
    fig.savefig(out, dpi=180)
    print(f"WROTE {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
