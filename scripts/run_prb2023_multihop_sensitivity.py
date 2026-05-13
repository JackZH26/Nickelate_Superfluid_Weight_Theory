#!/usr/bin/env python3
"""Phase PRB-2: local sensitivity scan around the PRB 2023 Table I anchor."""

from __future__ import annotations

import argparse
from dataclasses import replace
from pathlib import Path
import sys
from typing import Dict, List

import numpy as np

from nickelate_sw_model import (
    ParameterSet,
    centered_kmesh,
    filling_per_site,
    load_parameter_sets,
    normal_state_diagnostics,
    solve_mu,
)
from run_phase3_pressure_path_scan import offsets_from_mode
from run_phase3_tperp_scan import Row, phase_twist_offset_summary, write_csv


SENSITIVITY_GROUPS = [
    {
        "id": "t1_xx_magnitude",
        "label": "in-plane dx2-y2 t1_xx magnitude",
        "mode": "scale_keys",
        "keys": ["t1_xx"],
        "policy": "multiply selected hoppings by 1 + perturbation_fraction",
    },
    {
        "id": "t1_zz_magnitude",
        "label": "in-plane dz2 t1_zz magnitude",
        "mode": "scale_keys",
        "keys": ["t1_zz"],
        "policy": "multiply selected hoppings by 1 + perturbation_fraction",
    },
    {
        "id": "t1_xz_magnitude",
        "label": "in-plane x-z t1_xz magnitude",
        "mode": "scale_keys",
        "keys": ["t1_xz_abs"],
        "policy": "multiply selected hoppings by 1 + perturbation_fraction",
    },
    {
        "id": "t0z_zz_magnitude",
        "label": "same-cell interlayer dz2 t0z_zz magnitude",
        "mode": "scale_keys",
        "keys": ["t0z_zz"],
        "policy": "multiply selected hoppings by 1 + perturbation_fraction",
    },
    {
        "id": "crystal_field_delta",
        "label": "crystal-field x-z level splitting",
        "mode": "scale_crystal_field_delta",
        "keys": ["onsite_x", "onsite_z"],
        "policy": "preserve onsite average and multiply onsite_x - onsite_z by 1 + perturbation_fraction",
    },
    {
        "id": "remote_hoppings_all",
        "label": "remote and subleading hoppings",
        "mode": "scale_keys",
        "keys": [
            "t2_xx",
            "t3_xx",
            "t2_zz",
            "t3_zz",
            "t3_xz_abs",
            "t0z_xx",
            "t1z_xx",
            "t1z_zz",
            "t0z_xz",
            "t1z_xz_abs",
        ],
        "policy": "multiply selected remote/subleading hoppings by 1 + perturbation_fraction",
    },
    {
        "id": "inplane_remote_hoppings",
        "label": "in-plane remote hoppings",
        "mode": "scale_keys",
        "keys": [
            "t2_xx",
            "t3_xx",
            "t2_zz",
            "t3_zz",
            "t3_xz_abs",
        ],
        "policy": "multiply selected in-plane remote hoppings by 1 + perturbation_fraction",
    },
    {
        "id": "interlayer_remote_hoppings",
        "label": "subleading interlayer hoppings",
        "mode": "scale_keys",
        "keys": [
            "t0z_xx",
            "t1z_xx",
            "t1z_zz",
            "t0z_xz",
            "t1z_xz_abs",
        ],
        "policy": "multiply subleading interlayer hoppings by 1 + perturbation_fraction; dominant t0z_zz is excluded",
    },
]


def project_dir() -> Path:
    return Path(__file__).resolve().parents[1]


def group_by_id() -> Dict[str, dict]:
    return {g["id"]: g for g in SENSITIVITY_GROUPS}


def target_filling(ps: ParameterSet) -> float:
    if ps.target_filling_per_site is not None:
        return ps.target_filling_per_site
    if ps.target_filling_per_unit_cell is not None:
        return ps.target_filling_per_unit_cell / 2.0
    raise ValueError(f"No target filling in parameter set {ps.parameter_set_id}")


