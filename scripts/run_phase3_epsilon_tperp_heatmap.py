#!/usr/bin/env python3
"""Phase 3e scan: epsilon_x versus interlayer tperp heat map."""

from __future__ import annotations

import argparse
from dataclasses import replace
from pathlib import Path
import sys
from typing import List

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


def project_dir() -> Path:
    return Path(__file__).resolve().parents[1]


def heatmap_parameter_set(
    base: ParameterSet,
    epsilon_x: float,
    tperp: float,
    filling: float,
) -> ParameterSet:
    tb = gauge_fixed_tb(base)
    tb["epsilon_x"] = epsilon_x
    tb["t_zz_interlayer"] = tperp
    return replace(
        base,
        parameter_set_id=(
            f"phase3e_eps_{epsilon_x:.3f}_tperp_{tperp:.3f}_fill_{filling:.3f}"
        ),
        source_id="natcomm_2024_0gpa_base_epsilon_tperp_grid",
        tb=tb,
        target_filling_per_site=filling,
        target_filling_per_unit_cell=None,
    )


def add_grid_metrics(rows: List[Row]) -> None:
    fillings = sorted({float(r["target_filling_per_site"]) for r in rows})
    eps_values = sorted({float(r["epsilon_x"]) for r in rows})
    t_values = sorted({float(r["t_zz_interlayer"]) for r in rows})
    if not t_values:
        return
    t_min = min(t_values)
    for filling in fillings:
        fill_rows = [
            r for r in rows if abs(float(r["target_filling_per_site"]) - filling) < 1e-12
        ]
        for eps in eps_values:
            eps_rows = [r for r in fill_rows if abs(float(r["epsilon_x"]) - eps) < 1e-12]
            low_rows = [
                r for r in eps_rows if abs(float(r["t_zz_interlayer"]) - t_min) < 1e-12
            ]
            if not low_rows:
                continue
            low_value = float(low_rows[0]["D_phase_twist_mean_xy_offsets"])
            for row in eps_rows:
                value = float(row["D_phase_twist_mean_xy_offsets"])
                row["D_phase_twist_delta_vs_low_tperp_same_epsilon"] = value - low_value
                row["D_phase_twist_pct_vs_low_tperp_same_epsilon"] = (
                    100.0 * (value - low_value) / low_value
                    if abs(low_value) > 1e-12
                    else np.nan
                )
        for tperp in t_values:
            t_rows = [
                r
                for r in fill_rows
                if abs(float(r["t_zz_interlayer"]) - tperp) < 1e-12
            ]
            eps_min_rows = [
                r for r in t_rows if abs(float(r["epsilon_x"]) - min(eps_values)) < 1e-12
            ]
            if not eps_min_rows:
                continue
            eps_min_value = float(eps_min_rows[0]["D_phase_twist_mean_xy_offsets"])
            for row in t_rows:
                value = float(row["D_phase_twist_mean_xy_offsets"])
                row["D_phase_twist_delta_vs_low_epsilon_same_tperp"] = (
                    value - eps_min_value
                )


def run_scan(args: argparse.Namespace) -> List[Row]:
    root = project_dir()
    params = load_parameter_sets(root / "models" / "model_parameter_sets_v1.json")
    base = params["natcomm2024_0gpa_nn_pressure_endpoint"]
    offsets = offsets_from_mode(args.offset_mode)
    rows: List[Row] = []
    for channel in args.channels:
        print("CHANNEL", channel, flush=True)
        for filling in args.fillings:
            print("FILLING", f"{filling:.3f}", flush=True)
            for epsilon_x in args.epsilon_values:
                print("EPSILON_X", f"{epsilon_x:.3f}", flush=True)
                for tperp in args.tperp_values:
                    ps = heatmap_parameter_set(base, epsilon_x, tperp, filling)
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
                        "scan": "phase3e_epsilon_tperp_heatmap_v1",
                        "base_parameter_set_id": base.parameter_set_id,
                        "target_filling_per_site": filling,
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
                        "  tperp",
                        f"{tperp:.3f}",
                        "Dtwist",
                        f"{twist['D_phase_twist_mean_xy_offsets']:.8e}",
                        "zEF",
                        f"{diag['orbital_weight_z_near_EF']:.4f}",
                        flush=True,
                    )
    add_grid_metrics(rows)
    return rows


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--kmesh", type=int, default=28)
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
        "--fillings",
        nargs="+",
        type=float,
        default=[1.35, 1.50, 1.65],
    )
    parser.add_argument(
        "--epsilon-values",
        nargs="+",
        type=float,
        default=[0.420, 0.450, 0.474, 0.506, 0.551, 0.580, 0.610],
    )
    parser.add_argument(
        "--tperp-values",
        nargs="+",
        type=float,
        default=[0.550, 0.603, 0.630, 0.666, 0.690, 0.719, 0.760],
    )
    parser.add_argument(
        "--output",
        default="scan_phase3_epsilon_tperp_heatmap_v1.csv",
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
