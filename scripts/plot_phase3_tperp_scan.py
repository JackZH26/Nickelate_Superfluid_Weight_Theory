#!/usr/bin/env python3
"""Plot Phase 3 interlayer hopping scan."""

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


def main() -> int:
    root = project_dir()
    rows = read_rows(root / "results" / "scan_tperp_v1.csv")
    channels = []
    for row in rows:
        channel = row["pairing_channel"]
        if channel not in channels:
            channels.append(channel)

    fig, axes = plt.subplots(2, 2, figsize=(12, 8), constrained_layout=True)
    colors = {
        "mirror_s_pm": "#1f77b4",
        "d_x2_y2": "#d62728",
        "orbital_selective_s": "#2ca02c",
    }
    for channel in channels:
        subset = [r for r in rows if r["pairing_channel"] == channel]
        subset.sort(key=lambda r: float(r["t_zz_interlayer"]))
        x = [float(r["t_zz_interlayer"]) for r in subset]
        twist = [float(r["D_phase_twist_mean_xy_offsets"]) for r in subset]
        twist_std = [float(r["D_phase_twist_std_xy_offsets"]) for r in subset]
        geom_frac = [float(r["Dxx_phase1_plus_geom_fraction_centered"]) for r in subset]
        geom_abs = [float(r["Dxx_phase1_plus_geom_centered"]) for r in subset]
        z_weight = [float(r["orbital_weight_z_near_EF"]) for r in subset]
        color = colors.get(channel, None)
        axes[0, 0].errorbar(x, twist, yerr=twist_std, marker="o", capsize=2, label=channel, color=color)
        axes[0, 1].plot(x, geom_frac, marker="o", label=channel, color=color)
        axes[1, 0].plot(x, geom_abs, marker="o", label=channel, color=color)
        axes[1, 1].plot(x, z_weight, marker="o", label=channel, color=color)

    for ax in axes.ravel():
        ax.axvline(0.603, color="#777777", linestyle="--", linewidth=1, alpha=0.6)
        ax.axvline(0.666, color="#111111", linestyle="--", linewidth=1, alpha=0.75)
        ax.axvline(0.719, color="#777777", linestyle="--", linewidth=1, alpha=0.6)
        ax.grid(True, alpha=0.25)
        ax.set_xlabel("t_zz interlayer (eV)")
        ax.legend(frameon=False, fontsize=8)

    axes[0, 0].set_title("Phase-Twist Total Stiffness")
    axes[0, 0].set_ylabel("D phase twist")
    axes[0, 1].set_title("Band-Basis Geometric Diagnostic")
    axes[0, 1].set_ylabel("phase1_plus geom / total")
    axes[1, 0].set_title("Interband-Current Diagnostic Magnitude")
    axes[1, 0].set_ylabel("phase1_plus geom")
    axes[1, 1].set_title("Near-EF dz2 Weight")
    axes[1, 1].set_ylabel("dz2 weight")

    out = root / "figures" / "phase3_tperp_scan_v1.png"
    fig.savefig(out, dpi=180)
    legacy = root / "figures" / "geom_fraction_vs_tperp.png"
    fig.savefig(legacy, dpi=180)
    print(f"WROTE {out}")
    print(f"WROTE {legacy}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

