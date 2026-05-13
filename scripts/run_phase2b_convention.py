#!/usr/bin/env python3
"""Phase 2b: fix stiffness convention and improve BZ integration checks."""

from __future__ import annotations

import csv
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


def oneband_phase_energy(kpoints: Iterable[Tuple[float, float]], q: float, t: float, mu: float, delta: float) -> float:
    total = 0.0
    count = 0
    for kx, ky in kpoints:
        xi_p = -2.0 * t * (np.cos(kx + 0.5 * q) + np.cos(ky)) - mu
        xi_m = -2.0 * t * (np.cos(-kx + 0.5 * q) + np.cos(-ky)) - mu
        h = np.array([[xi_p, delta], [delta, -xi_m]], dtype=float)
        evals = np.linalg.eigvalsh(h)
        total += float(xi_m + np.sum(evals[evals < 0.0]))
        count += 1
    return total / count


def oneband_phase_known(kpoints: Iterable[Tuple[float, float]], t: float, mu: float, delta: float) -> float:
    vals = []
    for kx, ky in kpoints:
        xi = -2.0 * t * (np.cos(kx) + np.cos(ky)) - mu
        curv = 2.0 * t * np.cos(kx)
        e = np.sqrt(xi * xi + delta * delta)
        vals.append(0.25 * curv * (1.0 - xi / e))
    return float(np.mean(vals))


def run_oneband_phase_twist() -> List[Row]:
    rows: List[Row] = []
    for nk in [64, 128, 256]:
        kpoints = centered_kmesh(nk)
        known = oneband_phase_known(kpoints, t=1.0, mu=-0.5, delta=0.1)
        for q in [0.02, 0.01, 0.005, 0.0025]:
            e0 = oneband_phase_energy(kpoints, 0.0, t=1.0, mu=-0.5, delta=0.1)
            ep = oneband_phase_energy(kpoints, q, t=1.0, mu=-0.5, delta=0.1)
            em = oneband_phase_energy(kpoints, -q, t=1.0, mu=-0.5, delta=0.1)
            twist = (ep + em - 2.0 * e0) / (q * q)
            rows.append(
                {
                    "test": "oneband_phase_twist",
                    "kmesh": nk,
                    "phase_gradient_step": q,
                    "D_phase_twist": twist,
                    "D_known_phase_gradient": known,
                    "abs_error": abs(twist - known),
                    "rel_error": abs(twist - known) / max(abs(known), 1e-12),
                }
            )
            print("ONEBAND_PHASE", nk, q, "err", f"{abs(twist-known):.3e}")
    return rows


def solve_mu_for_kpoints(ps: ParameterSet, kpoints: List[Tuple[float, float]]) -> Tuple[float, float]:
    target = target_filling(ps)
    mu = solve_mu(ps, kpoints, target, smearing=1e-3)
    fill = filling_per_site(ps, mu, kpoints, smearing=1e-3)
    return mu, fill


def run_bilayer_convention_comparison(ps: ParameterSet) -> List[Row]:
    rows: List[Row] = []
    channel = "mirror_s_pm"
    delta0 = 0.01
    eta_z = 1.0
    for nk in [24, 32, 48, 64]:
        kpoints = centered_kmesh(nk)
        mu, fill = solve_mu_for_kpoints(ps, kpoints)
        kubo = compute_response_on_kpoints(ps, kpoints, mu, channel, delta0, eta_z)
        twist_x = phase_twist_stiffness(ps, kpoints, mu, "x", 0.005, channel, delta0, eta_z)
        twist_y = phase_twist_stiffness(ps, kpoints, mu, "y", 0.005, channel, delta0, eta_z)
        row: Row = {
            "test": "bilayer_convention_comparison",
            "parameter_set_id": ps.parameter_set_id,
            "pairing_channel": channel,
            "kmesh": nk,
            "offset": "centered",
            "mu": mu,
            "actual_filling_per_site": fill,
            "Delta0": delta0,
            "phase_gradient_step": 0.005,
            "Dxx_phase_twist": twist_x["Dxx_phase_twist"],
            "Dyy_phase_twist": twist_y["Dyy_phase_twist"],
            "D_phase_twist_mean_xy": 0.5 * (twist_x["Dxx_phase_twist"] + twist_y["Dyy_phase_twist"]),
            "D_phase_twist_xy_abs_diff": abs(twist_x["Dxx_phase_twist"] - twist_y["Dyy_phase_twist"]),
            "Dxx_kubo_bcs_density": kubo["Dxx_total_bcs_density"],
            "Dxx_kubo_phase1_plus": kubo["Dxx_phase1_plus_total"],
            "Dxx_phase1_plus_geom": kubo["Dxx_phase1_plus_geom"],
            "Dxx_phase1_plus_geom_fraction": kubo["Dxx_phase1_plus_geom_fraction"],
            "Dxx_kubo_bcs_minus_twist": kubo["Dxx_total_bcs_density"] - twist_x["Dxx_phase_twist"],
            "Dxx_phase1_plus_minus_twist": kubo["Dxx_phase1_plus_total"] - twist_x["Dxx_phase_twist"],
        }
        rows.append(row)
        print(
            "BILAYER_CONVENTION",
            nk,
            "twist",
            f"{row['Dxx_phase_twist']:.8e}",
            "phase1_plus",
            f"{row['Dxx_kubo_phase1_plus']:.8e}",
        )
    return rows


