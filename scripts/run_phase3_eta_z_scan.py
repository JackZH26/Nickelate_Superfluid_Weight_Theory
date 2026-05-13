#!/usr/bin/env python3
"""Phase 3f scan: orbital-selective dz2 gap amplitude eta_z."""

from __future__ import annotations

import argparse
from dataclasses import replace
from pathlib import Path
import sys
from typing import List

import numpy as np

from nickelate_sw_model import load_parameter_sets
from run_phase3_parameter_attribution import attribution_parameter_set, group_by_id
from run_phase3_pressure_path_scan import offsets_from_mode, row_parameter_fields
from run_phase3_tperp_scan import (
    Row,
    centered_current_diagnostic,
    phase_twist_offset_summary,
    write_csv,
)


DEFAULT_GROUPS = ["tperp_only", "t_xx_only", "t_xz_only", "all_coupled"]


def project_dir() -> Path:
    return Path(__file__).resolve().parents[1]


def with_target_filling(ps, filling: float):
    return replace(
        ps,
        parameter_set_id=f"{ps.parameter_set_id}_fill_{filling:.3f}",
        target_filling_per_site=filling,
        target_filling_per_unit_cell=None,
    )


def add_eta_metrics(rows: List[Row]) -> None:
    fillings = sorted({float(r["target_filling_per_site"]) for r in rows})
    etas = sorted({float(r["eta_z"]) for r in rows})
    groups = sorted({str(r["attribution_group_id"]) for r in rows})
    for filling in fillings:
        for eta_z in etas:
            subset = [
                r
                for r in rows
                if abs(float(r["target_filling_per_site"]) - filling) < 1e-12
                and abs(float(r["eta_z"]) - eta_z) < 1e-12
            ]
            base_rows = [
                r
                for r in subset
                if r["attribution_group_id"] == "all_coupled"
                and abs(float(r["lambda_group_path"])) < 1e-12
            ]
            endpoint_rows = [
                r
                for r in subset
                if r["attribution_group_id"] == "all_coupled"
                and abs(float(r["lambda_group_path"]) - 1.0) < 1e-12
            ]
            if not base_rows or not endpoint_rows:
                continue
            base_value = float(base_rows[0]["D_phase_twist_mean_xy_offsets"])
            full_gain = (
                float(endpoint_rows[0]["D_phase_twist_mean_xy_offsets"]) - base_value
            )
            for group in groups:
                group_rows = [r for r in subset if r["attribution_group_id"] == group]
                for row in group_rows:
                    value = float(row["D_phase_twist_mean_xy_offsets"])
                    delta = value - base_value
                    row["D_phase_twist_delta_from_eta_baseline"] = delta
                    row["D_phase_twist_pct_change_from_eta_baseline"] = (
                        100.0 * delta / base_value if abs(base_value) > 1e-12 else np.nan
                    )
                    row["D_phase_twist_share_of_all_coupled_endpoint_gain"] = (
                        delta / full_gain if abs(full_gain) > 1e-12 else np.nan
                    )


def run_scan(args: argparse.Namespace) -> List[Row]:
    root = project_dir()
    params = load_parameter_sets(root / "models" / "model_parameter_sets_v1.json")
    p0 = params["natcomm2024_0gpa_nn_pressure_endpoint"]
    p50 = params["natcomm2024_50gpa_nn_pressure_endpoint"]
    lookup = group_by_id()
    groups = []
    for group_id in args.groups:
        if group_id not in lookup:
            raise ValueError(f"Unknown group: {group_id}")
        groups.append(lookup[group_id])

    offsets = offsets_from_mode(args.offset_mode)
    rows: List[Row] = []
    for filling in args.fillings:
        print("FILLING", f"{filling:.3f}", flush=True)
        for eta_z in args.eta_z_values:
            print("ETA_Z", f"{eta_z:.3f}", flush=True)
            for group in groups:
                print("GROUP", group["id"], flush=True)
                for lam in args.lambdas:
                    ps = attribution_parameter_set(p0, p50, group, lam)
                    ps = with_target_filling(ps, filling)
                    twist = phase_twist_offset_summary(
                        ps,
                        args.kmesh,
                        "orbital_selective_s",
                        args.delta0,
                        eta_z,
                        args.phase_gradient_step,
                        offsets,
                    )
                    diag = centered_current_diagnostic(
                        ps,
                        args.kmesh,
                        "orbital_selective_s",
                        args.delta0,
                        eta_z,
                    )
                    row: Row = {
                        "scan": "phase3f_eta_z_scan_v1",
                        "attribution_group_id": group["id"],
                        "attribution_group_label": group["label"],
                        "moved_parameter_keys": ";".join(group["keys"]),
                        "lambda_group_path": lam,
                        "pressure_proxy_gpa": 50.0 * lam,
                        "target_filling_per_site": filling,
                        "pairing_channel": "orbital_selective_s",
                        "kmesh": args.kmesh,
                        "offset_count": len(offsets),
                        "phase_gradient_step": args.phase_gradient_step,
                        "Delta0": args.delta0,
                        "eta_z": eta_z,
                        "endpoint_0gpa_parameter_set_id": p0.parameter_set_id,
                        "endpoint_50gpa_parameter_set_id": p50.parameter_set_id,
                        "interlayer_sign_policy": "absolute_value_to_match_npj2026_layer_gauge",
                    }
                    row.update(row_parameter_fields(ps))
                    row.update(twist)
                    row.update(diag)
                    rows.append(row)
                    print(
                        "  lambda",
                        f"{lam:.3f}",
                        "Dtwist",
                        f"{twist['D_phase_twist_mean_xy_offsets']:.8e}",
                        "mu",
                        f"{twist['mu_mean_offsets']:.5f}",
                        "fill",
                        f"{twist['actual_filling_mean_offsets']:.5f}",
                        flush=True,
                    )
    add_eta_metrics(rows)
    return rows


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--kmesh", type=int, default=28)
    parser.add_argument("--phase-gradient-step", type=float, default=0.005)
    parser.add_argument("--delta0", type=float, default=0.01)
    parser.add_argument(
        "--offset-mode",
        choices=["centered", "three", "five"],
        default="three",
    )
    parser.add_argument("--groups", nargs="+", default=DEFAULT_GROUPS)
    parser.add_argument(
        "--fillings",
        nargs="+",
        type=float,
        default=[1.35, 1.50, 1.65],
    )
    parser.add_argument(
        "--eta-z-values",
        nargs="+",
        type=float,
        default=[0.25, 0.50, 0.75, 1.00, 1.50, 2.00, 3.00],
    )
    parser.add_argument("--lambdas", nargs="+", type=float, default=[0.0, 1.0])
    parser.add_argument(
        "--output",
        default="scan_phase3_eta_z_v1.csv",
        help="Output filename under results/.",
    )
    return parser.parse_args()


def main() -> int:
    root = project_dir()
    args = parse_args()
    rows = run_scan(args)
    out = root / "results" / args.output
    write_csv(out, rows)
    print("WROTE", out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
