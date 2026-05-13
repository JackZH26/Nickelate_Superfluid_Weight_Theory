#!/usr/bin/env python3
"""Phase PRB-3: numerical robustness tests for the PRB 2023 multihop anchor."""

from __future__ import annotations

import argparse
from dataclasses import replace
from pathlib import Path
import sys
from typing import Dict, List

import numpy as np

from nickelate_sw_model import ParameterSet, load_parameter_sets
from run_phase3_pressure_path_scan import offsets_from_mode
from run_phase3_tperp_scan import Row, phase_twist_offset_summary, write_csv
from run_prb2023_multihop_sensitivity import (
    apply_group_perturbation,
    group_by_id,
    selected_parameter_values,
)


CORE_GROUPS = ["t1_xx_magnitude", "t1_xz_magnitude", "t0z_zz_magnitude"]


def project_dir() -> Path:
    return Path(__file__).resolve().parents[1]


def target_clone(base: ParameterSet, filling: float) -> ParameterSet:
    return replace(
        base,
        parameter_set_id=f"{base.parameter_set_id}_fill_{filling:.3f}",
        target_filling_per_site=filling,
        target_filling_per_unit_cell=None,
    )


def anchor_row(
    base: ParameterSet,
    test_id: str,
    kmesh: int,
    offset_mode: str,
    q_step: float,
    delta0: float,
    filling: float,
    eta_z: float,
    notes: str,
) -> Row:
    ps = target_clone(base, filling)
    offsets = offsets_from_mode(offset_mode)
    twist = phase_twist_offset_summary(
        ps,
        kmesh,
        "mirror_s_pm",
        delta0,
        eta_z,
        q_step,
        offsets,
    )
    row: Row = {
        "scan": "phase_prb3_multihop_robustness_v1",
        "test_id": test_id,
        "parameter_set_id": ps.parameter_set_id,
        "target_filling_per_site": filling,
        "pairing_channel": "mirror_s_pm",
        "kmesh": kmesh,
        "offset_mode": offset_mode,
        "offset_count": len(offsets),
        "phase_gradient_step": q_step,
        "Delta0": delta0,
        "eta_z": eta_z,
        "notes": notes,
    }
    row.update(selected_parameter_values(ps))
    row.update(twist)
    return row


def add_anchor_metrics(rows: List[Row]) -> None:
    groups: Dict[str, List[Row]] = {}
    for row in rows:
        groups.setdefault(str(row["test_id"]), []).append(row)
    for test_id, subset in groups.items():
        values = [float(r["D_phase_twist_mean_xy_offsets"]) for r in subset]
        if not values:
            continue
        ref = values[-1]
        vmin, vmax = min(values), max(values)
        for row in subset:
            value = float(row["D_phase_twist_mean_xy_offsets"])
            row["D_phase_twist_delta_from_last_in_test"] = value - ref
            row["D_phase_twist_pct_from_last_in_test"] = (
                100.0 * (value - ref) / ref if abs(ref) > 1e-12 else np.nan
            )
            row["D_phase_twist_range_within_test"] = vmax - vmin
            row["D_phase_twist_rel_range_within_test"] = (
                (vmax - vmin) / abs(ref) if abs(ref) > 1e-12 else np.nan
            )


def central_slope_for_group(
    base: ParameterSet,
    group: dict,
    setting_id: str,
    kmesh: int,
    offset_mode: str,
    q_step: float,
    delta0: float,
    filling: float,
    eta_z: float,
) -> List[Row]:
    rows: List[Row] = []
    offsets = offsets_from_mode(offset_mode)
    values = {}
    for fraction in [-0.05, 0.0, 0.05]:
        ps = apply_group_perturbation(base, group, fraction, filling)
        twist = phase_twist_offset_summary(
            ps,
            kmesh,
            "mirror_s_pm",
            delta0,
            eta_z,
            q_step,
            offsets,
        )
        row: Row = {
            "scan": "phase_prb3_multihop_ranking_stress_v1",
            "setting_id": setting_id,
            "sensitivity_group_id": group["id"],
            "sensitivity_group_label": group["label"],
            "moved_parameter_keys": ";".join(group["keys"]),
            "perturbation_fraction": fraction,
            "target_filling_per_site": filling,
            "pairing_channel": "mirror_s_pm",
            "kmesh": kmesh,
            "offset_mode": offset_mode,
            "offset_count": len(offsets),
            "phase_gradient_step": q_step,
            "Delta0": delta0,
            "eta_z": eta_z,
        }
        row.update(selected_parameter_values(ps))
        row.update(twist)
        rows.append(row)
        values[fraction] = float(twist["D_phase_twist_mean_xy_offsets"])
    baseline = values[0.0]
    central_slope = (values[0.05] - values[-0.05]) / 0.10
    for row in rows:
        value = float(row["D_phase_twist_mean_xy_offsets"])
        row["D_phase_twist_delta_from_anchor"] = value - baseline
        row["central_slope_per_fraction"] = central_slope
        row["normalized_central_slope_per_fraction"] = (
            central_slope / baseline if abs(baseline) > 1e-12 else np.nan
        )
    return rows


