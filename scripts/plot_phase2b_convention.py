#!/usr/bin/env python3
"""Plot Phase 2b convention and integration checks."""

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
    comparison = read_rows(root / "results" / "phase2b_convention_comparison.csv")
    offset = read_rows(root / "results" / "phase2b_offset_phase_twist.csv")
    q_sens = read_rows(root / "results" / "phase2b_phase_gradient_sensitivity.csv")

    summary = [r for r in offset if r["test"] == "offset_phase_twist_summary"]
    comparison.sort(key=lambda r: int(r["kmesh"]))
    summary.sort(key=lambda r: int(r["kmesh"]))
    q_sens.sort(key=lambda r: float(r["phase_gradient_step"]), reverse=True)

    fig, axes = plt.subplots(1, 3, figsize=(15, 4), constrained_layout=True)

    k = [int(r["kmesh"]) for r in comparison]
    axes[0].plot(k, [float(r["Dxx_phase_twist"]) for r in comparison], marker="o", label="phase twist")
    axes[0].plot(k, [float(r["Dxx_kubo_phase1_plus"]) for r in comparison], marker="o", label="phase1 plus")
    axes[0].plot(k, [float(r["Dxx_kubo_bcs_density"]) for r in comparison], marker="o", label="Kubo bcs-density")
    axes[0].set_title("Convention Comparison")
    axes[0].set_xlabel("k-mesh")
    axes[0].set_ylabel("Dxx")

    ks = [int(r["kmesh"]) for r in summary]
    means = [float(r["Dxx_phase_twist_mean_offsets"]) for r in summary]
    stds = [float(r["Dxx_phase_twist_std_offsets"]) for r in summary]
    axes[1].errorbar(ks, means, yerr=stds, marker="o", capsize=3)
    axes[1].set_title("Offset-Averaged Phase Twist")
    axes[1].set_xlabel("k-mesh")
    axes[1].set_ylabel("Dxx phase twist")

    q = [float(r["phase_gradient_step"]) for r in q_sens]
    vals = [float(r["Dxx_phase_twist"]) for r in q_sens]
    axes[2].plot(q, vals, marker="o")
    axes[2].invert_xaxis()
    axes[2].set_title("Phase-Gradient Step Sensitivity")
    axes[2].set_xlabel("phase-gradient step")
    axes[2].set_ylabel("Dxx phase twist")

    for ax in axes:
        ax.grid(True, alpha=0.25)
        ax.legend(frameon=False, fontsize=8) if ax is axes[0] else None

    out = root / "figures" / "phase2b_convention_and_twist_qc.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=180)
    print(f"WROTE {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

