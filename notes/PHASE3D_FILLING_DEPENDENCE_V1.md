# Phase 3d Filling-Dependent Attribution Scan

**Created:** 2026-05-12  
**Status:** first pass plus three-filling refined check complete  
**Primary convention:** total stiffness is the phase-gradient energy curvature, `D_phase_twist`  
**Primary channel:** `mirror_s_pm`  

## Question

Phase 3c showed that, at target filling `1.50`, pressure-like stiffness gain is
dominated by in-plane `|t_xx|` and assisted by `|t_xz|`, while `t_zz_interlayer`
is a weak negative contribution.  Phase 3d tests whether this attribution
ranking survives when the target filling is changed.

## Scan Design

For each target filling, the scan compares the 0 GPa endpoint with the 50 GPa
endpoint for four parameter groups:

| group | moved parameters |
|---|---|
| `tperp_only` | `t_zz_interlayer` |
| `t_xx_only` | `t_xx_nn_x`, `t_xx_nn_y` |
| `t_xz_only` | `t_xz_nn_x`, `t_xz_nn_y` |
| `all_coupled` | all pressure-like tight-binding changes together |

Main scan:

| Setting | Value |
|---|---|
| `kmesh` | `32 x 32` |
| offset mode | `three` offsets |
| target fillings | `1.35`, `1.40`, `1.45`, `1.50`, `1.55`, `1.60`, `1.65` |
| `lambda` nodes | `0`, `1` |
| `phase_gradient_step` | `0.005` |
| `Delta0` | `0.01 eV` |

Refined check:

| Setting | Value |
|---|---|
| `kmesh` | `48 x 48` |
| offset mode | `five` offsets |
| target fillings | `1.35`, `1.50`, `1.65` |

## Outputs

| File | Purpose |
|---|---|
| `scripts/run_phase3_filling_dependence.py` | Filling-dependent attribution scan runner. |
| `scripts/plot_phase3_filling_dependence.py` | Filling-dependence plotting script. |
| `results/scan_phase3_filling_dependence_v1.csv` | Main filling scan. |
| `results/scan_phase3_filling_dependence_refine_v1.csv` | Three-filling refined check. |
| `figures/phase3_filling_dependence_v1.png` | Main Phase 3d figure. |

## Main Result

The attribution ranking is mostly stable across target filling `1.35` to
`1.65`:

```text
all_coupled > t_xx_only > t_xz_only
```

`tperp_only` is filling-sensitive.  It is negative at lower filling, nearly
zero near `1.55`, and weakly positive at `1.60-1.65`.  Even where it turns
positive, it remains much smaller than `t_xx_only`.

Main `nk=32` endpoint gains:

| filling | `tperp_only` delta | `t_xx_only` delta | `t_xz_only` delta | `all_coupled` delta |
|---:|---:|---:|---:|---:|
| `1.35` | `-0.010309` | `0.033720` | `0.022656` | `0.049584` |
| `1.40` | `-0.010776` | `0.033829` | `0.023797` | `0.052678` |
| `1.45` | `-0.008910` | `0.033304` | `0.022396` | `0.053042` |
| `1.50` | `-0.004913` | `0.031861` | `0.019522` | `0.051002` |
| `1.55` | `-0.000148` | `0.031617` | `0.018673` | `0.050110` |
| `1.60` | `0.003139` | `0.028938` | `0.014509` | `0.047261` |
| `1.65` | `0.002190` | `0.026670` | `0.008456` | `0.040651` |

Shares of all-coupled endpoint gain:

| filling | `tperp_only` share | `t_xx_only` share | `t_xz_only` share |
|---:|---:|---:|---:|
| `1.35` | `-0.208` | `0.680` | `0.457` |
| `1.40` | `-0.205` | `0.642` | `0.452` |
| `1.45` | `-0.168` | `0.628` | `0.422` |
| `1.50` | `-0.096` | `0.625` | `0.383` |
| `1.55` | `-0.003` | `0.631` | `0.373` |
| `1.60` | `0.066` | `0.612` | `0.307` |
| `1.65` | `0.054` | `0.656` | `0.208` |

## Refined Check

The `nk=48`, five-offset check at three representative fillings confirms the
same ordering:

| filling | `tperp_only` share | `t_xx_only` share | `t_xz_only` share | `all_coupled` delta |
|---:|---:|---:|---:|---:|
| `1.35` | `-0.196` | `0.697` | `0.471` | `0.049589` |
| `1.50` | `-0.094` | `0.607` | `0.393` | `0.051587` |
| `1.65` | `0.064` | `0.657` | `0.201` | `0.040590` |

This supports the robustness of the Phase 3c conclusion.

## Interpretation

The filling scan refines the mechanism:

1. The main pressure-like stiffness gain is not an accident of the baseline
   filling `1.50`.
2. `|t_xx|` remains the dominant single positive contribution across the
   scanned filling window.
3. `|t_xz|` remains positive, but its relative contribution decreases as
   filling increases above `1.50`.
4. `t_zz_interlayer` changes sign with filling: it is harmful at lower filling,
   nearly neutral near `1.55`, and weakly helpful above `1.60`.
5. The full coupled pressure path remains positive at every scanned filling.

The most useful manuscript-level statement is:

```text
The sign of the interlayer-hopping contribution is filling dependent, but the
dominant pressure-path gain remains controlled by in-plane kinetic energy over
the entire scanned filling window.
```

This makes the conclusion more nuanced and harder to dismiss: interlayer
hybridization is not universally harmful, but it is not the primary source of
the pressure-like stiffness enhancement in the realistic parameter path.

## Scientific Implication

Phase 3d turns the Phase 3c result from a single-filling observation into a
filling-robust trend.  The lightweight theory paper can now argue that the
pressure response is a multi-axis balance with a stable dominant term:

```text
dominant positive axis: in-plane dx2-y2 bandwidth
secondary positive axis: x-z hybridization
filling-sensitive axis: interlayer dz2 splitting
```

This suggests a concrete bridge back to materials design:

- pressure or strain routes that enhance in-plane kinetic stiffness while
  preserving useful near-Fermi `d_z2` weight should be more favorable;
- merely increasing bilayer splitting is not a sufficient design principle;
- filling or oxygen control can move the system across the point where
  interlayer hopping changes from harmful to weakly helpful.

## Remaining Work

1. Add a two-dimensional `epsilon_x`/`tperp` heat map to connect crystal-field
   tuning with the interlayer sign change.
2. Add an orbital-selective gap scan over `eta_z`.
3. Revisit the `d_x2_y2` pairing channel only after a denser endpoint QC.
4. Begin Phase 4 interpretation and manuscript figure planning if the next
   heat map supports the same balance picture.
