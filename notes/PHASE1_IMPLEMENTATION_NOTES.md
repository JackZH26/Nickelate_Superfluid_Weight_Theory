# Phase 1 Implementation Notes

**Created:** 2026-05-12  
**Status:** complete for first smoke test  
**Parameter set:** `npj2026_25gpa_nn_literature_anchor`

**Phase 2 update:** the Phase 1 numeric values were implementation smoke-test values. Phase 2 now reports both `bcs_density` and `phase1_plus` response conventions, and the stricter lattice convention is not yet k-mesh converged. Use `PHASE2_VALIDATION_REPORT.md` for current interpretation.

## Files Created

- `scripts/nickelate_sw_model.py`
- `scripts/run_single_point.py`
- `results/single_point_smoke_test.csv`

## Implemented Scope

The Phase 1 prototype implements the nearest-neighbor bilayer two-orbital Hamiltonian in the basis:

```text
(x1, z1, x2, z2)
```

where:

```text
x = Ni d_x2-y2
z = Ni d_z2 / d_3z2-r2
```

Implemented components:

- normal-state `H0(k)` for `nearest_neighbor_bilayer` parameter sets;
- analytic first derivatives `dH/dkx`, `dH/dky`;
- analytic second derivatives `d2H/dkx2`, `d2H/dky2`;
- chemical-potential solver for target filling;
- three pairing probes:
  - `mirror_s_pm`;
  - `d_x2_y2`;
  - `orbital_selective_s`;
- band-basis velocity split:
  - `v_intra`;
  - `v_inter`;
- zero-temperature BdG Kubo response;
- channel-resolved outputs:
  - `D_total`;
  - `D_conv`;
  - `D_geom`;
  - `D_cross`;
  - `D_geom / D_total`.

## Smoke-Test Result

Command:

```bash
python3 scripts/run_single_point.py --kmesh 32 --output results/single_point_smoke_test.csv
```

Key settings:

| Field | Value |
|---|---:|
| `kmesh` | `32 x 32` |
| `Delta0` | `0.01 eV` |
| target filling | `1.5 electrons/site` |
| solved `mu` | `-0.3197548 eV` |
| actual filling | `1.5000000006 electrons/site` |
| `t_zz_interlayer` | `0.666 eV` |
| `epsilon_x` | `0.506 eV` |

Summary of first outputs:

| Pairing channel | `Dxx_total` | `Dxx_geom_fraction` | channel sum error |
|---|---:|---:|---:|
| `mirror_s_pm` | `1.922081` | `0.192157` | `0.0` |
| `d_x2_y2` | `1.695489` | `0.218608` | `1.11e-15` |
| `orbital_selective_s` | `1.922081` | `0.192157` | `2.22e-16` |

Initial control checks at `nk=16`:

| Control | `Dxx_total` | `Dxx_geom_fraction` | channel sum error |
|---|---:|---:|---:|
| weak interlayer, `t_zz_interlayer = 0.2 eV` | `4.233649` | `0.129587` | `3.55e-15` |
| strong interlayer, `t_zz_interlayer = 0.85 eV` | `1.344455` | `0.240652` | `4.44e-16` |

This is encouraging but not yet a physics result. It suggests the code is sensitive to the interlayer-hybridization axis, which is exactly what Phase 2 and Phase 3 should test more carefully.

## Numerical Checks Passed

- CSV result generated successfully.
- JSON parameter file loads successfully.
- `H0(k)` and BdG matrices diagonalize without numerical failure.
- Channel closure works at floating-point precision:

```text
D_total ~= D_conv + D_geom + D_cross
```

- For the tetragonal NN anchor, `Dxx` and `Dyy` agree within numerical precision.
- Cross term is near zero for the first symmetric probes.

## Current Conventions

The Phase 1 response uses:

```text
D_total = D_dia + D_para(full, full)
D_conv  = D_dia + D_para(intra, intra)
D_geom  = D_para(inter, inter)
D_cross = D_para(intra, inter) + D_para(inter, intra)
```

The code also writes `D_dia` and `D_para_full` separately. This is important because the lattice diamagnetic convention must be validated before manuscript use.

## Known Limits

1. Only nearest-neighbor bilayer models are implemented.
2. The multihop PRB Table I model is deferred.
3. Absolute prefactors are not converted into experimental stiffness units.
4. The sign and normalization convention for the lattice diamagnetic term still needs Phase 2 sum-rule validation.
5. Gauge-randomization tests are not implemented yet.
6. k-mesh convergence has not yet been systematically checked.
7. The pairing channels are probes, not microscopic solutions of a gap equation.

## Phase 2 To-Do

1. Run k-mesh convergence for `nk = 24, 32, 48, 64, 80`.
2. Add random normal-band phase rotations to test gauge stability.
3. Add a decoupled limit test with `t_zz_interlayer = 0` and `t_xz = 0`.
4. Validate the lattice diamagnetic sign convention against a simple one-band BCS limit.
5. Produce `results/qc_convergence_table.csv`.
6. Produce `figures/qc_kmesh_convergence.png`.
