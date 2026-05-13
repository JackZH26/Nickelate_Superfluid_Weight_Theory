# Phase PRB-1 Multihop Implementation Report

**Created:** 2026-05-13  
**Status:** complete for first validation pass  
**Source:** PRB 108, 214522, Table I  
**Main files:**

- `models/PRB2023_MULTIHOP_CONVENTION.md`
- `scripts/nickelate_sw_model.py`
- `scripts/run_prb2023_multihop_checks.py`
- `results/prb2023_multihop_validation.csv`

## What Was Implemented

The code now supports the PRB 2023 Table I Hamiltonian family:

```text
multihop_bilayer_tableI
```

The implemented Hamiltonian includes:

- absolute onsite energies `onsite_x` and `onsite_z`;
- first-, second-, and third-neighbor intralayer `xx` and `zz` hopping;
- first- and third-neighbor intralayer `xz` hopping with the Table I `+-`
  sign convention;
- same-cell and first-neighbor interlayer `xx` and `zz` hopping;
- first-neighbor interlayer `xz` hopping with the same `+-` convention;
- analytic velocities and curvatures for phase-stiffness and Kubo diagnostics.

The core model functions now dispatch by `hamiltonian_family`, so existing
nearest-neighbor scans remain supported.

## Validation Results

Command:

```bash
python3 scripts/run_prb2023_multihop_checks.py
```

Output:

```text
results/prb2023_multihop_validation.csv
```

Summary:

| check | value | tolerance | status |
|---|---:|---:|---|
| Hermiticity | `0.0` | `1e-12` | pass |
| `E(k)` versus `E(-k)` | `0.0` | `1e-12` | pass |
| velocity finite-difference error | `1.55e-9` | `1e-8` | pass |
| curvature finite-difference error | `5.50e-7` | `1e-6` | pass |
| `xz` gauge-flip matrix check | `0.0` | `1e-12` | pass |
| `xz` gauge-flip spectrum check | `0.0` | `1e-12` | pass |
| nearest-neighbor reduction check | `1.78e-15` | `1e-12` | pass |
| filling error at `nk=24` | `-2.87e-9` | `1e-7` | pass |
| `Dxx_phase_twist`, `nk=24` | `0.187479` | finite | pass |
| `Dyy_phase_twist`, `nk=24` | `0.187479` | finite | pass |
| phase-twist x-y difference | `0.0` | `1e-8` | pass |

The solved chemical potential in this first validation run is:

```text
mu = 10.1266840319 eV
```

for target filling:

```text
1.5 electrons per Ni site
```

## Scientific Meaning

This phase establishes that the multihop Hamiltonian can be used as a genuine
cross-check of the nearest-neighbor Phase 3 result. It does not yet test the
pressure-like mechanism. That comes next in Phase PRB-2.

The most important completed gate is the nearest-neighbor reduction check. It
shows that the new Fourier convention is compatible with the existing code path
when remote hoppings are removed. This reduces the risk that any later
difference between NN and multihop scans is merely a coding-convention artifact.

## Remaining Risks

1. PRB 2023 Table I is a single structural fit, not a pressure-endpoint pair.
2. The current validation uses `nk=24` for the phase-twist smoke test; denser
   `nk` and offset averaging belong to Phase PRB-3.
3. The current implementation does not include a self-consistent pairing
   calculation.
4. The `d_x2_y2` pairing channel remains outside the main claim until a
   dedicated convention check is completed.

## Next Step

Proceed to Phase PRB-2:

```text
Multihop sensitivity cross-check around the PRB 2023 Table I anchor.
```

The immediate scientific question is whether local sensitivities around the
multihop anchor preserve the Phase 3 sign/ranking logic:

- in-plane `t_xx` positive and large;
- `x-z` hybridization positive or mechanistically important;
- interlayer `t0z_zz` conditional rather than universally dominant.
