#!/usr/bin/env python3
"""Bilayer nickelate tight-binding BdG superfluid-weight prototype.

Phase 1 scope:
- nearest-neighbor and PRB 2023 Table I bilayer two-orbital Hamiltonians;
- chemical-potential solve for target filling;
- band-basis intra/inter current split;
- zero-temperature BdG Kubo kernel with transparent channel sums.

The absolute prefactor and lattice-response convention are intentionally kept
explicit. Phase 2 should validate these conventions before interpretation.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple, Union

import numpy as np


Array = np.ndarray


@dataclass(frozen=True)
class ParameterSet:
    parameter_set_id: str
    source_id: str
    units: str
    hamiltonian_family: str
    tb: Dict[str, float]
    target_filling_per_site: Optional[float] = None
    target_filling_per_unit_cell: Optional[float] = None


def load_parameter_sets(path: Path) -> Dict[str, ParameterSet]:
    data = json.loads(path.read_text())
    out: Dict[str, ParameterSet] = {}
    for item in data["parameter_sets"]:
        out[item["parameter_set_id"]] = ParameterSet(
            parameter_set_id=item["parameter_set_id"],
            source_id=item.get("source_id", ""),
            units=item.get("units", ""),
            hamiltonian_family=item.get("hamiltonian_family", ""),
            tb={k: float(v) for k, v in item["tb"].items() if isinstance(v, (int, float))},
            target_filling_per_site=(
                float(item["target_filling_per_site"])
                if item.get("target_filling_per_site") is not None
                else None
            ),
            target_filling_per_unit_cell=(
                float(item["target_filling_per_unit_cell"])
                if item.get("target_filling_per_unit_cell") is not None
                else None
            ),
        )
    return out


def centered_kmesh(n: int) -> List[Tuple[float, float]]:
    return shifted_kmesh(n, offset_x=0.5, offset_y=0.5)


def shifted_kmesh(n: int, offset_x: float = 0.5, offset_y: float = 0.5) -> List[Tuple[float, float]]:
    step = 2.0 * np.pi / n
    vals_x = -np.pi + (np.arange(n) + offset_x) * step
    vals_y = -np.pi + (np.arange(n) + offset_y) * step
    return [(float(kx), float(ky)) for kx in vals_x for ky in vals_y]


def _require_nn(ps: ParameterSet) -> None:
    if ps.hamiltonian_family != "nearest_neighbor_bilayer":
        raise ValueError(
            f"Expected nearest_neighbor_bilayer, got {ps.hamiltonian_family}"
        )


def _require_multihop_tableI(ps: ParameterSet) -> None:
    if ps.hamiltonian_family != "multihop_bilayer_tableI":
        raise ValueError(
            f"Expected multihop_bilayer_tableI, got {ps.hamiltonian_family}"
        )


def h0(ps: ParameterSet, kx: float, ky: float, mu: float = 0.0) -> Array:
    if ps.hamiltonian_family == "nearest_neighbor_bilayer":
        return h0_nn(ps, kx, ky, mu)
    if ps.hamiltonian_family == "multihop_bilayer_tableI":
        return h0_multihop_tableI(ps, kx, ky, mu)
    raise ValueError(f"Unsupported Hamiltonian family: {ps.hamiltonian_family}")


def velocity(ps: ParameterSet, kx: float, ky: float, axis: str) -> Array:
    if ps.hamiltonian_family == "nearest_neighbor_bilayer":
        return velocity_nn(ps, kx, ky, axis)
    if ps.hamiltonian_family == "multihop_bilayer_tableI":
        return velocity_multihop_tableI(ps, kx, ky, axis)
    raise ValueError(f"Unsupported Hamiltonian family: {ps.hamiltonian_family}")


def curvature(ps: ParameterSet, kx: float, ky: float, axis: str) -> Array:
    if ps.hamiltonian_family == "nearest_neighbor_bilayer":
        return curvature_nn(ps, kx, ky, axis)
    if ps.hamiltonian_family == "multihop_bilayer_tableI":
        return curvature_multihop_tableI(ps, kx, ky, axis)
    raise ValueError(f"Unsupported Hamiltonian family: {ps.hamiltonian_family}")


def h0_nn(ps: ParameterSet, kx: float, ky: float, mu: float = 0.0) -> Array:
    """Normal-state 4x4 Hamiltonian in basis x1,z1,x2,z2."""
    _require_nn(ps)
    p = ps.tb
    cx, cy = np.cos(kx), np.cos(ky)

    ex = p.get("epsilon_x", p.get("e_x", 0.0))
    ez = p.get("epsilon_z", p.get("e_z", 0.0))
    h_xx = ex + 2.0 * p["t_xx_nn_x"] * cx + 2.0 * p["t_xx_nn_y"] * cy - mu
    h_zz = ez + 2.0 * p["t_zz_nn_x"] * cx + 2.0 * p["t_zz_nn_y"] * cy - mu
    h_xz = 2.0 * p["t_xz_nn_x"] * cx + 2.0 * p["t_xz_nn_y"] * cy

    inter_xx = p.get("t_xx_interlayer", 0.0)
    inter_xz = p.get("t_xz_interlayer", 0.0)
    inter_zz = p.get("t_zz_interlayer", 0.0)

    h = np.array(
        [
            [h_xx, h_xz, inter_xx, inter_xz],
            [h_xz, h_zz, inter_xz, inter_zz],
            [inter_xx, inter_xz, h_xx, h_xz],
            [inter_xz, inter_zz, h_xz, h_zz],
        ],
        dtype=float,
    )
    return h


def h0_multihop_tableI(ps: ParameterSet, kx: float, ky: float, mu: float = 0.0) -> Array:
    """PRB 2023 Table I multihop Hamiltonian in basis x1,z1,x2,z2."""
    _require_multihop_tableI(ps)
    p = ps.tb
    cx, cy = np.cos(kx), np.cos(ky)
    c2x, c2y = np.cos(2.0 * kx), np.cos(2.0 * ky)

    h_xx = (
        p["onsite_x"]
        + 2.0 * p["t1_xx"] * (cx + cy)
        + 4.0 * p.get("t2_xx", 0.0) * cx * cy
        + 2.0 * p.get("t3_xx", 0.0) * (c2x + c2y)
        - mu
    )
    h_zz = (
        p["onsite_z"]
        + 2.0 * p["t1_zz"] * (cx + cy)
        + 4.0 * p.get("t2_zz", 0.0) * cx * cy
        + 2.0 * p.get("t3_zz", 0.0) * (c2x + c2y)
        - mu
    )
    h_xz = (
        2.0 * p.get("t1_xz_abs", 0.0) * (cx - cy)
        + 2.0 * p.get("t3_xz_abs", 0.0) * (c2x - c2y)
    )

    inter_xx = p.get("t0z_xx", 0.0) + 2.0 * p.get("t1z_xx", 0.0) * (cx + cy)
    inter_zz = p.get("t0z_zz", 0.0) + 2.0 * p.get("t1z_zz", 0.0) * (cx + cy)
    inter_xz = (
        p.get("t0z_xz", 0.0)
        + 2.0 * p.get("t1z_xz_abs", 0.0) * (cx - cy)
    )

    return np.array(
        [
            [h_xx, h_xz, inter_xx, inter_xz],
            [h_xz, h_zz, inter_xz, inter_zz],
            [inter_xx, inter_xz, h_xx, h_xz],
            [inter_xz, inter_zz, h_xz, h_zz],
        ],
        dtype=float,
    )


def velocity_nn(ps: ParameterSet, kx: float, ky: float, axis: str) -> Array:
    _require_nn(ps)
    p = ps.tb
    if axis == "x":
        s = np.sin(kx)
        d_xx = -2.0 * p["t_xx_nn_x"] * s
        d_zz = -2.0 * p["t_zz_nn_x"] * s
        d_xz = -2.0 * p["t_xz_nn_x"] * s
    elif axis == "y":
        s = np.sin(ky)
        d_xx = -2.0 * p["t_xx_nn_y"] * s
        d_zz = -2.0 * p["t_zz_nn_y"] * s
        d_xz = -2.0 * p["t_xz_nn_y"] * s
    else:
        raise ValueError(f"axis must be x or y, got {axis}")
    return np.array(
        [
            [d_xx, d_xz, 0.0, 0.0],
            [d_xz, d_zz, 0.0, 0.0],
            [0.0, 0.0, d_xx, d_xz],
            [0.0, 0.0, d_xz, d_zz],
        ],
        dtype=float,
    )


def velocity_multihop_tableI(ps: ParameterSet, kx: float, ky: float, axis: str) -> Array:
    _require_multihop_tableI(ps)
    p = ps.tb
    sx, sy = np.sin(kx), np.sin(ky)
    cx, cy = np.cos(kx), np.cos(ky)
    s2x, s2y = np.sin(2.0 * kx), np.sin(2.0 * ky)

    if axis == "x":
        d_xx = (
            -2.0 * p["t1_xx"] * sx
            - 4.0 * p.get("t2_xx", 0.0) * sx * cy
            - 4.0 * p.get("t3_xx", 0.0) * s2x
        )
        d_zz = (
            -2.0 * p["t1_zz"] * sx
            - 4.0 * p.get("t2_zz", 0.0) * sx * cy
            - 4.0 * p.get("t3_zz", 0.0) * s2x
        )
        d_xz = (
            -2.0 * p.get("t1_xz_abs", 0.0) * sx
            - 4.0 * p.get("t3_xz_abs", 0.0) * s2x
        )
        d_inter_xx = -2.0 * p.get("t1z_xx", 0.0) * sx
        d_inter_zz = -2.0 * p.get("t1z_zz", 0.0) * sx
        d_inter_xz = -2.0 * p.get("t1z_xz_abs", 0.0) * sx
    elif axis == "y":
        d_xx = (
            -2.0 * p["t1_xx"] * sy
            - 4.0 * p.get("t2_xx", 0.0) * cx * sy
            - 4.0 * p.get("t3_xx", 0.0) * s2y
        )
        d_zz = (
            -2.0 * p["t1_zz"] * sy
            - 4.0 * p.get("t2_zz", 0.0) * cx * sy
            - 4.0 * p.get("t3_zz", 0.0) * s2y
        )
        d_xz = (
            2.0 * p.get("t1_xz_abs", 0.0) * sy
            + 4.0 * p.get("t3_xz_abs", 0.0) * s2y
        )
        d_inter_xx = -2.0 * p.get("t1z_xx", 0.0) * sy
        d_inter_zz = -2.0 * p.get("t1z_zz", 0.0) * sy
        d_inter_xz = 2.0 * p.get("t1z_xz_abs", 0.0) * sy
    else:
        raise ValueError(f"axis must be x or y, got {axis}")

    return np.array(
        [
            [d_xx, d_xz, d_inter_xx, d_inter_xz],
            [d_xz, d_zz, d_inter_xz, d_inter_zz],
            [d_inter_xx, d_inter_xz, d_xx, d_xz],
            [d_inter_xz, d_inter_zz, d_xz, d_zz],
        ],
        dtype=float,
    )


def curvature_nn(ps: ParameterSet, kx: float, ky: float, axis: str) -> Array:
    _require_nn(ps)
    p = ps.tb
    if axis == "x":
        c = np.cos(kx)
        d2_xx = -2.0 * p["t_xx_nn_x"] * c
        d2_zz = -2.0 * p["t_zz_nn_x"] * c
        d2_xz = -2.0 * p["t_xz_nn_x"] * c
    elif axis == "y":
        c = np.cos(ky)
        d2_xx = -2.0 * p["t_xx_nn_y"] * c
        d2_zz = -2.0 * p["t_zz_nn_y"] * c
        d2_xz = -2.0 * p["t_xz_nn_y"] * c
    else:
        raise ValueError(f"axis must be x or y, got {axis}")
    return np.array(
        [
            [d2_xx, d2_xz, 0.0, 0.0],
            [d2_xz, d2_zz, 0.0, 0.0],
            [0.0, 0.0, d2_xx, d2_xz],
            [0.0, 0.0, d2_xz, d2_zz],
        ],
        dtype=float,
    )


def curvature_multihop_tableI(ps: ParameterSet, kx: float, ky: float, axis: str) -> Array:
    _require_multihop_tableI(ps)
    p = ps.tb
    cx, cy = np.cos(kx), np.cos(ky)
    c2x, c2y = np.cos(2.0 * kx), np.cos(2.0 * ky)

    if axis == "x":
        d2_xx = (
            -2.0 * p["t1_xx"] * cx
            - 4.0 * p.get("t2_xx", 0.0) * cx * cy
            - 8.0 * p.get("t3_xx", 0.0) * c2x
        )
        d2_zz = (
            -2.0 * p["t1_zz"] * cx
            - 4.0 * p.get("t2_zz", 0.0) * cx * cy
            - 8.0 * p.get("t3_zz", 0.0) * c2x
        )
        d2_xz = (
            -2.0 * p.get("t1_xz_abs", 0.0) * cx
            - 8.0 * p.get("t3_xz_abs", 0.0) * c2x
        )
        d2_inter_xx = -2.0 * p.get("t1z_xx", 0.0) * cx
        d2_inter_zz = -2.0 * p.get("t1z_zz", 0.0) * cx
        d2_inter_xz = -2.0 * p.get("t1z_xz_abs", 0.0) * cx
    elif axis == "y":
        d2_xx = (
            -2.0 * p["t1_xx"] * cy
            - 4.0 * p.get("t2_xx", 0.0) * cx * cy
            - 8.0 * p.get("t3_xx", 0.0) * c2y
        )
        d2_zz = (
            -2.0 * p["t1_zz"] * cy
            - 4.0 * p.get("t2_zz", 0.0) * cx * cy
            - 8.0 * p.get("t3_zz", 0.0) * c2y
        )
        d2_xz = (
            2.0 * p.get("t1_xz_abs", 0.0) * cy
            + 8.0 * p.get("t3_xz_abs", 0.0) * c2y
        )
        d2_inter_xx = -2.0 * p.get("t1z_xx", 0.0) * cy
        d2_inter_zz = -2.0 * p.get("t1z_zz", 0.0) * cy
        d2_inter_xz = 2.0 * p.get("t1z_xz_abs", 0.0) * cy
    else:
        raise ValueError(f"axis must be x or y, got {axis}")

    return np.array(
        [
            [d2_xx, d2_xz, d2_inter_xx, d2_inter_xz],
            [d2_xz, d2_zz, d2_inter_xz, d2_inter_zz],
            [d2_inter_xx, d2_inter_xz, d2_xx, d2_xz],
            [d2_inter_xz, d2_inter_zz, d2_xz, d2_zz],
        ],
        dtype=float,
    )


def fermi(x: Array, smearing: float) -> Array:
    z = np.clip(x / smearing, -80.0, 80.0)
    return 1.0 / (np.exp(z) + 1.0)


def filling_per_site(ps: ParameterSet, mu: float, kmesh: Iterable[Tuple[float, float]], smearing: float) -> float:
    """Spin-degenerate filling per Ni site.

    The two-site unit cell and spin degeneracy cancel, so this equals the
    k-averaged number of occupied spinless bands.
    """
    occ = 0.0
    count = 0
    for kx, ky in kmesh:
        evals = np.linalg.eigvalsh(h0(ps, kx, ky, mu=0.0))
        occ += float(np.sum(fermi(evals - mu, smearing)))
        count += 1
    return occ / count


def solve_mu(
    ps: ParameterSet,
    kmesh: Iterable[Tuple[float, float]],
    target_filling: float,
    smearing: float = 1e-3,
    tol: float = 1e-8,
    max_iter: int = 120,
) -> float:
    kpoints = list(kmesh)
    all_eigs = []
    for kx, ky in kpoints:
        all_eigs.extend(np.linalg.eigvalsh(h0(ps, kx, ky, mu=0.0)))
    lo = min(all_eigs) - 5.0
    hi = max(all_eigs) + 5.0
    for _ in range(max_iter):
        mid = 0.5 * (lo + hi)
        fill = filling_per_site(ps, mid, kpoints, smearing)
        if fill < target_filling:
            lo = mid
        else:
            hi = mid
        if abs(fill - target_filling) < tol:
            return mid
    return 0.5 * (lo + hi)


def pairing_orbital(
    channel: str,
    kx: float,
    ky: float,
    delta0: float,
    eta_z: float = 1.0,
) -> Array:
    delta = np.zeros((4, 4), dtype=float)
    if channel == "mirror_s_pm":
        delta[0, 2] = delta[2, 0] = delta0
        delta[1, 3] = delta[3, 1] = delta0
    elif channel == "d_x2_y2":
        form = 0.5 * (np.cos(kx) - np.cos(ky))
        np.fill_diagonal(delta, delta0 * form)
    elif channel == "orbital_selective_s":
        np.fill_diagonal(delta, [delta0, eta_z * delta0, delta0, eta_z * delta0])
    else:
        raise ValueError(f"Unknown pairing channel: {channel}")
    return delta


def band_objects(ps: ParameterSet, kx: float, ky: float, mu: float, axis: str) -> Dict[str, Array]:
    h = h0(ps, kx, ky, mu=mu)
    eps, u = np.linalg.eigh(h)
    v = velocity(ps, kx, ky, axis)
    kcurv = curvature(ps, kx, ky, axis)
    v_band = u.conj().T @ v @ u
    k_band = u.conj().T @ kcurv @ u
    v_intra = np.diag(np.diag(v_band))
    v_inter = v_band - v_intra
    return {
        "eps": eps,
        "u": u,
        "v_full": v_band,
        "v_intra": v_intra,
        "v_inter": v_inter,
        "k_band": k_band,
    }


def nambu_lift_current(v_k: Array, v_minus: Array) -> Array:
    zero = np.zeros_like(v_k)
    return np.block([[v_k, zero], [zero, v_minus.T]])


def nambu_lift_curvature(k_k: Array, k_minus: Array) -> Array:
    zero = np.zeros_like(k_k)
    return np.block([[k_k, zero], [zero, -k_minus.T]])


def bdg_band(
    ps: ParameterSet,
    kx: float,
    ky: float,
    mu: float,
    channel: str,
    delta0: float,
    eta_z: float,
) -> Tuple[Array, Dict[str, Array], Dict[str, Array]]:
    obj_k = band_objects(ps, kx, ky, mu, axis="x")
    obj_m = band_objects(ps, -kx, -ky, mu, axis="x")

    # Recompute y-axis current objects only where needed in caller.
    delta_orb = pairing_orbital(channel, kx, ky, delta0, eta_z)
    delta_band = obj_k["u"].conj().T @ delta_orb @ obj_m["u"].conj()
    h_bdg = np.block(
        [
            [np.diag(obj_k["eps"]), delta_band],
            [delta_band.conj().T, -np.diag(obj_m["eps"])],
        ]
    )
    return h_bdg, obj_k, obj_m


def kubo_paramagnetic(evals: Array, evecs: Array, ja: Array, jb: Array, tol: float = 1e-10) -> float:
    occ = (evals < 0.0).astype(float)
    ja_e = evecs.conj().T @ ja @ evecs
    jb_e = evecs.conj().T @ jb @ evecs
    acc = 0.0 + 0.0j
    n = len(evals)
    for m in range(n):
        for nidx in range(n):
            denom = evals[m] - evals[nidx]
            if abs(denom) < tol:
                continue
            acc += (occ[m] - occ[nidx]) / denom * ja_e[m, nidx] * jb_e[nidx, m]
    return float(np.real(-acc))


def diamagnetic_kernel(evals: Array, evecs: Array, k_bdg: Array) -> float:
    occ = (evals < 0.0).astype(float)
    k_e = evecs.conj().T @ k_bdg @ evecs
    return float(np.real(np.sum(occ * np.diag(k_e))))


def electron_diamagnetic_kernel(evals: Array, evecs: Array, k_band: Array) -> float:
    """Electron-sector diamagnetic kernel for a lattice BdG calculation.

    The BdG occupied-state expectation of the Nambu curvature misses the
    normal-ordering term needed for the lattice BCS stiffness. The physical
    kinetic kernel is Tr[rho_e d2h/dk2], where rho_e is the electron density
    matrix obtained from the occupied BdG eigenvectors.
    """
    occ = evals < 0.0
    n_orb = k_band.shape[0]
    electron_occ = evecs[:n_orb, occ]
    rho_e = electron_occ @ electron_occ.conj().T
    return float(np.real(np.trace(rho_e @ k_band)))


def one_k_response(
    ps: ParameterSet,
    kx: float,
    ky: float,
    mu: float,
    axis: str,
    channel: str,
    delta0: float,
    eta_z: float,
) -> Dict[str, float]:
    obj_k = band_objects(ps, kx, ky, mu, axis=axis)
    obj_m = band_objects(ps, -kx, -ky, mu, axis=axis)
    delta_orb = pairing_orbital(channel, kx, ky, delta0, eta_z)
    delta_band = obj_k["u"].conj().T @ delta_orb @ obj_m["u"].conj()
    h_bdg = np.block(
        [
            [np.diag(obj_k["eps"]), delta_band],
            [delta_band.conj().T, -np.diag(obj_m["eps"])],
        ]
    )
    evals, evecs = np.linalg.eigh(h_bdg)

    j_full = nambu_lift_current(obj_k["v_full"], obj_m["v_full"])
    j_intra = nambu_lift_current(obj_k["v_intra"], obj_m["v_intra"])
    j_inter = nambu_lift_current(obj_k["v_inter"], obj_m["v_inter"])
    k_bdg = nambu_lift_curvature(obj_k["k_band"], obj_m["k_band"])

    dia_nambu_raw = diamagnetic_kernel(evals, evecs, k_bdg)
    dia_electron = electron_diamagnetic_kernel(evals, evecs, obj_k["k_band"])
    para_full_raw = kubo_paramagnetic(evals, evecs, j_full, j_full)
    para_intra_raw = kubo_paramagnetic(evals, evecs, j_intra, j_intra)
    para_inter_raw = kubo_paramagnetic(evals, evecs, j_inter, j_inter)
    para_cross_raw = (
        kubo_paramagnetic(evals, evecs, j_intra, j_inter)
        + kubo_paramagnetic(evals, evecs, j_inter, j_intra)
    )
    return {
        "dia_nambu_raw": dia_nambu_raw,
        "dia_electron": dia_electron,
        "para_full_raw": para_full_raw,
        "para_intra_raw": para_intra_raw,
        "para_inter_raw": para_inter_raw,
        "para_cross_raw": para_cross_raw,
    }


def compute_response(
    ps: ParameterSet,
    kmesh_n: int,
    mu: float,
    channel: str,
    delta0: float,
    eta_z: float = 1.0,
) -> Dict[str, float]:
    return compute_response_on_kpoints(ps, centered_kmesh(kmesh_n), mu, channel, delta0, eta_z)


def compute_response_on_kpoints(
    ps: ParameterSet,
    kpoints: Iterable[Tuple[float, float]],
    mu: float,
    channel: str,
    delta0: float,
    eta_z: float = 1.0,
) -> Dict[str, float]:
    kpoints = list(kpoints)
    totals = {}
    for axis in ("x", "y"):
        acc = {
            "dia_nambu_raw": 0.0,
            "dia_electron": 0.0,
            "para_full_raw": 0.0,
            "para_intra_raw": 0.0,
            "para_inter_raw": 0.0,
            "para_cross_raw": 0.0,
        }
        for kx, ky in kpoints:
            vals = one_k_response(ps, kx, ky, mu, axis, channel, delta0, eta_z)
            for key, value in vals.items():
                acc[key] += value
        pref = 1.0 / len(kpoints)
        for key in acc:
            acc[key] *= pref

        dia = acc["dia_electron"]
        para_full = -0.5 * acc["para_full_raw"]
        para_intra = -0.5 * acc["para_intra_raw"]
        para_inter = -0.5 * acc["para_inter_raw"]
        para_cross = -0.5 * acc["para_cross_raw"]

        conv = dia + para_intra
        geom = para_inter
        cross = para_cross
        total = dia + para_full
        channel_sum = conv + geom + cross

        phase1_conv = acc["dia_nambu_raw"] + acc["para_intra_raw"]
        phase1_geom = acc["para_inter_raw"]
        phase1_cross = acc["para_cross_raw"]
        phase1_total = acc["dia_nambu_raw"] + acc["para_full_raw"]
        phase1_channel_sum = phase1_conv + phase1_geom + phase1_cross
        totals.update(
            {
                f"D{axis}{axis}_dia": dia,
                f"D{axis}{axis}_dia_nambu_raw": acc["dia_nambu_raw"],
                f"D{axis}{axis}_para_full_raw": acc["para_full_raw"],
                f"D{axis}{axis}_para_intra_raw": acc["para_intra_raw"],
                f"D{axis}{axis}_para_inter_raw": acc["para_inter_raw"],
                f"D{axis}{axis}_para_cross_raw": acc["para_cross_raw"],
                f"D{axis}{axis}_para_full": para_full,
                f"D{axis}{axis}_para_intra": para_intra,
                f"D{axis}{axis}_para_inter": para_inter,
                f"D{axis}{axis}_para_cross": para_cross,
                f"D{axis}{axis}_conv": conv,
                f"D{axis}{axis}_geom": geom,
                f"D{axis}{axis}_cross": cross,
                f"D{axis}{axis}_total": total,
                f"D{axis}{axis}_total_bcs_density": total,
                f"D{axis}{axis}_channel_sum": channel_sum,
                f"D{axis}{axis}_channel_sum_error": abs(total - channel_sum),
                f"D{axis}{axis}_geom_fraction": geom / total if abs(total) > 1e-12 else np.nan,
                f"D{axis}{axis}_cross_fraction": cross / total if abs(total) > 1e-12 else np.nan,
                f"D{axis}{axis}_phase1_plus_conv": phase1_conv,
                f"D{axis}{axis}_phase1_plus_geom": phase1_geom,
                f"D{axis}{axis}_phase1_plus_cross": phase1_cross,
                f"D{axis}{axis}_phase1_plus_total": phase1_total,
                f"D{axis}{axis}_phase1_plus_channel_sum": phase1_channel_sum,
                f"D{axis}{axis}_phase1_plus_channel_sum_error": abs(phase1_total - phase1_channel_sum),
                f"D{axis}{axis}_phase1_plus_geom_fraction": (
                    phase1_geom / phase1_total if abs(phase1_total) > 1e-12 else np.nan
                ),
            }
        )
    totals["qc_symmetry_error_total"] = abs(totals["Dxx_total"] - totals["Dyy_total"])
    totals["qc_symmetry_error_geom"] = abs(totals["Dxx_geom"] - totals["Dyy_geom"])
    return totals


def bdg_orbital_phase_twist(
    ps: ParameterSet,
    kx: float,
    ky: float,
    mu: float,
    axis: str,
    phase_gradient: float,
    channel: str,
    delta0: float,
    eta_z: float = 1.0,
) -> Tuple[Array, Array]:
    """BdG Hamiltonian under a uniform pair phase gradient.

    The pair momentum is `phase_gradient`. Electrons are evaluated at
    k + q/2 and their time-reversed partners at -k + q/2. The returned
    second object is the hole-sector h(-k+q/2), whose trace is the normal
    ordering constant in the paired mean-field energy.
    """
    shift = 0.5 * phase_gradient
    if axis == "x":
        h_e = h0(ps, kx + shift, ky, mu=mu)
        h_h = h0(ps, -kx + shift, -ky, mu=mu)
    elif axis == "y":
        h_e = h0(ps, kx, ky + shift, mu=mu)
        h_h = h0(ps, -kx, -ky + shift, mu=mu)
    else:
        raise ValueError(f"axis must be x or y, got {axis}")
    delta = pairing_orbital(channel, kx, ky, delta0, eta_z)
    h_bdg = np.block([[h_e, delta], [delta.conj().T, -h_h.T]])
    return h_bdg, h_h


def phase_twist_ground_energy_density(
    ps: ParameterSet,
    kpoints: Iterable[Tuple[float, float]],
    mu: float,
    axis: str,
    phase_gradient: float,
    channel: str,
    delta0: float,
    eta_z: float = 1.0,
) -> float:
    total = 0.0
    count = 0
    for kx, ky in kpoints:
        h_bdg, h_h = bdg_orbital_phase_twist(
            ps, kx, ky, mu, axis, phase_gradient, channel, delta0, eta_z
        )
        evals = np.linalg.eigvalsh(h_bdg)
        total += float(np.trace(h_h) + np.sum(evals[evals < 0.0]))
        count += 1
    return total / count


def phase_twist_stiffness(
    ps: ParameterSet,
    kpoints: Iterable[Tuple[float, float]],
    mu: float,
    axis: str,
    phase_gradient_step: float,
    channel: str,
    delta0: float,
    eta_z: float = 1.0,
) -> Dict[str, float]:
    kpoints = list(kpoints)
    e0 = phase_twist_ground_energy_density(
        ps, kpoints, mu, axis, 0.0, channel, delta0, eta_z
    )
    ep = phase_twist_ground_energy_density(
        ps, kpoints, mu, axis, phase_gradient_step, channel, delta0, eta_z
    )
    em = phase_twist_ground_energy_density(
        ps, kpoints, mu, axis, -phase_gradient_step, channel, delta0, eta_z
    )
    second = (ep + em - 2.0 * e0) / (phase_gradient_step * phase_gradient_step)
    return {
        f"D{axis}{axis}_phase_twist": second,
        f"E0_{axis}": e0,
        f"Ep_{axis}": ep,
        f"Em_{axis}": em,
        f"phase_gradient_step_{axis}": phase_gradient_step,
    }


def interlayer_z_splitting_proxy(ps: ParameterSet, kx: float, ky: float) -> float:
    if ps.hamiltonian_family == "nearest_neighbor_bilayer":
        return abs(2.0 * ps.tb.get("t_zz_interlayer", 0.0))
    if ps.hamiltonian_family == "multihop_bilayer_tableI":
        p = ps.tb
        amp = p.get("t0z_zz", 0.0) + 2.0 * p.get("t1z_zz", 0.0) * (
            np.cos(kx) + np.cos(ky)
        )
        return abs(2.0 * amp)
    raise ValueError(f"Unsupported Hamiltonian family: {ps.hamiltonian_family}")


def normal_state_diagnostics(ps: ParameterSet, kmesh_n: int, mu: float) -> Dict[str, float]:
    kpoints = centered_kmesh(kmesh_n)
    weights = []
    splittings = []
    bandwidth_vals = []
    for kx, ky in kpoints:
        h = h0(ps, kx, ky, mu=mu)
        evals, u = np.linalg.eigh(h)
        near = np.argsort(np.abs(evals))[:2]
        weights.extend([float(abs(u[1, idx]) ** 2 + abs(u[3, idx]) ** 2) for idx in near])
        bandwidth_vals.extend([float(evals[idx]) for idx in near])
        # Mirror splitting proxy from z-sector bonding/antibonding separation.
        splittings.append(interlayer_z_splitting_proxy(ps, kx, ky))
    if bandwidth_vals:
        bandwidth = max(bandwidth_vals) - min(bandwidth_vals)
    else:
        bandwidth = float("nan")
    return {
        "orbital_weight_z_near_EF": float(np.mean(weights)),
        "mirror_splitting_near_EF": float(np.mean(splittings)),
        "bandwidth_near_EF": float(bandwidth),
    }


def run_single_point(
    ps: ParameterSet,
    kmesh_n: int,
    delta0: float,
    channels: Iterable[str],
    eta_z: float,
    smearing: float,
) -> List[Dict[str, float | str]]:
    target = ps.target_filling_per_site
    if target is None and ps.target_filling_per_unit_cell is not None:
        target = ps.target_filling_per_unit_cell / 2.0
    if target is None:
        raise ValueError("No target filling is available for this parameter set.")

    kpoints = centered_kmesh(kmesh_n)
    mu = solve_mu(ps, kpoints, target, smearing=smearing)
    fill = filling_per_site(ps, mu, kpoints, smearing)
    diag = normal_state_diagnostics(ps, kmesh_n, mu)

    rows: List[Dict[str, Union[float, str]]] = []
    for channel in channels:
        response = compute_response(ps, kmesh_n, mu, channel, delta0, eta_z)
        row: Dict[str, Union[float, str]] = {
            "run_id": f"{ps.parameter_set_id}_{channel}_nk{kmesh_n}",
            "parameter_set_id": ps.parameter_set_id,
            "source_id": ps.source_id,
            "hamiltonian_family": ps.hamiltonian_family,
            "kmesh": kmesh_n,
            "pairing_channel": channel,
            "mu": mu,
            "target_filling_per_site": target,
            "actual_filling_per_site": fill,
            "Delta0": delta0,
            "eta_z": eta_z,
            "units": ps.units,
        }
        row.update(ps.tb)
        row.update(diag)
        row.update(response)
        rows.append(row)
    return rows