def apply_group_perturbation(base: ParameterSet, group: dict, fraction: float, filling: float) -> ParameterSet:
    tb = dict(base.tb)
    if group["mode"] == "scale_keys":
        for key in group["keys"]:
            if key in tb:
                tb[key] = float(tb[key]) * (1.0 + fraction)
    elif group["mode"] == "scale_crystal_field_delta":
        avg = 0.5 * (float(tb["onsite_x"]) + float(tb["onsite_z"]))
        delta = (float(tb["onsite_x"]) - float(tb["onsite_z"])) * (1.0 + fraction)
        tb["onsite_x"] = avg + 0.5 * delta
        tb["onsite_z"] = avg - 0.5 * delta
    else:
        raise ValueError(f"Unknown perturbation mode: {group['mode']}")
    return replace(
        base,
        parameter_set_id=(
            f"prb2023_phase_prb2_{group['id']}_frac_{fraction:+.3f}_fill_{filling:.3f}"
        ),
        source_id="prb_2023_tableI_local_sensitivity",
        tb=tb,
        target_filling_per_site=filling,
        target_filling_per_unit_cell=None,
    )


def selected_parameter_values(ps: ParameterSet) -> Dict[str, float]:
    tb = ps.tb
    out = {
        "onsite_x": tb.get("onsite_x", np.nan),
        "onsite_z": tb.get("onsite_z", np.nan),
        "crystal_field_x_minus_z": tb.get("onsite_x", np.nan) - tb.get("onsite_z", np.nan),
        "t1_xx": tb.get("t1_xx", np.nan),
        "t1_zz": tb.get("t1_zz", np.nan),
        "t1_xz_abs": tb.get("t1_xz_abs", np.nan),
        "t0z_zz": tb.get("t0z_zz", np.nan),
        "t2_xx": tb.get("t2_xx", np.nan),
        "t3_xx": tb.get("t3_xx", np.nan),
        "t2_zz": tb.get("t2_zz", np.nan),
        "t3_zz": tb.get("t3_zz", np.nan),
        "t3_xz_abs": tb.get("t3_xz_abs", np.nan),
        "t1z_zz": tb.get("t1z_zz", np.nan),
        "t1z_xz_abs": tb.get("t1z_xz_abs", np.nan),
    }
    return {k: float(v) for k, v in out.items()}


def centered_normal_diagnostic(
    ps: ParameterSet,
    kmesh_n: int,
) -> Dict[str, float]:
    kpoints = centered_kmesh(kmesh_n)
    mu = solve_mu(ps, kpoints, target_filling(ps), smearing=1e-3)
    fill = filling_per_site(ps, mu, kpoints, smearing=1e-3)
    diag = normal_state_diagnostics(ps, kmesh_n, mu)
    return {
        "mu_centered": mu,
        "actual_filling_centered": fill,
        **diag,
    }


def add_sensitivity_metrics(rows: List[Row]) -> None:
    fillings = sorted({float(r["target_filling_per_site"]) for r in rows})
    groups = sorted({str(r["sensitivity_group_id"]) for r in rows})
    for filling in fillings:
        for group in groups:
            subset = [
                r
                for r in rows
                if abs(float(r["target_filling_per_site"]) - filling) < 1e-12
                and r["sensitivity_group_id"] == group
            ]
            if not subset:
                continue
            by_fraction = {
                float(r["perturbation_fraction"]): float(r["D_phase_twist_mean_xy_offsets"])
                for r in subset
            }
            baseline = by_fraction.get(0.0, np.nan)
            central_slope = np.nan
            if -0.05 in by_fraction and 0.05 in by_fraction:
                central_slope = (by_fraction[0.05] - by_fraction[-0.05]) / 0.10
            plus10_delta = (
                by_fraction.get(0.10, np.nan) - baseline
                if not np.isnan(baseline)
                else np.nan
            )
            minus10_delta = (
                by_fraction.get(-0.10, np.nan) - baseline
                if not np.isnan(baseline)
                else np.nan
            )
            for row in subset:
                value = float(row["D_phase_twist_mean_xy_offsets"])
                delta = value - baseline
                row["D_phase_twist_delta_from_anchor"] = delta
                row["D_phase_twist_pct_from_anchor"] = (
                    100.0 * delta / baseline if abs(baseline) > 1e-12 else np.nan
                )
                row["central_slope_per_fraction"] = central_slope
                row["normalized_central_slope_per_fraction"] = (
                    central_slope / baseline if abs(baseline) > 1e-12 else np.nan
                )
                row["plus10pct_delta"] = plus10_delta
                row["minus10pct_delta"] = minus10_delta


