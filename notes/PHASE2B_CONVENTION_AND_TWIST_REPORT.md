# Phase 2b Convention and Phase-Twist Benchmark Report

**Created:** 2026-05-12  
**Status:** pass for total-stiffness convention; current-decomposition remains diagnostic  
**Model:** `npj2026_25gpa_nn_literature_anchor`  
**Primary script:** `scripts/run_phase2b_convention.py`

## Outputs

| File | Purpose |
|---|---|
| `results/phase2b_oneband_phase_twist.csv` | One-band analytic phase-gradient benchmark. |
| `results/phase2b_convention_comparison.csv` | Bilayer phase-twist total versus Kubo-style conventions. |
| `results/phase2b_offset_phase_twist.csv` | Offset-averaged Brillouin-zone integration. |
| `results/phase2b_phase_gradient_sensitivity.csv` | Phase-gradient-step convergence. |
| `figures/phase2b_convention_and_twist_qc.png` | Summary plot for convention, offset averaging, and q-step checks. |

## Convention Fixed

Use the following convention going forward:

```text
Primary total superfluid stiffness = phase-gradient stiffness
```

It is computed by the BdG ground-state energy curvature:

```text
D_phase_twist = [E(+q) + E(-q) - 2 E(0)] / q^2
```

where the finite phase gradient is implemented as:

```text
electron sector:       h(k + q/2)
time-reversed partner: h(-k + q/2)
```

This convention is the most reliable total-stiffness benchmark for the current lattice model because it avoids ambiguity in the static Kubo order of limits.

## One-Band Benchmark

Passed.

The numerical phase-twist curvature agrees with the analytic one-band phase-gradient expression:

```text
D_known = mean_k [ 0.25 * d2xi/dkx2 * (1 - xi/E) ]
```

Best benchmark row:

| k-mesh | q | numeric `D_phase_twist` | analytic | abs error |
|---:|---:|---:|---:|---:|
| 256 | 0.0025 | 0.195755636 | 0.195755716 | 8.01e-08 |

This fixes the finite-difference phase-twist implementation.

## Bilayer Convention Comparison

For the bilayer nickelate NN model, centered meshes give:

| k-mesh | `Dxx_phase_twist` | Kubo `bcs_density` total | `phase1_plus` total | `phase1_plus` geom fraction |
|---:|---:|---:|---:|---:|
| 24 | 0.169788 | -0.807796 | 3.712972 | 0.099655 |
| 32 | 0.171328 | 0.093242 | 1.922081 | 0.192157 |
| 48 | 0.173117 | 0.110009 | 1.896912 | 0.193134 |
| 64 | 0.172864 | 0.031761 | 2.051052 | 0.178543 |

Interpretation:

- `D_phase_twist` is stable near `0.172-0.173`.
- Kubo `bcs_density` total is not stable enough to use as the primary total stiffness in this implementation.
- `phase1_plus` is numerically useful as an arXiv-style current-decomposition diagnostic, but its total is not the physical total-stiffness convention.

## Improved Brillouin-Zone Integration

Offset averaging was added with five offsets:

```text
(0.5, 0.5), (0.25, 0.25), (0.25, 0.75), (0.75, 0.25), (0.75, 0.75)
```

Offset-averaged `Dxx_phase_twist`:

| k-mesh | mean | offset std |
|---:|---:|---:|
| 24 | 0.172451 | 1.33e-03 |
| 32 | 0.172557 | 6.15e-04 |
| 48 | 0.172766 | 1.76e-04 |
| 64 | 0.172706 | 7.90e-05 |
| 96 | 0.172659 | 9.67e-06 |

This is a clean convergence result. The total phase-gradient stiffness for the baseline model is:

```text
D_phase_twist ~= 0.1727 eV-scale model units
```

for `Delta0 = 0.01 eV`, `mirror_s_pm`, and target filling `1.5`.

## Phase-Gradient-Step Sensitivity

At `nk = 64`, centered mesh:

| q | `Dxx_phase_twist` |
|---:|---:|
| 0.02000 | 0.166831 |
| 0.01000 | 0.172862 |
| 0.00500 | 0.172864 |
| 0.00250 | 0.172864 |
| 0.00125 | 0.172864 |

Recommended default:

```text
phase_gradient_step = 0.005
```

It is already in the stable finite-difference regime without pushing subtraction error too hard.

## Updated Use of Current Decomposition

Going forward:

1. Use `D_phase_twist` for total stiffness.
2. Use `phase1_plus` current decomposition as a diagnostic of band-basis conventional/geometric/interference channels.
3. Do not call `phase1_plus_geom / phase1_plus_total` the physical geometric fraction unless an additional derivation calibrates it to the phase-twist total.
4. For Phase 3 scans, report two panels:
   - `D_phase_twist` versus `t_zz_interlayer`;
   - `phase1_plus` geometric diagnostic versus `t_zz_interlayer`.

## Phase 2b Verdict

Phase 2b passes for the primary total-stiffness convention.

The project can proceed to Phase 3, with a narrower and safer target:

```text
Map how phase-twist total stiffness and band-basis geometric-current diagnostics evolve with interlayer dz2 hopping.
```

The publishable claim should remain cautious:

```text
Interlayer hybridization changes both total phase stiffness and band-basis interband-current diagnostics in a bilayer nickelate model.
```

Do not yet claim a final experimentally calibrated percentage for geometric superfluid weight.

