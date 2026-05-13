#!/usr/bin/env python3
"""Run Phase 1 single-point smoke test for the bilayer nickelate model."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
import sys

from nickelate_sw_model import load_parameter_sets, run_single_point


def project_dir() -> Path:
    return Path(__file__).resolve().parents[1]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--parameter-set",
        default="npj2026_25gpa_nn_literature_anchor",
        help="Parameter set id in models/model_parameter_sets_v1.json",
    )
    parser.add_argument("--kmesh", type=int, default=32)
    parser.add_argument("--delta0", type=float, default=0.01)
    parser.add_argument("--eta-z", type=float, default=1.0)
    parser.add_argument("--smearing", type=float, default=1e-3)
    parser.add_argument(
        "--channels",
        nargs="+",
        default=["mirror_s_pm", "d_x2_y2", "orbital_selective_s"],
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Output CSV path. Defaults to results/single_point_smoke_test.csv",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    root = project_dir()
    param_path = root / "models" / "model_parameter_sets_v1.json"
    params = load_parameter_sets(param_path)
    if args.parameter_set not in params:
        valid = ", ".join(sorted(params))
        raise SystemExit(f"Unknown parameter set {args.parameter_set}. Valid: {valid}")
    rows = run_single_point(
        params[args.parameter_set],
        kmesh_n=args.kmesh,
        delta0=args.delta0,
        channels=args.channels,
        eta_z=args.eta_z,
        smearing=args.smearing,
    )
    out = Path(args.output) if args.output else root / "results" / "single_point_smoke_test.csv"
    out.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = []
    seen = set()
    for row in rows:
        for key in row:
            if key not in seen:
                fieldnames.append(key)
                seen.add(key)
    with out.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"WROTE {out}")
    for row in rows:
        print(
            row["pairing_channel"],
            "mu=", f"{row['mu']:.6f}",
            "Dxx_total=", f"{row['Dxx_total']:.6e}",
            "Dxx_geom_fraction=", f"{row['Dxx_geom_fraction']:.6e}",
            "channel_error=", f"{row['Dxx_channel_sum_error']:.3e}",
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())

