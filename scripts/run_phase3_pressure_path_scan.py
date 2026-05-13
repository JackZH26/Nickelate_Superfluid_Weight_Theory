#!/usr/bin/env python3
"""Phase 3b scan: coupled pressure-like tight-binding path.

The path linearly interpolates between the Nat. Commun. 2024 nearest-neighbor
0 GPa and 50 GPa endpoints.  The interlayer dz2 hopping is converted to a
positive magnitude so the path uses the same layer-gauge convention as the
npj 2026 anchor used in Phase 3a.
"""

from __future__ import annotations

import argparse
from dataclasses import replace
from pathlib import Path
import sys
from typing import List

import numpy as np

from nickelate_sw_model import ParameterSet, load_parameter_sets
from run_phase3_tperp_scan import (
    Row,
    centered_current_diagnostic,
    phase_twist_offset_summary,
    write_csv,
)


def project_dir() -> Path:
    return Path(__file__).resolve().parents[1]


def offsets_from_mode(mode: str):
    if mode == "centered":
        return [(0.5, 0.5)]
    if mode == "three":
        return [(0.5, 0.5), (0.25, 0.25), (0.75, 0.75)]
    return [(0.5, 0.5), (0.25, 0.25), (0.25, 0.75), (0.75, 0.25), (0.75, 0.75)]


def gauge_fixed_tb(ps: ParameterSet) -> dict:
    tb = dict(ps.tb)
    tb["t_zz_interlayer"] = abs(tb["t_zz_interlayer"])
    return tb


def interpolate_tb(tb0: dict, tb1: dict, lam: float) -> dict:
    out = {}
    for key in sorted(set(tb0) | set(tb1)):
        if key in tb0 and key in tb1:
            out[key] = (1.0 - lam) * float(tb0[key]) + lam * float(tb1[key])
        elif key in tb0:
            out[key] = float(tb0[key])
        else:
            out[key] = float(tb1[key])
    return out


def pressure_path_parameter_set(
    p0: ParameterSet,
    p50: ParameterSet,
    lam: float,
) -> ParameterSet:
    tb0 = gauge_fixed_tb(p0)
    tb50 = gauge_fixed_tb(p50)
    tb = interpolate_tb(tb0, tb50, lam)
    return replace(
        p0,
        parameter_set_id=f"natcomm2024_pressure_path_abs_tperp_lambda_{lam:.3f}",
        source_id="natcomm_2024_structural_spm_linear_0_to_50gpa",
        tb=tb,
        target_filling_per_site=1.5,
        target_filling_per_unit_cell=None,
    )


def anchor_parameter_set(anchor: ParameterSet) -> ParameterSet:
    tb = gauge_fixed_tb(anchor)
    return replace(
        anchor,
        parameter_set_id="npj2026_25gpa_anchor_abs_tperp_phase3b",
        tb=tb,
        target_filling_per_site=1.5,
        target_filling_per_unit_cell=None,
    )


def row_parameter_fields(ps: ParameterSet) -> dict:
    tb = ps.tb
    return {
        "epsilon_x": tb["epsilon_x"],
        "epsilon_z": tb.get("epsilon_z", 0.0),
        "t_xx_nn_x": tb["t_xx_nn_x"],
        "t_xx_nn_y": tb["t_xx_nn_y"],
        "t_zz_nn_x": tb["t_zz_nn_x"],
        "t_zz_nn_y": tb["t_zz_nn_y"],
        "t_xz_nn_x": tb["t_xz_nn_x"],
        "t_xz_nn_y": tb["t_xz_nn_y"],
        "t_zz_interlayer": tb["t_zz_interlayer"],
    }


