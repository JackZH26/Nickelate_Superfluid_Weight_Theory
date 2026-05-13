#!/usr/bin/env python3
"""Plot Phase 2 k-mesh convergence."""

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
    rows = read_rows(root / "results" / "qc_convergence_table.csv")
    channels = []
    for row in rows:
        channel = row["pairing_channel"]
        if channel not in channels:
            channels.append(channel)

    fig, axes = plt.subplots(2, 2, figsize=(11, 8), constrained_layout=True)
    for channel in channels:
        subset = [r for r in rows if r["pairing_channel"] == channel]
        subset.sort(key=lambda r: int(r["kmesh"]))
        k = [int(r["kmesh"]) for r in subset]
        total = [float(r["Dxx_total"]) for r in subset]
        geom_fraction = [float(r["Dxx_geom_fraction"]) for r in subset]
        plus_total = [float(r["Dxx_phase1_plus_total"]) for r in subset]
        plus_geom_fraction = [float(r["Dxx_phase1_plus_geom_fraction"]) for r in subset]
        axes[0, 0].plot(k, total, marker="o", label=channel)
        axes[0, 1].plot(k, geom_fraction, marker="o", label=channel)
        axes[1, 0].plot(k, plus_total, marker="o", label=channel)
        axes[1, 1].plot(k, plus_geom_fraction, marker="o", label=channel)

    axes[0, 0].set_title("BCS-Density Convention: Total")
    axes[0, 1].set_title("BCS-Density Convention: Signed Fraction")
    axes[1, 0].set_title("Phase-1 Plus Convention: Total")
    axes[1, 1].set_title("Phase-1 Plus Convention: Fraction")
    axes[0, 0].set_ylabel("Dxx total")
    axes[0, 1].set_ylabel("Dxx geom / Dxx total")
    axes[1, 0].set_ylabel("Dxx total")
    axes[1, 1].set_ylabel("Dxx geom / Dxx total")
    for ax in axes.ravel():
        ax.set_xlabel("k-mesh")
        ax.grid(True, alpha=0.25)
        ax.legend(frameon=False, fontsize=8)

    out = root / "figures" / "qc_kmesh_convergence.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=180)
    print(f"WROTE {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
