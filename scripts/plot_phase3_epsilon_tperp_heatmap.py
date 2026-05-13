#!/usr/bin/env python3
"""Plot Phase 3e epsilon_x versus tperp heat maps."""

from __future__ import annotations

import csv
from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def project_dir() -> Path:
    return Path(__file__).resolve().parents[1]


def read_rows(path: Path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def f(row, key: str) -> float:
    value = row.get(key, "")
    return float(value) if value != "" else float("nan")


def grid_for(rows, filling: float, value_key: str):
    subset = [
        r
        for r in rows
        if abs(f(r, "target_filling_per_site") - filling) < 1e-12
    ]
    eps_values = sorted({f(r, "epsilon_x") for r in subset})
    t_values = sorted({f(r, "t_zz_interlayer") for r in subset})
    grid = np.full((len(t_values), len(eps_values)), np.nan)
    for row in subset:
        i = t_values.index(f(row, "t_zz_interlayer"))
        j = eps_values.index(f(row, "epsilon_x"))
        grid[i, j] = f(row, value_key)
    return np.array(eps_values), np.array(t_values), grid


def add_anchor_markers(ax, show_labels: bool) -> None:
    anchors = [
        ("0 GPa", 0.474, 0.603),
        ("25 GPa", 0.506, 0.666),
        ("50 GPa", 0.551, 0.719),
    ]
    for text, eps, tperp in anchors:
        ax.scatter(
            [eps],
            [tperp],
            marker="D",
            s=42,
            c="white",
            edgecolor="black",
            linewidth=0.8,
            zorder=4,
        )
        if show_labels:
            ax.text(
                eps + 0.004,
                tperp + 0.004,
                text,
                fontsize=8,
                color="black",
                zorder=5,
            )


def main() -> int:
    root = project_dir()
    rows = read_rows(root / "results" / "scan_phase3_epsilon_tperp_heatmap_v1.csv")
    rows = [r for r in rows if r["pairing_channel"] == "mirror_s_pm"]
    fillings = sorted({f(r, "target_filling_per_site") for r in rows})

    fig, axes = plt.subplots(2, len(fillings), figsize=(4.8 * len(fillings), 8.2), constrained_layout=True)
    if len(fillings) == 1:
        axes = np.array([[axes[0]], [axes[1]]])

    stiffness_grids = []
    delta_grids = []
    for filling in fillings:
        _, _, stiffness = grid_for(rows, filling, "D_phase_twist_mean_xy_offsets")
        _, _, delta = grid_for(rows, filling, "D_phase_twist_delta_vs_low_tperp_same_epsilon")
        stiffness_grids.append(stiffness)
        delta_grids.append(delta)

    vmin = min(float(np.nanmin(g)) for g in stiffness_grids)
    vmax = max(float(np.nanmax(g)) for g in stiffness_grids)
    abs_delta = max(float(np.nanmax(np.abs(g))) for g in delta_grids)

    for col, filling in enumerate(fillings):
        eps, tperp, stiffness = grid_for(rows, filling, "D_phase_twist_mean_xy_offsets")
        _, _, delta = grid_for(rows, filling, "D_phase_twist_delta_vs_low_tperp_same_epsilon")

        im0 = axes[0, col].imshow(
            stiffness,
            origin="lower",
            aspect="auto",
            extent=[eps.min(), eps.max(), tperp.min(), tperp.max()],
            cmap="viridis",
            vmin=vmin,
            vmax=vmax,
        )
        axes[0, col].set_title(f"D phase twist, filling={filling:.2f}")
        add_anchor_markers(axes[0, col], show_labels=(col == 0))

        im1 = axes[1, col].imshow(
            delta,
            origin="lower",
            aspect="auto",
            extent=[eps.min(), eps.max(), tperp.min(), tperp.max()],
            cmap="coolwarm",
            vmin=-abs_delta,
            vmax=abs_delta,
        )
        axes[1, col].set_title(f"Delta vs tperp=0.550, filling={filling:.2f}")
        add_anchor_markers(axes[1, col], show_labels=False)
        try:
            axes[1, col].contour(
                eps,
                tperp,
                delta,
                levels=[0.0],
                colors="black",
                linewidths=1.2,
            )
        except ValueError:
            pass

        for row in range(2):
            axes[row, col].set_xlabel("epsilon_x (eV)")
            axes[row, col].set_ylabel("t_zz interlayer (eV)")
            axes[row, col].grid(False)

    fig.colorbar(im0, ax=axes[0, :], shrink=0.86, label="D phase twist")
    fig.colorbar(im1, ax=axes[1, :], shrink=0.86, label="Delta D vs low tperp")

    out = root / "figures" / "phase3_epsilon_tperp_heatmap_v1.png"
    fig.savefig(out, dpi=180)
    print(f"WROTE {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