def add_normalizations(rows: List[Row]) -> None:
    channels = sorted({str(row["pairing_channel"]) for row in rows})
    for channel in channels:
        subset = [r for r in rows if r["pairing_channel"] == channel]
        linear_mid = [
            r
            for r in subset
            if r["path_node_id"] == "linear_lambda_0.500"
        ]
        anchor = [
            r
            for r in subset
            if r["path_node_id"] == "npj2026_25gpa_anchor"
        ]
        linear_value = (
            float(linear_mid[0]["D_phase_twist_mean_xy_offsets"])
            if linear_mid
            else np.nan
        )
        anchor_value = (
            float(anchor[0]["D_phase_twist_mean_xy_offsets"])
            if anchor
            else np.nan
        )
        for row in subset:
            value = float(row["D_phase_twist_mean_xy_offsets"])
            row["D_phase_twist_norm_to_linear_25gpa"] = (
                value / linear_value if abs(linear_value) > 1e-12 else np.nan
            )
            row["D_phase_twist_norm_to_npj2026_anchor"] = (
                value / anchor_value if abs(anchor_value) > 1e-12 else np.nan
            )


def run_scan(args: argparse.Namespace) -> List[Row]:
    root = project_dir()
    params = load_parameter_sets(root / "models" / "model_parameter_sets_v1.json")
    p0 = params["natcomm2024_0gpa_nn_pressure_endpoint"]
    p50 = params["natcomm2024_50gpa_nn_pressure_endpoint"]
    anchor = anchor_parameter_set(params["npj2026_25gpa_nn_literature_anchor"])

    offsets = offsets_from_mode(args.offset_mode)
    rows: List[Row] = []
    for channel in args.channels:
        print("CHANNEL", channel, flush=True)
        nodes = []
        for lam in args.lambdas:
            nodes.append(
                (
                    f"linear_lambda_{lam:.3f}",
                    pressure_path_parameter_set(p0, p50, lam),
                    lam,
                    50.0 * lam,
                    "linear_interpolation_natcomm2024_0_to_50gpa_abs_tperp",
                )
            )
        if args.include_npj_anchor:
            nodes.append(
                (
                    "npj2026_25gpa_anchor",
                    anchor,
                    0.5,
                    25.0,
                    "independent_npj2026_25gpa_anchor_abs_tperp",
                )
            )

        for node_id, ps, lam, pressure_gpa, source_detail in nodes:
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
                "scan": "phase3b_pressure_path_v1",
                "path_node_id": node_id,
                "parameter_set_id": ps.parameter_set_id,
                "parameter_source_detail": source_detail,
                "endpoint_0gpa_parameter_set_id": p0.parameter_set_id,
                "endpoint_50gpa_parameter_set_id": p50.parameter_set_id,
                "lambda_0_to_50gpa": lam,
                "pressure_proxy_gpa": pressure_gpa,
                "pairing_channel": channel,
                "kmesh": args.kmesh,
                "offset_count": len(offsets),
                "phase_gradient_step": args.phase_gradient_step,
                "Delta0": args.delta0,
                "eta_z": args.eta_z,
                "interlayer_sign_policy": "absolute_value_to_match_npj2026_layer_gauge",
            }
            row.update(row_parameter_fields(ps))
            row.update(twist)
            row.update(diag)
            rows.append(row)
            print(
                "  node",
                node_id,
                "Pproxy",
                f"{pressure_gpa:.1f}",
                "Dtwist",
                f"{twist['D_phase_twist_mean_xy_offsets']:.8e}",
                "zEF",
                f"{diag['orbital_weight_z_near_EF']:.4f}",
                flush=True,
            )

    add_normalizations(rows)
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
        default=["mirror_s_pm", "d_x2_y2", "orbital_selective_s"],
    )
    parser.add_argument(
        "--lambdas",
        nargs="+",
        type=float,
        default=[0.0, 0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875, 1.0],
    )
    parser.add_argument(
        "--include-npj-anchor",
        action=argparse.BooleanOptionalAction,
        default=True,
    )
    parser.add_argument(
        "--output",
        default="scan_pressure_path_v1.csv",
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
