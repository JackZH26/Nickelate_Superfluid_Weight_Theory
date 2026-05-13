#!/usr/bin/env python3
"""Plot Phase PRB-3 multihop numerical robustness tests."""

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


def label_group(group_id: str) -> str:
    return {
        "t1_xx_magnitude": "|t1_xx|",
        "t1_xz_magnitude": "|t1_xz|",
        "t0z_zz_magnitude": "|t0z_zz|",
    }.get(group_id, group_id)


def color_for_group(group_id: str) -> str:
    return {
        "t1_xx_magnitude": "#ff7f0e",
        "t1_xz_magnitude": "#d62728",
        "t0z_zz_magnitude": "#7f7f7f",
    }.get(group_id, "#444444")


def color_for_offset(offset_mode: str) -> str:
    return {
        "centered": "#1f77b4",
        "three": "#2ca02c",
        "five": "#9467bd",
    }.get(offset_mode, "#444444")


def main() -> int:
    root = project_dir()
    rob = read_rows(root / "results" / "prb2023_multihop_robustness_v1.csv")
    rank = read_rows(root / "results" / "prb2023_multihop_ranking_stress_v1.csv")

    fig, axes = plt.subplots(2, 2, figsize=(13, 8.5), constrained_layout=True)
    ax = axes.ravel()

    k_rows = [r for r in rob if r["test_id"] == "kmesh_offset_convergence"]
    for offset_mode in ["centered", "three", "five"]:
        subset = [r for r in k_rows if r["offset_mode"] == offset_mode]
        subset.sort(key=lambda r: f(r, "kmesh"))
        ax[0].errorbar(
            [f(r, "kmesh") for r in subset],
            [f(r, "D_phase_twist_mean_xy_offsets") for r in subset],
            yerr=[f(r, "D_phase_twist_std_xy_offsets") for r in subset],
            marker="o",
            capsize=2,
            color=color_for_offset(offset_mode),
            label=offset_mode,
        )

    q_rows = [r for r in rob if r["test_id"] == "phase_gradient_step_sensitivity"]
    q_rows.sort(key=lambda r: f(r, "phase_gradient_step"), reverse=True)
    ax[1].plot(
        [f(r, "phase_gradient_step") for r in q_rows],
        [f(r, "D_phase_twist_mean_xy_offsets") for r in q_rows],
        marker="o",
        color="#1f77b4",
    )
    ax[1].set_xscale("log")
    ax[1].invert_xaxis()
    q_ticks = [f(r, "phase_gradient_step") for r in q_rows]
    ax[1].set_xticks(q_ticks)
    ax[1].set_xticklabels([f"{q:g}" for q in q_ticks])

    d_rows = [r for r in rob if r["test_id"] == "gap_amplitude_sensitivity"]
    d_rows.sort(key=lambda r: f(r, "Delta0"))
    ax[2].plot(
        [f(r, "Delta0") for r in d_rows],
        [f(r, "D_phase_twist_mean_xy_offsets") for r in d_rows],
        marker="o",
        color="#2ca02c",
    )

    baseline_rank = [r for r in rank if abs(f(r, "perturbation_fraction")) < 1e-12]
    settings = []
    for row in baseline_rank:
        if row["setting_id"] not in settings:
            settings.append(row["setting_id"])
    x = list(range(len(settings)))
    for group_id in ["t1_xx_magnitude", "t1_xz_magnitude", "t0z_zz_magnitude"]:
        y = []
        for setting in settings:
            subset = [
                r
                for r in baseline_rank
                if r["setting_id"] == setting and r["sensitivity_group_id"] == group_id
            ]
            y.append(f(subset[0], "normalized_central_slope_per_fraction") if subset else float("nan"))
        ax[3].plot(x, y, marker="o", color=color_for_group(group_id), label=label_group(group_id))

    ax[0].set_title("k-Mesh And Offset Convergence")
    ax[0].set_xlabel("kmesh")
    ax[0].set_ylabel("D phase twist")
    ax[0].grid(True, alpha=0.25)
    ax[0].legend(frameon=False, fontsize=8)

    ax[1].set_title("Phase-Gradient Step Sensitivity")
    ax[1].set_xlabel("q")
    ax[1].set_ylabel("D phase twist")
    ax[1].grid(True, alpha=0.25)

    ax[2].set_title("Gap-Amplitude Sensitivity")
    ax[2].set_xlabel("Delta0 (eV)")
    ax[2].set_ylabel("D phase twist")
    ax[2].grid(True, alpha=0.25)

    ax[3].set_title("Ranking Stress Test")
    ax[3].set_xticks(x)
    ax[3].set_xticklabels(
        [
            "24/3/q.005/D.01",
            "32/5/q.005/D.01",
            "32/5/q.0025/D.01",
            "32/3/q.005/D.005",
            "32/3/q.005/D.02",
        ],
        rotation=25,
        ha="right",
    )
    ax[3].set_ylabel("(dD / d fraction) / D0")
    ax[3].axhline(0.0, color="#666666", linewidth=1)
    ax[3].grid(True, alpha=0.25)
    ax[3].legend(frameon=False, fontsize=8)

    out = root / "figures" / "prb2023_multihop_robustness_v1.png"
    fig.savefig(out, dpi=180)
    print(f"WROTE {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
