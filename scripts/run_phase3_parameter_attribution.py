#!/usr/bin/env python3
"""Phase 3c scan: one-parameter-group pressure-path attribution."""

from __future__ import annotations

import argparse
from dataclasses import replace
from pathlib import Path
import sys
from typing import Dict, List

import numpy as np

from nickelate_sw_model import ParameterSet, load_parameter_sets
from run_phase3_pressure_path_scan import (
    gauge_fixed_tb,
    offsets_from_mode,
    row_parameter_fields,
)
from run_phase3_tperp_scan import (
    Row,
    centered_current_diagnostic,
    phase_twist_offset_summary,
    write_csv,
)


PARAMETER_GROUPS = [
    {
        "id": "tperp_only",
        "label": "interlayer t_perp only",
        "keys": ["t_zz_interlayer"],
    },
    {
        "id": "t_xx_only",
        "label": "in-plane dx2-y2 hopping only",
        "keys": ["t_xx_nn_x", "t_xx_nn_y"],
    },
    {
        "id": "t_zz_inplane_only",
        "label": "in-plane dz2 hopping only",
        "keys": ["t_zz_nn_x", "t_zz_nn_y"],
    },
    {
        "id": "t_xz_only",
        "label": "in-plane x-z hybridization only",
        "keys": ["t_xz_nn_x", "t_xz_nn_y"],
    },
    {
        "id": "epsilon_x_only",
        "label": "crystal-field epsilon_x only",
        "keys": ["epsilon_x"],
    },
    {
        "id": "all_except_tperp",
        "label": "all pressure-like changes except t_perp",
        "keys": [
            "epsilon_x",
            "t_xx_nn_x",
            "t_xx_nn_y",
            "t_zz_nn_x",
            "t_zz_nn_y",
            "t_xz_nn_x",
            "t_xz_nn_y",
        ],
    },
    {
        "id": "all_coupled",
        "label": "all pressure-like changes together",
        "keys": [
            "epsilon_x",
            "t_xx_nn_x",
            "t_xx_nn_y",
            "t_zz_nn_x",
            "t_zz_nn_y",
            "t_xz_nn_x",
            "t_xz_nn_y",
            "t_zz_interlayer",
        ],
    },
]


def project_dir() -> Path:
    return Path(__file__).resolve().parents[1]


def group_by_id() -> Dict[str, dict]:
    return {g["id"]: g for g in PARAMETER_GROUPS}


def interpolate_selected(tb0: dict, tb50: dict, selected_keys: List[str], lam: float) -> dict:
    out = dict(tb0)
    for key in selected_keys:
        out[key] = (1.0 - lam) * float(tb0[key]) + lam * float(tb50[key])
    return out


def attribution_parameter_set(
    p0: ParameterSet,
    p50: ParameterSet,
    group: dict,
    lam: float,
) -> ParameterSet:
    tb0 = gauge_fixed_tb(p0)
    tb50 = gauge_fixed_tb(p50)
    tb = interpolate_selected(tb0, tb50, group["keys"], lam)
    return replace(
        p0,
        parameter_set_id=(
            f"natcomm2024_phase3c_{group['id']}_lambda_{lam:.3f}"
        ),
        source_id="natcomm_2024_structural_spm_phase3c_parameter_attribution",
        tb=tb,
        target_filling_per_site=1.5,
        target_filling_per_unit_cell=None,
    )


