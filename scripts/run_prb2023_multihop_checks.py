#!/usr/bin/env python3
"""Validation checks for the PRB 2023 Table I multihop Hamiltonian."""

from __future__ import annotations

import csv
from dataclasses import replace
from pathlib import Path
import sys
from typing import Dict, List

import numpy as np

from nickelate_sw_model import (
    ParameterSet,
    centered_kmesh,
    filling_per_site,
    h0,
    load_parameter_sets,
    phase_twist_stiffness,
    solve_mu,
    velocity,
    curvature,
)


Row = Dict[str, object]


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


def max_abs(mat: np.ndarray) -> float:
    return float(np.max(np.abs(mat)))


def add_row(rows: List[Row], check_id: str, metric: str, value: float, tolerance: float, notes: str) -> None:
    rows.append(
        {
            "check_id": check_id,
            "metric": metric,
            "value": value,
            "tolerance": tolerance,
            "passed": bool(value <= tolerance),
            "notes": notes,
        }
    )


def shifted_h(ps: ParameterSet, kx: float, ky: float, axis: str, step: float) -> tuple:
    if axis == "x":
        return (
            h0(ps, kx + step, ky, mu=0.0),
            h0(ps, kx - step, ky, mu=0.0),
        )
    if axis == "y":
        return (
            h0(ps, kx, ky + step, mu=0.0),
            h0(ps, kx, ky - step, mu=0.0),
        )
    raise ValueError(axis)


def finite_difference_velocity(ps: ParameterSet, kx: float, ky: float, axis: str) -> np.ndarray:
    step = 1e-6
    hp, hm = shifted_h(ps, kx, ky, axis, step)
    return (hp - hm) / (2.0 * step)


def finite_difference_curvature(ps: ParameterSet, kx: float, ky: float, axis: str) -> np.ndarray:
    step = 1e-4
    hp, hm = shifted_h(ps, kx, ky, axis, step)
    h_center = h0(ps, kx, ky, mu=0.0)
    return (hp - 2.0 * h_center + hm) / (step * step)


def sign_flipped_xz(ps: ParameterSet) -> ParameterSet:
    tb = dict(ps.tb)
    for key in ("t1_xz_abs", "t3_xz_abs", "t0z_xz", "t1z_xz_abs"):
        if key in tb:
            tb[key] = -tb[key]
    return replace(ps, parameter_set_id=f"{ps.parameter_set_id}_xz_sign_flip", tb=tb)


def reduced_multihop_for_nn_check(ps: ParameterSet) -> ParameterSet:
    tb = dict(ps.tb)
    for key in (
        "t2_xx",
        "t3_xx",
        "t2_zz",
        "t3_zz",
        "t3_xz_abs",
        "t1z_xx",
        "t1z_zz",
        "t1z_xz_abs",
    ):
        tb[key] = 0.0
    return replace(ps, parameter_set_id=f"{ps.parameter_set_id}_nn_reduction", tb=tb)


def nn_equivalent(ps: ParameterSet) -> ParameterSet:
    tb = ps.tb
    return ParameterSet(
        parameter_set_id="nn_equivalent_of_prb2023_reduced",
        source_id=ps.source_id,
        units=ps.units,
        hamiltonian_family="nearest_neighbor_bilayer",
        target_filling_per_site=ps.target_filling_per_unit_cell / 2.0,
        tb={
            "epsilon_x": tb["onsite_x"],
            "epsilon_z": tb["onsite_z"],
            "t_xx_nn_x": tb["t1_xx"],
            "t_xx_nn_y": tb["t1_xx"],
            "t_zz_nn_x": tb["t1_zz"],
            "t_zz_nn_y": tb["t1_zz"],
            "t_xz_nn_x": tb["t1_xz_abs"],
            "t_xz_nn_y": -tb["t1_xz_abs"],
            "t_xx_interlayer": tb.get("t0z_xx", 0.0),
            "t_xz_interlayer": tb.get("t0z_xz", 0.0),
            "t_zz_interlayer": tb.get("t0z_zz", 0.0),
        },
    )