def run_offset_averaged_phase_twist(ps: ParameterSet) -> List[Row]:
    rows: List[Row] = []
    channel = "mirror_s_pm"
    delta0 = 0.01
    eta_z = 1.0
    offsets = [(0.5, 0.5), (0.25, 0.25), (0.25, 0.75), (0.75, 0.25), (0.75, 0.75)]
    for nk in [24, 32, 48, 64, 96]:
        values_x = []
        values_y = []
        for ox, oy in offsets:
            kpoints = shifted_kmesh(nk, ox, oy)
            mu, fill = solve_mu_for_kpoints(ps, kpoints)
            twist_x = phase_twist_stiffness(ps, kpoints, mu, "x", 0.005, channel, delta0, eta_z)
            twist_y = phase_twist_stiffness(ps, kpoints, mu, "y", 0.005, channel, delta0, eta_z)
            dx = float(twist_x["Dxx_phase_twist"])
            dy = float(twist_y["Dyy_phase_twist"])
            values_x.append(dx)
            values_y.append(dy)
            rows.append(
                {
                    "test": "offset_phase_twist_member",
                    "parameter_set_id": ps.parameter_set_id,
                    "pairing_channel": channel,
                    "kmesh": nk,
                    "offset_x": ox,
                    "offset_y": oy,
                    "mu": mu,
                    "actual_filling_per_site": fill,
                    "Delta0": delta0,
                    "phase_gradient_step": 0.005,
                    "Dxx_phase_twist": dx,
                    "Dyy_phase_twist": dy,
                    "D_phase_twist_mean_xy": 0.5 * (dx + dy),
                    "D_phase_twist_xy_abs_diff": abs(dx - dy),
                }
            )
        rows.append(
            {
                "test": "offset_phase_twist_summary",
                "parameter_set_id": ps.parameter_set_id,
                "pairing_channel": channel,
                "kmesh": nk,
                "offset_count": len(offsets),
                "Dxx_phase_twist_mean_offsets": float(np.mean(values_x)),
                "Dxx_phase_twist_std_offsets": float(np.std(values_x, ddof=0)),
                "Dyy_phase_twist_mean_offsets": float(np.mean(values_y)),
                "Dyy_phase_twist_std_offsets": float(np.std(values_y, ddof=0)),
                "D_phase_twist_mean_xy_offsets": float(0.5 * (np.mean(values_x) + np.mean(values_y))),
                "D_phase_twist_max_xy_abs_diff_offsets": float(max(abs(x - y) for x, y in zip(values_x, values_y))),
            }
        )
        print(
            "OFFSET_TWIST",
            nk,
            "mean",
            f"{np.mean(values_x):.8e}",
            "std",
            f"{np.std(values_x):.3e}",
        )
    return rows


def run_q_sensitivity(ps: ParameterSet) -> List[Row]:
    rows: List[Row] = []
    channel = "mirror_s_pm"
    delta0 = 0.01
    eta_z = 1.0
    nk = 64
    kpoints = centered_kmesh(nk)
    mu, fill = solve_mu_for_kpoints(ps, kpoints)
    previous = None
    for q in [0.02, 0.01, 0.005, 0.0025, 0.00125]:
        twist = phase_twist_stiffness(ps, kpoints, mu, "x", q, channel, delta0, eta_z)
        value = float(twist["Dxx_phase_twist"])
        row: Row = {
            "test": "phase_gradient_step_sensitivity",
            "parameter_set_id": ps.parameter_set_id,
            "pairing_channel": channel,
            "kmesh": nk,
            "mu": mu,
            "actual_filling_per_site": fill,
            "Delta0": delta0,
            "phase_gradient_step": q,
            "Dxx_phase_twist": value,
            "delta_from_previous_q": np.nan if previous is None else value - previous,
        }
        rows.append(row)
        previous = value
        print("Q_SENS", q, f"{value:.8e}")
    return rows


def main() -> int:
    root = project_dir()
    params = load_parameter_sets(root / "models" / "model_parameter_sets_v1.json")
    ps = params["npj2026_25gpa_nn_literature_anchor"]

    oneband = run_oneband_phase_twist()
    write_csv(root / "results" / "phase2b_oneband_phase_twist.csv", oneband)

    comparison = run_bilayer_convention_comparison(ps)
    write_csv(root / "results" / "phase2b_convention_comparison.csv", comparison)

    offset = run_offset_averaged_phase_twist(ps)
    write_csv(root / "results" / "phase2b_offset_phase_twist.csv", offset)

    q_sens = run_q_sensitivity(ps)
    write_csv(root / "results" / "phase2b_phase_gradient_sensitivity.csv", q_sens)

    print("WROTE Phase 2b outputs under", root / "results")
    return 0


if __name__ == "__main__":
    sys.exit(main())