def run_anchor_tests(base: ParameterSet, args: argparse.Namespace) -> List[Row]:
    rows: List[Row] = []
    filling = args.filling
    eta_z = args.eta_z

    for offset_mode in ["centered", "three", "five"]:
        for kmesh in [16, 24, 32, 40]:
            rows.append(
                anchor_row(
                    base,
                    "kmesh_offset_convergence",
                    kmesh,
                    offset_mode,
                    args.phase_gradient_step,
                    args.delta0,
                    filling,
                    eta_z,
                    "vary kmesh and offset averaging at fixed q and Delta0",
                )
            )

    for q_step in [0.02, 0.01, 0.005, 0.0025, 0.00125]:
        rows.append(
            anchor_row(
                base,
                "phase_gradient_step_sensitivity",
                args.q_kmesh,
                args.q_offset_mode,
                q_step,
                args.delta0,
                filling,
                eta_z,
                "vary phase-gradient step at fixed kmesh and offset mode",
            )
        )

    for delta0 in [0.005, 0.01, 0.02, 0.04]:
        rows.append(
            anchor_row(
                base,
                "gap_amplitude_sensitivity",
                args.delta_kmesh,
                args.delta_offset_mode,
                args.phase_gradient_step,
                delta0,
                filling,
                eta_z,
                "vary imposed pairing amplitude at fixed kmesh and q",
            )
        )
    add_anchor_metrics(rows)
    return rows


def run_ranking_stress(base: ParameterSet, args: argparse.Namespace) -> List[Row]:
    lookup = group_by_id()
    settings = [
        ("nk24_three_q005_D001", 24, "three", 0.005, 0.01),
        ("nk32_five_q005_D001", 32, "five", 0.005, 0.01),
        ("nk32_five_q0025_D001", 32, "five", 0.0025, 0.01),
        ("nk32_three_q005_D0005", 32, "three", 0.005, 0.005),
        ("nk32_three_q005_D002", 32, "three", 0.005, 0.02),
    ]
    rows: List[Row] = []
    for setting_id, kmesh, offset_mode, q_step, delta0 in settings:
        for group_id in args.ranking_groups:
            rows.extend(
                central_slope_for_group(
                    base,
                    lookup[group_id],
                    setting_id,
                    kmesh,
                    offset_mode,
                    q_step,
                    delta0,
                    args.filling,
                    args.eta_z,
                )
            )
    return rows


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--filling", type=float, default=1.50)
    parser.add_argument("--phase-gradient-step", type=float, default=0.005)
    parser.add_argument("--delta0", type=float, default=0.01)
    parser.add_argument("--eta-z", type=float, default=1.0)
    parser.add_argument("--q-kmesh", type=int, default=32)
    parser.add_argument("--q-offset-mode", choices=["centered", "three", "five"], default="five")
    parser.add_argument("--delta-kmesh", type=int, default=32)
    parser.add_argument("--delta-offset-mode", choices=["centered", "three", "five"], default="five")
    parser.add_argument("--ranking-groups", nargs="+", default=CORE_GROUPS)
    parser.add_argument(
        "--anchor-output",
        default="prb2023_multihop_robustness_v1.csv",
        help="Anchor robustness output filename under results/.",
    )
    parser.add_argument(
        "--ranking-output",
        default="prb2023_multihop_ranking_stress_v1.csv",
        help="Ranking stress output filename under results/.",
    )
    return parser.parse_args()


def main() -> int:
    root = project_dir()
    args = parse_args()
    params = load_parameter_sets(root / "models" / "model_parameter_sets_v1.json")
    base = params["prb2023_tableI_multihop_crosscheck"]

    anchor_rows = run_anchor_tests(base, args)
    ranking_rows = run_ranking_stress(base, args)

    anchor_out = root / "results" / args.anchor_output
    ranking_out = root / "results" / args.ranking_output
    write_csv(anchor_out, anchor_rows)
    write_csv(ranking_out, ranking_rows)

    print("WROTE", anchor_out)
    print("WROTE", ranking_out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
