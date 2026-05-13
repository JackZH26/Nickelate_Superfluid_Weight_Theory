#!/usr/bin/env python3
"""Run Phase 2 validation checks for the bilayer nickelate prototype."""

from __future__ import annotations

import csv
from dataclasses import replace
from pathlib import Path
import sys
from typing import Dict, Iterable, List, Tuple, Union

import numpy as np

from nickelate_sw_model import (
    ParameterSet,
    band_objects,
    centered_kmesh,
    compute_response,
    electron_diamagnetic_kernel,
    filling_per_site,
    kubo_paramagnetic,
    load_parameter_sets,
    nambu_lift_current,
    normal_state_diagnostics,
    pairing_orbital,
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


def solve_for_mu(ps: ParameterSet, kmesh_n: int, smearing: float = 1e-3) -> Tuple[float, float]:
    kpoints = centered_kmesh(kmesh_n)
    target = target_filling(ps)
    mu = solve_mu(ps, kpoints, target, smearing=smearing)
    actual = filling_per_site(ps, mu, kpoints, smearing)
    return mu, actual


def run_kmesh_convergence(
    ps: ParameterSet,
    channels: Iterable[str],
    kmeshes: Iterable[int],
    delta0: float,
    eta_z: float,
) -> List[Row]:
    rows: List[Row] = []
    for channel in channels:
        previous: Dict[str, float] = {}
        for nk in kmeshes:
            mu, fill = solve_for_mu(ps, nk)
            response = compute_response(ps, nk, mu, channel, delta0, eta_z)
            diag = normal_state_diagnostics(ps, nk, mu)
            row: Row = {
                "test": "kmesh_convergence",
                "parameter_set_id": ps.parameter_set_id,
                "pairing_channel": channel,
                "kmesh": nk,
                "mu": mu,
                "actual_filling_per_site": fill,
                "Delta0": delta0,
                "eta_z": eta_z,
            }
            row.update(diag)
            row.update(response)
            if previous:
                row["Dxx_total_delta_from_prev"] = response["Dxx_total"] - previous["Dxx_total"]
                row["Dxx_total_rel_delta_from_prev"] = (
                    (response["Dxx_total"] - previous["Dxx_total"])
                    / max(abs(previous["Dxx_total"]), 1e-12)
                )
                row["Dxx_geom_fraction_delta_from_prev"] = (
                    response["Dxx_geom_fraction"] - previous["Dxx_geom_fraction"]
                )
            else:
                row["Dxx_total_delta_from_prev"] = np.nan
                row["Dxx_total_rel_delta_from_prev"] = np.nan
                row["Dxx_geom_fraction_delta_from_prev"] = np.nan
            previous = {
                "Dxx_total": float(response["Dxx_total"]),
                "Dxx_geom_fraction": float(response["Dxx_geom_fraction"]),
            }
            rows.append(row)
            print(
                "KMESH",
                channel,
                nk,
                "Dxx_total",
                f"{response['Dxx_total']:.8e}",
                "geom_frac",
                f"{response['Dxx_geom_fraction']:.8e}",
            )
    return rows


def clone_with_tb(ps: ParameterSet, parameter_set_id: str, tb_updates: Dict[str, float]) -> ParameterSet:
    tb = dict(ps.tb)
    tb.update(tb_updates)
    return replace(ps, parameter_set_id=parameter_set_id, tb=tb)


def run_decoupled_limit(ps: ParameterSet, kmesh_n: int, delta0: float, eta_z: float) -> List[Row]:
    variants = [
        ps,
        clone_with_tb(ps, "no_interlayer_keep_xz", {"t_zz_interlayer": 0.0}),
        clone_with_tb(
            ps,
            "full_decoupled_no_tperp_no_txz",
            {"t_zz_interlayer": 0.0, "t_xz_nn_x": 0.0, "t_xz_nn_y": 0.0},
        ),
        clone_with_tb(ps, "weak_interlayer_tzz_0p2", {"t_zz_interlayer": 0.2}),
        clone_with_tb(ps, "strong_interlayer_tzz_0p85", {"t_zz_interlayer": 0.85}),
    ]
    rows: List[Row] = []
    for variant in variants:
        mu, fill = solve_for_mu(variant, kmesh_n)
        response = compute_response(variant, kmesh_n, mu, "mirror_s_pm", delta0, eta_z)
        diag = normal_state_diagnostics(variant, kmesh_n, mu)
        row: Row = {
            "test": "decoupled_limit",
            "parameter_set_id": variant.parameter_set_id,
            "pairing_channel": "mirror_s_pm",
            "kmesh": kmesh_n,
            "mu": mu,
            "actual_filling_per_site": fill,
            "Delta0": delta0,
            "eta_z": eta_z,
            "t_zz_interlayer": variant.tb.get("t_zz_interlayer", np.nan),
            "t_xz_nn_x": variant.tb.get("t_xz_nn_x", np.nan),
            "t_xz_nn_y": variant.tb.get("t_xz_nn_y", np.nan),
        }
        row.update(diag)
        row.update(response)
        rows.append(row)
        print(
            "DECOUPLED",
            variant.parameter_set_id,
            "Dxx_total",
            f"{response['Dxx_total']:.8e}",
            "geom",
            f"{response['Dxx_geom']:.8e}",
            "geom_frac",
            f"{response['Dxx_geom_fraction']:.8e}",
        )
    return rows


def phase_matrix(rng: np.random.Generator, n: int) -> np.ndarray:
    return np.diag(np.exp(1j * rng.uniform(0.0, 2.0 * np.pi, size=n)))


def one_k_response_gauge_rotated(
    ps: ParameterSet,
    kx: float,
    ky: float,
    mu: float,
    axis: str,
    channel: str,
    delta0: float,
    eta_z: float,
    rng: np.random.Generator,
) -> Dict[str, float]:
    obj_k = band_objects(ps, kx, ky, mu, axis=axis)
    obj_m = band_objects(ps, -kx, -ky, mu, axis=axis)
    n = len(obj_k["eps"])
    gk = phase_matrix(rng, n)
    gm = phase_matrix(rng, n)

    def rotate(mat: np.ndarray, g: np.ndarray) -> np.ndarray:
        return g.conj().T @ mat @ g

    v_full_k = rotate(obj_k["v_full"], gk)
    v_full_m = rotate(obj_m["v_full"], gm)
    v_intra_k = rotate(obj_k["v_intra"], gk)
    v_intra_m = rotate(obj_m["v_intra"], gm)
    v_inter_k = rotate(obj_k["v_inter"], gk)
    v_inter_m = rotate(obj_m["v_inter"], gm)
    k_band = rotate(obj_k["k_band"], gk)

    delta_orb = pairing_orbital(channel, kx, ky, delta0, eta_z)
    delta_band = obj_k["u"].conj().T @ delta_orb @ obj_m["u"].conj()
    delta_band = gk.conj().T @ delta_band @ gm.conj()

    h_bdg = np.block(
        [
            [np.diag(obj_k["eps"]), delta_band],
            [delta_band.conj().T, -np.diag(obj_m["eps"])],
        ]
    )
    evals, evecs = np.linalg.eigh(h_bdg)

    j_full = nambu_lift_current(v_full_k, v_full_m)
    j_intra = nambu_lift_current(v_intra_k, v_intra_m)
    j_inter = nambu_lift_current(v_inter_k, v_inter_m)

    dia = electron_diamagnetic_kernel(evals, evecs, k_band)
    raw_full = kubo_paramagnetic(evals, evecs, j_full, j_full)
    raw_intra = kubo_paramagnetic(evals, evecs, j_intra, j_intra)
    raw_inter = kubo_paramagnetic(evals, evecs, j_inter, j_inter)
    raw_cross = (
        kubo_paramagnetic(evals, evecs, j_intra, j_inter)
        + kubo_paramagnetic(evals, evecs, j_inter, j_intra)
    )
    return {
        "dia": dia,
        "para_full": -0.5 * raw_full,
        "para_intra": -0.5 * raw_intra,
        "para_inter": -0.5 * raw_inter,
        "para_cross": -0.5 * raw_cross,
    }


def compute_response_gauge_rotated(
    ps: ParameterSet,
    kmesh_n: int,
    mu: float,
    channel: str,
    delta0: float,
    eta_z: float,
    seed: int,
) -> Dict[str, float]:
    rng = np.random.default_rng(seed)
    kpoints = centered_kmesh(kmesh_n)
    out: Dict[str, float] = {}
    for axis in ("x", "y"):
        acc = {"dia": 0.0, "para_full": 0.0, "para_intra": 0.0, "para_inter": 0.0, "para_cross": 0.0}
        for kx, ky in kpoints:
            vals = one_k_response_gauge_rotated(ps, kx, ky, mu, axis, channel, delta0, eta_z, rng)
            for key in acc:
                acc[key] += vals[key]
        for key in acc:
            acc[key] /= len(kpoints)
        conv = acc["dia"] + acc["para_intra"]
        geom = acc["para_inter"]
        cross = acc["para_cross"]
        total = acc["dia"] + acc["para_full"]
        out[f"D{axis}{axis}_dia"] = acc["dia"]
        out[f"D{axis}{axis}_conv"] = conv
        out[f"D{axis}{axis}_geom"] = geom
        out[f"D{axis}{axis}_cross"] = cross
        out[f"D{axis}{axis}_total"] = total
        out[f"D{axis}{axis}_geom_fraction"] = geom / total if abs(total) > 1e-12 else np.nan
        out[f"D{axis}{axis}_channel_sum_error"] = abs(total - (conv + geom + cross))
    return out


def run_gauge_test(ps: ParameterSet, kmesh_n: int, delta0: float, eta_z: float, seeds: Iterable[int]) -> List[Row]:
    channel = "mirror_s_pm"
    mu, fill = solve_for_mu(ps, kmesh_n)
    base = compute_response(ps, kmesh_n, mu, channel, delta0, eta_z)
    keys = ["Dxx_total", "Dxx_conv", "Dxx_geom", "Dxx_cross", "Dxx_geom_fraction"]
    rows: List[Row] = []
    for seed in seeds:
        rotated = compute_response_gauge_rotated(ps, kmesh_n, mu, channel, delta0, eta_z, seed)
        diffs = {f"{key}_abs_diff": abs(rotated[key] - base[key]) for key in keys}
        row: Row = {
            "test": "gauge_random_phase",
            "parameter_set_id": ps.parameter_set_id,
            "pairing_channel": channel,
            "kmesh": kmesh_n,
            "seed": seed,
            "mu": mu,
            "actual_filling_per_site": fill,
            "max_abs_diff": max(diffs.values()),
        }
        row.update(diffs)
        rows.append(row)
        print("GAUGE", seed, "max_abs_diff", f"{row['max_abs_diff']:.3e}")
    return rows


def oneband_bcs_benchmark(kmesh_n: int = 256, t: float = 1.0, mu: float = -0.5, delta: float = 0.1) -> Row:
    rows = []
    for kx, ky in centered_kmesh(kmesh_n):
        xi = -2.0 * t * (np.cos(kx) + np.cos(ky)) - mu
        vel = 2.0 * t * np.sin(kx)
        curv = 2.0 * t * np.cos(kx)
        h = np.array([[xi, delta], [delta, -xi]], dtype=float)
        evals, evecs = np.linalg.eigh(h)
        j = np.array([[vel, 0.0], [0.0, -vel]], dtype=float)
        raw = kubo_paramagnetic(evals, evecs, j, j)
        occ = evals < 0
        rho_e = evecs[:1, occ] @ evecs[:1, occ].T
        dia = float(curv * rho_e[0, 0])
        total = dia - 0.5 * raw
        e = np.sqrt(xi * xi + delta * delta)
        known = 0.5 * curv * (1.0 - xi / e) - 0.5 * vel * vel * delta * delta / (e**3)
        rows.append((dia, raw, total, known, abs(total - known)))
    arr = np.array(rows)
    return {
        "test": "oneband_bcs_lattice",
        "kmesh": kmesh_n,
        "t": t,
        "mu": mu,
        "Delta0": delta,
        "Dxx_dia_mean": float(np.mean(arr[:, 0])),
        "Dxx_para_raw_mean": float(np.mean(arr[:, 1])),
        "Dxx_total_mean": float(np.mean(arr[:, 2])),
        "Dxx_known_mean": float(np.mean(arr[:, 3])),
        "mean_abs_error": float(np.mean(arr[:, 4])),
        "max_abs_error": float(np.max(arr[:, 4])),
    }


def main() -> int:
    root = project_dir()
    params = load_parameter_sets(root / "models" / "model_parameter_sets_v1.json")
    ps = params["npj2026_25gpa_nn_literature_anchor"]
    delta0 = 0.01
    eta_z = 1.0

    convergence = run_kmesh_convergence(
        ps,
        channels=["mirror_s_pm", "d_x2_y2", "orbital_selective_s"],
        kmeshes=[16, 24, 32, 48, 64],
        delta0=delta0,
        eta_z=eta_z,
    )
    write_csv(root / "results" / "qc_convergence_table.csv", convergence)

    decoupled = run_decoupled_limit(ps, kmesh_n=32, delta0=delta0, eta_z=eta_z)
    write_csv(root / "results" / "qc_decoupled_limit.csv", decoupled)

    gauge = run_gauge_test(ps, kmesh_n=16, delta0=delta0, eta_z=eta_z, seeds=[1, 2, 3, 4, 5])
    write_csv(root / "results" / "qc_gauge_test.csv", gauge)

    oneband = [oneband_bcs_benchmark(kmesh_n=256, t=1.0, mu=-0.5, delta=0.1)]
    write_csv(root / "results" / "qc_oneband_bcs.csv", oneband)
    print("ONEBAND", "max_abs_error", f"{oneband[0]['max_abs_error']:.3e}")

    print("WROTE Phase 2 QC outputs under", root / "results")
    return 0


if __name__ == "__main__":
    sys.exit(main())