def run_scan(args: argparse.Namespace) -> List[Row]:
    root = project_dir()
    params = load_parameter_sets(root / "models" / "model_parameter_sets_v1.json")
    base = params["prb2023_tableI_multihop_crosscheck"]
    lookup = group_by_id()
    groups = []
    for group_id in args.groups:
        if group_id not in lookup:
            raise ValueError(f"Unknown group: {group_id}")
        groups.append(lookup[group_id])
    offsets = offsets_from_mode(args.offset_mode)

    rows: List[Row] = []
    for channel in args.channels:
        print("CHANNEL", channel, flush=True)
        for filling in args.fillings:
            print("FILLING", f"{filling:.3f}", flush=True)
            for group in groups:
                print("GROUP", group["id"], flush=True)
                for fraction in args.fractions:
                    ps = apply_group_perturbation(base, group, fraction, filling)
                    twist = phase_twist_offset_summary(
                        ps,
                        args.kmesh,
                        channel,
                        args.delta0,
                        args.eta_z,
                        args.phase_gradient_step,
                        offsets,
                    )
                    diag = centered_normal_diagnostic(ps, args.kmesh)
                    row: Row = {
                        "scan": "phase_prb2_multihop_local_sensitivity_v1",
                        "base_parameter_set_id": base.parameter_set_id,
                        "sensitivity_group_id": group["id"],
                        "sensitivity_group_label": group["label"],
                        "sensitivity_group_mode": group["mode"],
                        "sensitivity_group_policy": group["policy"],
                        "moved_parameter_keys": ";".join(group["keys"]),
                        "perturbation_fraction": fraction,
                        "target_filling_per_site": filling,
                        "pairing_channel": channel,
                        "kmesh": args.kmesh,
                        "offset_count": len(offsets),
                        "phase_gradient_step": args.phase_gradient_step,
                        "Delta0": args.delta0,
                        "eta_z": args.eta_z,
                    }
                    row.update(selected_parameter_values(ps))
                    row.update(twist)
                    row.update(diag)
                    rows.append(row)
                    print(
                        "  frac",
                        f"{fraction:+.3f}",
                        "Dtwist",
                        f"{twist['D_phase_twist_mean_xy_offsets']:.8e}",
                        "zEF",
                        f"{diag['orbital_weight_z_near_EF']:.4f}",
                        flush=True,
                    )
    add_sensitivity_metrics(rows)
    return rows


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--kmesh", type=int, default=24)
    parser.add_argument("--phase-gradient-step", type=float, default=0.005)
    parser.add_argument("--delta0", type=float, default=0.01)
    parser.add_argument("--eta-z", type=float, default=1.0)
    parser.add_argument(
        "--offset-mode",
        choices=["centered", "three", "five"],
        default="three",
    )
    parser.add_argument("--channels", nargs="+", default=["mirror_s_pm"])
    parser.add_argument("--fillings", nargs="+", type=float, default=[1.35, 1.50, 1.65])
    parser.add_argument(
        "--fractions",
        nargs="+",
        type=float,
        default=[-0.10, -0.05, 0.0, 0.05, 0.10],
    )
    parser.add_argument(
        "--groups",
        nargs="+",
        default=[g["id"] for g in SENSITIVITY_GROUPS],
    )
    parser.add_argument(
        "--output",
        default="prb2023_multihop_sensitivity_v1.csv",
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
