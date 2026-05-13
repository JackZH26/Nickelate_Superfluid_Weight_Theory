#!/usr/bin/env python3
"""Plot supplemental remote-hopping split for Phase PRB-2."""

from __future__ import annotations

import csv
from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


GROUP_ORDER = [
    "remote_hoppings_all",
    "inplane_remote_hoppings",
    "interlayer_remote_hoppings",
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
        "remote_hoppings_all": "remote all",
        "inplane_remote_hoppings": "in-plane remote",
        "interlayer_remote_hoppings": "interlayer remote",
    }
    return labels.get(group_id, group_id)


def color_for(group_id: str) -> str:
    colors = {
        "remote_hoppings_all": "#9467bd",
        "inplane_remote_hoppings": "#2ca02c",
        "interlayer_remote_hoppings": "#8c564b",
    }
    return colors.get(group_id, "#444444")


def rows_for(rows, group_id: str, filling: float):
    subset = [
        r
        for r in rows
        if r["sensitivity_group_id"] == group_id
        and abs(f(r, "target_filling_per_site") - filling) < 1e-12
    ]
    subset.sort(key=lambda r: f(r, "perturbation_fraction"))
    return subset


def baseline_rows(rows, filling: float):
    out = []
    for group_id in GROUP_ORDER:
        subset = [
            r
            for r in rows_for(rows, group_id, filling)
            if abs(f(r, "perturbation_fraction")) < 1e-12
        ]
        if subset:
            out.append(subset[0])
    return out


def main() -> int:
    root = project_dir()
    original = read_rows(root / "results" / "prb2023_multihop_sensitivity_v1.csv")
    split = read_rows(root / "results" / "prb2023_multihop_remote_split_v1.csv")
    rows = [
        r
        for r in original + split
        if r["sensitivity_group_id"] in GROUP_ORDER
        and r["pairing_channel"] == "mirror_s_pm"
    ]
    refine_path = root / "results" / "prb2023_multihop_remote_split_refine_1p50_v1.csv"
    refine = read_rows(refine_path) if refine_path.exists() else []

    fig, axes = plt.subplots(1, 3, figsize=(14, 4.5), constrained_layout=True)

    filling = 1.50
    for group_id in GROUP_ORDER:
        subset = rows_for(rows, group_id, filling)
        if not subset:
            continue
        axes[0].plot(
            [100.0 * f(r, "perturbation_fraction") for r in subset],
            [f(r, "D_phase_twist_mean_xy_offsets") for r in subset],
            marker="o",
            color=color_for(group_id),
            label=label(group_id),
        )

    base = baseline_rows(rows, filling)
    x = np.arange(len(base))
    axes[1].bar(
        x,
        [f(r, "central_slope_per_fraction") for r in base],
        color=[color_for(r["sensitivity_group_id"]) for r in base],
        alpha=0.85,
    )
    if refine:
        refine_base = [
            r
            for r in refine
            if abs(f(r, "target_filling_per_site") - filling) < 1e-12
            and abs(f(r, "perturbation_fraction")) < 1e-12
        ]
        refine_by_group = {
            r["sensitivity_group_id"]: f(r, "central_slope_per_fraction")
            for r in refine_base
        }
        axes[1].scatter(
            x,
            [refine_by_group.get(r["sensitivity_group_id"], np.nan) for r in base],
            color="black",
            marker="D",
            s=36,
            label="nk=32 five-offset",
            zorder=3,
        )
    axes[1].set_xticks(x)
    axes[1].set_xticklabels([label(r["sensitivity_group_id"]) for r in base], rotation=25, ha="right")

    fillings = sorted({f(r, "target_filling_per_site") for r in rows})
    for group_id in GROUP_ORDER:
        y = []
        for fill in fillings:
            subset = [
                r
                for r in rows_for(rows, group_id, fill)
                if abs(f(r, "perturbation_fraction")) < 1e-12
            ]
            y.append(f(subset[0], "normalized_central_slope_per_fraction") if subset else np.nan)
        axes[2].plot(fillings, y, marker="o", color=color_for(group_id), label=label(group_id))

    axes[0].set_title("Remote Split At Filling 1.50")
    axes[0].set_xlabel("parameter perturbation (%)")
    axes[0].set_ylabel("D phase twist")
    axes[0].grid(True, alpha=0.25)
    axes[0].legend(frameon=False, fontsize=8)

    axes[1].set_title("Central Slopes At Filling 1.50")
    axes[1].set_ylabel("dD / d(fraction)")
    axes[1].axhline(0.0, color="#666666", linewidth=1)
    axes[1].grid(True, axis="y", alpha=0.25)
    axes[1].legend(frameon=False, fontsize=8)

    axes[2].set_title("Normalized Slopes Versus Filling")
    axes[2].set_xlabel("target filling per site")
    axes[2].set_ylabel("(dD / d fraction) / D0")
    axes[2].axhline(0.0, color="#666666", linewidth=1)
    axes[2].grid(True, alpha=0.25)
    axes[2].legend(frameon=False, fontsize=8)

    out = root / "figures" / "prb2023_multihop_remote_split_v1.png"
    fig.savefig(out, dpi=180)
    print(f"WROTE {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