def add_attribution_metrics(rows: List[Row]) -> None:
    channels = sorted({str(r["pairing_channel"]) for r in rows})
    groups = sorted({str(r["attribution_group_id"]) for r in rows})
    for channel in channels:
        channel_rows = [r for r in rows if r["pairing_channel"] == channel]
        base_rows = [
            r
            for r in channel_rows
            if r["attribution_group_id"] == "all_coupled"
            and abs(float(r["lambda_group_path"])) < 1e-12
        ]
        if not base_rows:
            continue
        base_value = float(base_rows[0]["D_phase_twist_mean_xy_offsets"])
        all_by_lambda = {
            float(r["lambda_group_path"]): float(r["D_phase_twist_mean_xy_offsets"])
            for r in channel_rows
            if r["attribution_group_id"] == "all_coupled"
        }
        full_gain = all_by_lambda.get(1.0, np.nan) - base_value
        for group in groups:
            subset = [r for r in channel_rows if r["attribution_group_id"] == group]
            for row in subset:
                lam = float(row["lambda_group_path"])
                value = float(row["D_phase_twist_mean_xy_offsets"])
                delta = value - base_value
                all_delta_same_lambda = all_by_lambda.get(lam, np.nan) - base_value
                row["D_phase_twist_delta_from_0gpa"] = delta
                row["D_phase_twist_pct_change_from_0gpa"] = (
                    100.0 * delta / base_value if abs(base_value) > 1e-12 else np.nan
                )
                row["D_phase_twist_fraction_of_all_gain_same_lambda"] = (
                    delta / all_delta_same_lambda
                    if abs(all_delta_same_lambda) > 1e-12
                    else np.nan
                )
                row["D_phase_twist_fraction_of_full_endpoint_gain"] = (
                    delta / full_gain if abs(full_gain) > 1e-12 else np.nan
                )


def run_scan(args: argparse.Namespace) -> List[Row]:
    root = project_dir()
    params = load_parameter_sets(root / "models" / "model_parameter_sets_v1.json")
    p0 = params["natcomm2024_0gpa_nn_pressure_endpoint"]
    p50 = params["natcomm2024_50gpa_nn_pressure_endpoint"]

    selected_groups = []
    group_lookup = group_by_id()
    for group_id in args.groups:
        if group_id not in group_lookup:
            raise ValueError(f"Unknown group: {group_id}")
        selected_groups.append(group_lookup[group_id])

    offsets = offsets_from_mode(args.offset_mode)
    rows: List[Row] = []
    for channel in args.channels:
        print("CHANNEL", channel, flush=True)
        for group in selected_groups:
            print("GROUP", group["id"], flush=True)
            for lam in args.lambdas:
                ps = attribution_parameter_set(p0, p50, group, lam)
                twist = phase_twist_offset_summary(
                    ps,
                    args.kmesh,
                    channel,
                    args.delta0,
                    args.eta_z,
                    args.phase_gradient_step,
                    offsets,
                )
                diag = centered_current_diagnostic(
                    ps,
                    args.kmesh,
                    channel,
                    args.delta0,
                    args.eta_z,
                )
                row: Row = {
                    "scan": "phase3c_parameter_attribution_v1",
                    "attribution_group_id": group["id"],
                    "attribution_group_label": group["label"],
                    "moved_parameter_keys": ";".join(group["keys"]),
                    "lambda_group_path": lam,
                    "pressure_proxy_gpa": 50.0 * lam,
                    "pairing_channel": channel,
                    "kmesh": args.kmesh,
                    "offset_count": len(offsets),
                    "phase_gradient_step": args.phase_gradient_step,
                    "Delta0": args.delta0,
                    "eta_z": args.eta_z,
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
                    "delta_pending",
                    "zEF",
                    f"{diag['orbital_weight_z_near_EF']:.4f}",
                    flush=True,
                )
    add_attribution_metrics(rows)
    return rows


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--kmesh", type=int, default=32)
    parser.add_argument("--phase-gradient-step", type=float, default=0.005)
    parser.add_argument("--delta0", type=float, default=0.01)
    parser.add_argument("--eta-z", type=float, default=1.0)
    parser.add_argument(
        "--offset-mode",
        choices=["centered", "three", "five"],
        default="three",
    )
    parser.add_argument(
        "--channels",
        nargs="+",
        default=["mirror_s_pm"],
    )
    parser.add_argument(
        "--groups",
        nargs="+",
        default=[g["id"] for g in PARAMETER_GROUPS],
    )
    parser.add_argument(
        "--lambdas",
        nargs="+",
        type=float,
        default=[0.0, 0.25, 0.5, 0.75, 1.0],
    )
    parser.add_argument(
        "--output",
        default="scan_phase3_parameter_attribution_v1.csv",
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