def run_checks(ps: ParameterSet) -> List[Row]:
    rows: List[Row] = []
    rng = np.random.default_rng(20260513)
    kpoints = [(float(rng.uniform(-np.pi, np.pi)), float(rng.uniform(-np.pi, np.pi))) for _ in range(12)]

    max_herm = 0.0
    max_even_eigs = 0.0
    max_velocity_fd = 0.0
    max_curvature_fd = 0.0
    for kx, ky in kpoints:
        hk = h0(ps, kx, ky, mu=0.0)
        max_herm = max(max_herm, max_abs(hk - hk.T.conj()))
        eigs_k = np.linalg.eigvalsh(hk)
        eigs_m = np.linalg.eigvalsh(h0(ps, -kx, -ky, mu=0.0))
        max_even_eigs = max(max_even_eigs, max_abs(eigs_k - eigs_m))
        for axis in ("x", "y"):
            max_velocity_fd = max(
                max_velocity_fd,
                max_abs(velocity(ps, kx, ky, axis) - finite_difference_velocity(ps, kx, ky, axis)),
            )
            max_curvature_fd = max(
                max_curvature_fd,
                max_abs(curvature(ps, kx, ky, axis) - finite_difference_curvature(ps, kx, ky, axis)),
            )
    add_row(rows, "hermiticity", "max_abs_H_minus_Hdagger", max_herm, 1e-12, "Random-k Hermiticity.")
    add_row(rows, "time_reversal_even_spectrum", "max_abs_eig_Ek_minus_EminusK", max_even_eigs, 1e-12, "Real even-cosine model spectrum.")
    add_row(rows, "velocity_finite_difference", "max_abs_analytic_minus_fd", max_velocity_fd, 1e-8, "Central difference step 1e-6.")
    add_row(rows, "curvature_finite_difference", "max_abs_analytic_minus_fd", max_curvature_fd, 1e-6, "Central difference step 1e-4.")

    flipped = sign_flipped_xz(ps)
    gauge = np.diag([1.0, -1.0, 1.0, -1.0])
    max_gauge = 0.0
    max_gauge_eigs = 0.0
    for kx, ky in kpoints:
        transformed = gauge @ h0(ps, kx, ky, mu=0.0) @ gauge
        flipped_h = h0(flipped, kx, ky, mu=0.0)
        max_gauge = max(max_gauge, max_abs(transformed - flipped_h))
        max_gauge_eigs = max(
            max_gauge_eigs,
            max_abs(np.linalg.eigvalsh(transformed) - np.linalg.eigvalsh(flipped_h)),
        )
    add_row(rows, "xz_gauge_flip_matrix", "max_abs_GHG_minus_Hflip", max_gauge, 1e-12, "Orbital z -> -z gauge check.")
    add_row(rows, "xz_gauge_flip_spectrum", "max_abs_eigs_GHG_minus_Hflip", max_gauge_eigs, 1e-12, "Spectrum is invariant under the sign convention flip.")

    reduced = reduced_multihop_for_nn_check(ps)
    nn = nn_equivalent(reduced)
    max_reduction = 0.0
    for kx, ky in kpoints:
        max_reduction = max(max_reduction, max_abs(h0(reduced, kx, ky, mu=0.0) - h0(nn, kx, ky, mu=0.0)))
    add_row(rows, "nn_reduction", "max_abs_multihop_reduced_minus_nn", max_reduction, 1e-12, "Remote terms zeroed and mapped to nearest-neighbor family.")

    kmesh = centered_kmesh(24)
    target = ps.target_filling_per_unit_cell / 2.0
    mu = solve_mu(ps, kmesh, target, smearing=1e-3)
    fill = filling_per_site(ps, mu, kmesh, smearing=1e-3)
    rows.append(
        {
            "check_id": "chemical_potential",
            "metric": "actual_minus_target_filling",
            "value": fill - target,
            "tolerance": 1e-7,
            "passed": bool(abs(fill - target) <= 1e-7),
            "notes": f"kmesh=24, mu={mu:.10f}, target={target:.6f}",
        }
    )

    twist_x = phase_twist_stiffness(ps, kmesh, mu, "x", 0.005, "mirror_s_pm", 0.01, 1.0)
    twist_y = phase_twist_stiffness(ps, kmesh, mu, "y", 0.005, "mirror_s_pm", 0.01, 1.0)
    dxx = float(twist_x["Dxx_phase_twist"])
    dyy = float(twist_y["Dyy_phase_twist"])
    rows.append(
        {
            "check_id": "phase_twist_smoke",
            "metric": "Dxx_phase_twist",
            "value": dxx,
            "tolerance": np.nan,
            "passed": bool(np.isfinite(dxx)),
            "notes": "kmesh=24, q=0.005, mirror_s_pm, Delta0=0.01",
        }
    )
    rows.append(
        {
            "check_id": "phase_twist_smoke",
            "metric": "Dyy_phase_twist",
            "value": dyy,
            "tolerance": np.nan,
            "passed": bool(np.isfinite(dyy)),
            "notes": "kmesh=24, q=0.005, mirror_s_pm, Delta0=0.01",
        }
    )
    rows.append(
        {
            "check_id": "phase_twist_xy_symmetry",
            "metric": "abs_Dxx_minus_Dyy",
            "value": abs(dxx - dyy),
            "tolerance": 1e-8,
            "passed": bool(abs(dxx - dyy) <= 1e-8),
            "notes": "Tetragonal Table I implementation should be x-y symmetric.",
        }
    )
    return rows


def main() -> int:
    root = project_dir()
    params = load_parameter_sets(root / "models" / "model_parameter_sets_v1.json")
    ps = params["prb2023_tableI_multihop_crosscheck"]
    rows = run_checks(ps)
    out = root / "results" / "prb2023_multihop_validation.csv"
    write_csv(out, rows)
    failed = [r for r in rows if not r["passed"]]
    for row in rows:
        print(row["check_id"], row["metric"], row["value"], "PASS" if row["passed"] else "FAIL")
    print("WROTE", out)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
