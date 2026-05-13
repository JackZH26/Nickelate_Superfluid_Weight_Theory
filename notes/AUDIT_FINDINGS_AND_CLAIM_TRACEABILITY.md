# Audit Findings and Claim Traceability

**Created:** 2026-05-13  
**Audited commit baseline:** `da928fa` plus audit-document updates  
**Primary convention:** `D_phase_twist`

## Executive Finding

The central Phase 3 conclusion survives the audit:

> In the current literature-anchored nearest-neighbor bilayer nickelate model,
> pressure-like stiffness gain is mainly an in-plane kinetic and `x-z`
> hybridization effect. Isolated interlayer `d_z2` hopping is filling-sensitive
> and is not the dominant positive mechanism.

This conclusion is suitable for a manuscript outline only if it is stated as a
model result, not as a direct prediction of experimental `T_c`.

## A. Repository and Provenance Status

Passed checks:

- `git ls-files` reports 79 tracked files.
- No tracked `.pdf`, `.tar`, `.docx`, `.pptx`, or `.xlsx` files were found.
- `private_literature/` is ignored and remains local working material.
- Python scripts compile with `python3 -m py_compile scripts/*.py`.
- `models/model_parameter_sets_v1.json` validates as JSON.
- Migrated parent-project path references were corrected or marked as legacy.

External source spot-checks:

- Method source: https://arxiv.org/abs/2604.05994
- npj Quantum Materials 2026 parameter anchor:
  https://www.nature.com/articles/s41535-026-00849-9
- Nature Communications 2024 pressure endpoint source:
  https://www.nature.com/articles/s41467-024-46622-z
- PRB 2023 multihop source:
  https://doi.org/10.1103/PhysRevB.108.214522

Open issue:

- The PRB 2023 Table I multihop model is in the ledger and JSON but has not
  been implemented in the active Phase 3 calculations. It cannot support any
  current numerical trend claim.

## B. Numerical Convention Status

Phase 2b was rerun during this audit.

Key results:

| Check | Result | Status |
|---|---:|---|
| one-band best relative error | `4.09e-7` | pass |
| one-band best absolute error | `8.01e-8` | pass |
| `q=0.0025` vs `q=0.00125` bilayer change | `1.18e-7` | pass |
| offset `nk=96` mean `D_phase_twist` | `0.1726588825` | reference |
| offset `nk=96` x-std | `9.67e-6` | pass |
| offset `nk=96` max x-y difference | `3.55e-10` | pass |

Interpretation:

- `D_phase_twist` is the only audited primary total-stiffness convention.
- `phase1_plus` is useful for mechanism diagnostics but must not be marketed as
  a calibrated geometric fraction of the phase-twist stiffness.

## C. Claim Traceability Matrix

| Candidate claim | Evidence | Strength | Required caveat |
|---|---|---|---|
| Coupled pressure-like evolution increases `D_phase_twist` from 0 to 50 GPa. | `results/scan_pressure_path_v1.csv`; `figures/phase3_pressure_path_v1.png` | strong | Linear interpolation of literature TB endpoints; not a direct pressure experiment. |
| The endpoint gain is dominated by `t_xx_only`, with `t_xz_only` secondary. | `results/scan_phase3_parameter_attribution_endpoint_refine_v1.csv`; `figures/phase3_parameter_attribution_v1.png` | strong | Single-axis attribution, not a unique additive decomposition. |
| Isolated `t_zz_interlayer` is negative near filling 1.50. | `results/scan_phase3_parameter_attribution_endpoint_refine_v1.csv` | strong | Uses absolute-value layer-gauge policy for endpoint comparison. |
| The `t_zz_interlayer` sign changes with filling. | `results/scan_phase3_filling_dependence_refine_v1.csv`; `figures/phase3_filling_dependence_v1.png` | strong | Filling is a model control variable, not a directly assigned oxygen stoichiometry. |
| Increasing `eta_z` does not make interlayer hopping dominant. | `results/scan_phase3_eta_z_refine_v1.csv`; `figures/phase3_eta_z_scan_v1.png` | moderate to strong | Applies to the orbital-selective `s` probe and scanned `eta_z` range. |
| Crystal-field `epsilon_x` shifts the interlayer response but does not make it dominant. | `results/scan_phase3_epsilon_tperp_heatmap_refine_v1.csv`; `figures/phase3_epsilon_tperp_heatmap_v1.png` | moderate | Heat map is a reduced grid, not a full material chemistry calculation. |
| Nickelate pressure response is controlled by in-plane kinetic energy rather than interlayer pairing. | synthesis of Phase 3c-3f | moderate | Must be phrased as stiffness in this model, not full superconducting mechanism. |
| This model predicts experimental `T_c`. | none | prohibited | Do not use. |
| `phase1_plus_geom / phase1_plus_total` is the physical geometric fraction. | none after Phase 2b | prohibited | Only diagnostic unless recalibrated. |

