#!/usr/bin/env python3
"""Phase 3 first scan: interlayer dz2 hopping versus stiffness diagnostics."""

from __future__ import annotations

import csv
from dataclasses import replace
import argparse
from pathlib import Path
import sys
from typing import Dict, Iterable, List, Tuple, Union

import numpy as np

from nickelate_sw_model import (
    ParameterSet,
    centered_kmesh,
    compute_response_on_kpoints,
    filling_per_site,
    load_parameter_sets,
    normal_state_diagnostics,
    phase_twist_stiffness,
    shifted_kmesh,
    solve_mu,
)


Row = Dict[str, Union[str, float, int]]


def project_dir() -> Path:
    return Path(__file__).resolve().parents[1]


def write_csv(path: Path, rows: List[Row]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames: List[str] = []
    seen = set()
    for row in rows:
        for key in row:
            if key not in seen:
                fieldnames.append(key)
                seen.add(key)
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def target_filling(ps: ParameterSet) -> float:
    if ps.target_filling_per_site is not None:
        return ps.target_filling_per_site
    if ps.target_filling_per_unit_cell is not None:
        return ps.target_filling_per_unit_cell / 2.0
    raise ValueError(f"No target filling in parameter set {ps.parameter_set_id}")


def clone_with_tperp(ps: ParameterSet, value: float) -> ParameterSet:
    tb = dict(ps.tb)
    tb["t_zz_interlayer"] = value
    return replace(ps, parameter_set_id=f"{ps.parameter_set_id}_tzz_{value:.3f}", tb=tb)


def solve_for_kpoints(ps: ParameterSet, kpoints: List[Tuple[float, float]]) -> Tuple[float, float]:
    mu = solve_mu(ps, kpoints, target_filling(ps), smearing=1e-3)
    fill = filling_per_site(ps, mu, kpoints, smearing=1e-3)
    return mu, fill


def tperp_label(value: float) -> str:
    markers = {
        0.603: "NatComm2024_0GPa_abs",
        0.666: "npj2026_25GPa",
        0.719: "NatComm2024_50GPa_abs",
    }
    for key, label in markers.items():
        if abs(value - key) < 1e-9:
            return label
    return ""


def phase_twist_offset_summary(
    ps: ParameterSet,
    kmesh_n: int,
    channel: str,
    delta0: float,
    eta_z: float,
    q_step: float,
    offsets: Iterable[Tuple[float, float]],
) -> Dict[str, float]:
    dxx = []
    dyy = []
    mean_xy = []
    mus = []
    fills = []
    for ox, oy in offsets:
        kpoints = shifted_kmesh(kmesh_n, ox, oy)
        mu, fill = solve_for_kpoints(ps, kpoints)
        tx = phase_twist_stiffness(ps, kpoints, mu, "x", q_step, channel, delta0, eta_z)
        ty = phase_twist_stiffness(ps, kpoints, mu, "y", q_step, channel, delta0, eta_z)
        vx = float(tx["Dxx_phase_twist"])
        vy = float(ty["Dyy_phase_twist"])
        dxx.append(vx)
        dyy.append(vy)
        mean_xy.append(0.5 * (vx + vy))
        mus.append(mu)
        fills.append(fill)
    return {
        "mu_mean_offsets": float(np.mean(mus)),
        "mu_std_offsets": float(np.std(mus)),
        "actual_filling_mean_offsets": float(np.mean(fills)),
        "Dxx_phase_twist_mean_offsets": float(np.mean(dxx)),
        "Dxx_phase_twist_std_offsets": float(np.std(dxx)),
        "Dyy_phase_twist_mean_offsets": float(np.mean(dyy)),
        "Dyy_phase_twist_std_offsets": float(np.std(dyy)),
        "D_phase_twist_mean_xy_offsets": float(np.mean(mean_xy)),
        "D_phase_twist_std_xy_offsets": float(np.std(mean_xy)),
        "D_phase_twist_xy_abs_diff_mean_offsets": float(np.mean([abs(x - y) for x, y in zip(dxx, dyy)])),
    }


def centered_current_diagnostic(
    ps: ParameterSet,
    kmesh_n: int,
    channel: str,
    delta0: float,
    eta_z: float,
) -> Dict[str, float]:
    kpoints = centered_kmesh(kmesh_n)
    mu, fill = solve_for_kpoints(ps, kpoints)
    resp = compute_response_on_kpoints(ps, kpoints, mu, channel, delta0, eta_z)
    diag = normal_state_diagnostics(ps, kmesh_n, mu)
    return {
        "mu_centered": mu,
        "actual_filling_centered": fill,
        "Dxx_phase1_plus_total_centered": resp["Dxx_phase1_plus_total"],
        "Dxx_phase1_plus_conv_centered": resp["Dxx_phase1_plus_conv"],
        "Dxx_phase1_plus_geom_centered": resp["Dxx_phase1_plus_geom"],
        "Dxx_phase1_plus_cross_centered": resp["Dxx_phase1_plus_cross"],
        "Dxx_phase1_plus_geom_fraction_centered": resp["Dxx_phase1_plus_geom_fraction"],
        "Dyy_phase1_plus_total_centered": resp["Dyy_phase1_plus_total"],
        "Dyy_phase1_plus_geom_centered": resp["Dyy_phase1_plus_geom"],
        "Dyy_phase1_plus_geom_fraction_centered": resp["Dyy_phase1_plus_geom_fraction"],
        "Dxx_bcs_density_total_centered": resp["Dxx_total_bcs_density"],
        "Dxx_channel_sum_error_centered": resp["Dxx_phase1_plus_channel_sum_error"],
        **diag,
    }


def run_scan(args: argparse.Namespace) -> List[Row]:
    root = project_dir()
    params = load_parameter_sets(root / "models" / "model_parameter_sets_v1.json")
    base = params["npj2026_25gpa_nn_literature_anchor"]
    t_values = args.t_values
    channels = args.channels
    if args.offset_mode == "centered":
        offsets = [(0.5, 0.5)]
    elif args.offset_mode == "three":
        offsets = [(0.5, 0.5), (0.25, 0.25), (0.75, 0.75)]
    else:
        offsets = [(0.5, 0.5), (0.25, 0.25), (0.25, 0.75), (0.75, 0.25), (0.75, 0.75)]
    kmesh_n = args.kmesh
    q_step = args.phase_gradient_step
    delta0 = args.delta0
    eta_z = args.eta_z

    rows: List[Row] = []
    for channel in channels:
        print("CHANNEL", channel, flush=True)
        for tzz in t_values:
            ps = clone_with_tperp(base, tzz)
            twist = phase_twist_offset_summary(
                ps, kmesh_n, channel, delta0, eta_z, q_step, offsets
            )
            diag = centered_current_diagnostic(ps, kmesh_n, channel, delta0, eta_z)
            row: Row = {
                "scan": "phase3_tperp_v1",
                "source_parameter_set_id": base.parameter_set_id,
                "pairing_channel": channel,
                "kmesh": kmesh_n,
                "offset_count": len(offsets),
                "phase_gradient_step": q_step,
                "Delta0": delta0,
                "eta_z": eta_z,
                "t_zz_interlayer": tzz,
                "t_zz_interlayer_label": tperp_label(tzz),
                "epsilon_x": ps.tb["epsilon_x"],
                "t_xx_nn_x": ps.tb["t_xx_nn_x"],
                "t_zz_nn_x": ps.tb["t_zz_nn_x"],
                "t_xz_nn_x": ps.tb["t_xz_nn_x"],
                "D_phase_twist_norm_to_0p666": np.nan,
            }
            row.update(twist)
            row.update(diag)
            rows.append(row)
            print(
                "  tzz",
                f"{tzz:.3f}",
                "Dtwist",
                f"{twist['D_phase_twist_mean_xy_offsets']:.8e}",
                "geom_diag",
                f"{diag['Dxx_phase1_plus_geom_fraction_centered']:.5f}",
                flush=True,
            )
    for channel in channels:
        channel_rows = [r for r in rows if r["pairing_channel"] == channel]
        baseline_rows = [
            r for r in channel_rows if abs(float(r["t_zz_interlayer"]) - 0.666) < 1e-9
        ]
        if not baseline_rows:
            continue
        baseline = float(baseline_rows[0]["D_phase_twist_mean_xy_offsets"])
        if abs(baseline) < 1e-12:
            continue
        for row in channel_rows:
            row["D_phase_twist_norm_to_0p666"] = (
                float(row["D_phase_twist_mean_xy_offsets"]) / baseline
            )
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
        help="Offset averaging level.",
    )
    parser.add_argument(
        "--channels",
        nargs="+",
        default=["mirror_s_pm", "d_x2_y2", "orbital_selective_s"],
    )
    parser.add_argument(
        "--t-values",
        nargs="+",
        type=float,
        default=[0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.603, 0.666, 0.719, 0.85, 1.0],
    )
    parser.add_argument(
        "--output",
        default="scan_tperp_v1.csv",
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