## D. Key Refined Numerical Anchors

Phase 3c endpoint attribution at filling `1.50`:

| group | endpoint delta | share of full gain |
|---|---:|---:|
| `tperp_only` | `-0.004824` | `-0.094` |
| `t_xx_only` | `0.031298` | `0.607` |
| `t_xz_only` | `0.020255` | `0.393` |
| `all_coupled` | `0.051587` | `1.000` |

Phase 3d refined filling dependence:

| filling | `tperp_only` share | `t_xx_only` share | `t_xz_only` share |
|---:|---:|---:|---:|
| `1.35` | `-0.196` | `0.697` | `0.471` |
| `1.50` | `-0.094` | `0.607` | `0.393` |
| `1.65` | `0.064` | `0.657` | `0.201` |

Phase 3f refined `eta_z` ranges:

| filling | group | share range |
|---:|---|---:|
| `1.35` | `tperp_only` | `-0.199` to `-0.196` |
| `1.35` | `t_xx_only` | `0.695` to `0.700` |
| `1.50` | `tperp_only` | `-0.096` to `-0.090` |
| `1.50` | `t_xx_only` | `0.605` to `0.613` |
| `1.65` | `tperp_only` | `0.060` to `0.065` |
| `1.65` | `t_xx_only` | `0.654` to `0.658` |

Filling accuracy:

- max deviation across refined Phase 3 tables: below `8e-9`;
- max deviation in `scan_tperp_v1.csv`: below `1e-8`.

## E. Figure Audit

Candidate figures found:

- `figures/phase2b_convention_and_twist_qc.png`
- `figures/phase3_tperp_scan_v1.png`
- `figures/phase3_pressure_path_v1.png`
- `figures/phase3_parameter_attribution_v1.png`
- `figures/phase3_filling_dependence_v1.png`
- `figures/phase3_epsilon_tperp_heatmap_v1.png`
- `figures/phase3_eta_z_scan_v1.png`

Legacy/support figures:

- `figures/geom_fraction_vs_tperp.png`
- `figures/qc_kmesh_convergence.png`

Figure-use rule:

- use Phase 3 figures only after checking axis labels;
- do not use `geom_fraction_vs_tperp.png` as a manuscript result unless it is
  relabeled as a diagnostic historical figure.

## F. Residual Risks

1. The nearest-neighbor model may miss multihop and remote-band effects.
2. The layer-gauge absolute-value treatment of `t_zz_interlayer` is documented
   but should be explained carefully in Methods.
3. Single-axis attribution is path dependent and non-additive.
4. Pairing channels are probes, not self-consistent solutions.
5. Normal-state near-EF orbital-weight diagnostics are useful but heuristic.
6. No experimental `T_c`, resistivity, Meissner, oxygen, strain, or substrate
   data are fitted in this subproject.

## G. Manuscript Readiness Decision

Ready for a manuscript framework with the following working title direction:

```text
Pressure-like superfluid stiffness in bilayer nickelates is a multi-axis
tight-binding effect, not a monotonic interlayer-hopping effect.
```

Not ready for:

- a quantitative `T_c` prediction paper;
- a first-principles materials-design paper;
- a paper centered on a calibrated geometric-fraction claim.
