# Research Plan: Band-Basis Superfluid-Weight Decomposition for Bilayer Nickelates

**Created:** 2026-05-12  
**Project status:** active lightweight theory direction  
**Main method source:** arXiv:2604.05994  
**Target model:** bilayer two-orbital tight-binding model for RP nickelates

## 1. New Research Direction

The five-axis empirical paper is paused. This new project asks a smaller and cleaner theory question:

> Can the high-`T_c` relevance of interlayer `d_z2` hybridization in bilayer nickelates be reformulated as a band-geometric superfluid-stiffness problem?

The planned contribution is not another `T_c` regression. It is a model calculation that separates superfluid weight into conventional band-velocity and geometric interband-coherence contributions in a nickelate-specific bilayer model.

## 2. Candidate Claim

A publishable result would look like one of the following:

1. **Positive mechanism result:** `D_s,geom / D_s,total` is sizable and increases in the interlayer-hybridization window associated with bilayer nickelate superconductivity.
2. **Negative but useful result:** `D_s,geom` is small across realistic parameters, implying that interlayer coupling matters mainly through exchange/pairing and band reconstruction rather than geometric stiffness.
3. **Pairing-diagnostic result:** the geometric fraction is strongly pairing-channel dependent, giving a theoretical diagnostic for `s_pm`, `d`, or orbital-selective pairing scenarios.

## 3. Central Hypotheses

| ID | Hypothesis | Test |
|---|---|---|
| H1 | Increasing `t_perp_z` enhances interband coherence and can raise `D_s,geom / D_s,total`. | Scan `t_perp_z` at fixed filling and gap. |
| H2 | A projected near-Fermi model underestimates geometric contribution relative to the full two-orbital bilayer model. | Compare retained-band windows against the full four-band normal model. |
| H3 | Symmetric `s_pm`-like pairing has a small cross term, making the decomposition clean. | Compare `D_s,cross` across `s_pm`, `d`, and orbital-selective `s`. |
| H4 | `d_z2` orbital weight near the Fermi level correlates with geometric fraction. | Track orbital weight, mirror splitting, quantum metric, and `D_s,geom`. |

## 4. Scope

### Included

- `La3Ni2O7`-like RP bilayer electronic structure.
- Literature-anchored two-orbital model with `d_x2-y2` and `d_z2` orbitals.
- Effective interlayer `d_z2-d_z2` hopping as the main control variable.
- Mean-field pairing matrices used as theory probes, not as claimed microscopic proof.
- Zero-temperature superfluid-weight decomposition.
- Robustness scans across filling, gap size, and parameter set.

### Excluded From First Pass

- QE/EPW or DFT re-computation.
- Phonons and electron-phonon coupling.
- Direct prediction of experimental `T_c`.
- Strong-correlation vertex corrections beyond mean-field BdG.
- Full material-specific structural fitting for every 2025-2026 nickelate claim.

## 5. Model Strategy

Start from a four-band normal-state Hamiltonian per spin:

```text
basis = (layer 1, d_x2-y2), (layer 1, d_z2),
        (layer 2, d_x2-y2), (layer 2, d_z2)
```

The minimal controls are:

| Symbol | Role | Physical proxy |
|---|---|---|
| `t_perp_z` | interlayer `d_z2` hopping | pressure, apical oxygen, bilayer coherence |
| `delta_cf` | `d_z2 - d_x2-y2` crystal-field splitting | rare-earth chemistry, strain |
| `t_x`, `t_z` | in-plane bandwidths | strain and bandwidth tuning |
| `t_xz` | in-plane orbital hybridization | orbital mixing |
| `mu` | filling | carrier density / oxygen tuning |
| `Delta0` | gap amplitude | pairing-strength probe |

The first implementation should use dimensionless units with `t_x = 1`, then map representative points to literature values from `references/LITERATURE_AND_PARAMETER_SOURCES.md`.

## 6. Method Transfer From arXiv:2604.05994

At each k point:

1. Diagonalize the normal Hamiltonian:

```text
H(k) = U(k) epsilon(k) U^\dagger(k)
```

2. Construct the band-basis velocity:

```text
v_mu^band = U^\dagger(k) [dH(k)/dk_mu] U(k)
```

3. Split current channels:

```text
v_mu^intra = diagonal part of v_mu^band
v_mu^inter = off-diagonal part of v_mu^band
```

4. Build BdG current operators from `v_mu^intra` and `v_mu^inter`.

5. Compute the Kubo superfluid-weight response and report:

```text
D_s,total
D_s,conv
D_s,geom
D_s,cross
geom_fraction = D_s,geom / D_s,total
```

Important difference from arXiv:2604.05994:

- The source paper uses a continuum model where the diamagnetic term vanishes.
- A lattice tight-binding nickelate model has a nonzero diamagnetic term.
- Therefore the nickelate implementation must report the exact total response and keep the diamagnetic contribution visible in the output table.

Working convention for the first pass:

```text
D_s,total = D_dia + D_para(full current)
D_s,conv  = D_dia + D_para(intra, intra)
D_s,geom  = D_para(inter, inter)
D_s,cross = D_para(intra, inter) + D_para(inter, intra)
```

This convention must be checked with sum rules and k-mesh convergence before any manuscript claim.

## 7. Phase Plan

### Phase 0: Parameter Ledger and Model Freeze

**Goal:** define the exact parameter sets and assumptions.

Subtasks:

- Extract the two-orbital Hamiltonian terms used in the most relevant bilayer nickelate theory papers.
- Separate peer-reviewed parameter anchors from preprint/context-only values.
- Define baseline, weak-interlayer, and strong-interlayer parameter sets.
- Decide whether the first version uses mirror-even/odd basis only for diagnostics or for computation.

Key outputs:

- `references/parameter_ledger_v1.csv`
- `models/model_parameter_sets_v1.json`
- `notes/PHASE0_PARAMETER_LEDGER.md`

### Phase 1: Minimal Implementation

**Goal:** compute `D_s,total`, `D_s,conv`, `D_s,geom`, and `D_s,cross` for one parameter set.

Subtasks:

- Implement `H(k)`, analytic or finite-difference derivatives, and second derivatives.
- Implement normal-band diagonalization and intra/inter velocity split.
- Implement BdG Hamiltonian for three pairing probes.
- Implement zero-temperature Kubo response.
- Save per-run metadata and outputs.

Key outputs:

- `scripts/nickelate_sw_model.py`
- `scripts/run_single_point.py`
- `results/single_point_smoke_test.csv`
- `notes/PHASE1_IMPLEMENTATION_NOTES.md`

### Phase 2: Validation and Numerical QC

**Goal:** prove the decomposition is numerically stable before interpretation.

Subtasks:

- Check that channel sums reproduce the full-current result.
- Test k-mesh convergence, e.g. `40x40`, `60x60`, `80x80`, `120x120`.
- Test gauge stability by random phase rotations of normal eigenvectors.
- Verify that the geometric channel becomes small in a decoupled one-band limit.
- Verify symmetry: `D_xx = D_yy` for tetragonal parameter sets.

Key outputs:

- `results/qc_convergence_table.csv`
- `figures/qc_kmesh_convergence.png`
- `notes/PHASE2_VALIDATION_REPORT.md`

### Phase 3: Nickelate Parameter Scans

**Goal:** identify whether geometric superfluid weight has a nontrivial nickelate-specific trend.

Subtasks:

- Scan `t_perp_z` at fixed `mu`, `Delta0`, and `delta_cf`.
- Scan `(mu, t_perp_z)` heat maps.
- Scan `(delta_cf, t_perp_z)` heat maps.
- Compare `s_pm`, `d`, and orbital-selective `s`.
- Compare full four-band calculation with reduced retained-band windows.

Key outputs:

- `results/scan_tperp_v1.csv`
- `results/scan_mu_tperp_v1.csv`
- `results/scan_delta_tperp_v1.csv`
- `figures/geom_fraction_vs_tperp.png`
- `figures/geom_fraction_mu_tperp_heatmap.png`
- `figures/pairing_channel_comparison.png`

### Phase 4: Interpretation and Draft Skeleton

**Goal:** decide if the direction supports a standalone short paper.

Subtasks:

- Overlay literature parameter bands from the Jperp/theory-mining table.
- Compare high-pressure and thin-film-inspired parameter regimes.
- Write a result narrative that avoids overclaiming `T_c`.
- Draft a short manuscript outline and figure plan.

Key outputs:

- `notes/PHASE4_INTERPRETATION.md`
- `drafts/Zhou_Band_Geometric_Superfluid_Weight_In_Bilayer_Nickelates_2026_outline.md`
- `figures/figure_panel_plan.md`

### Phase 5: Optional Robustness

**Goal:** only proceed if Phase 3 gives an interpretable signal.

Possible subtasks:

- finite-temperature kernel near a BKT-style stiffness scale;
- mild disorder/broadening sensitivity;
- orbital-dependent gap amplitude;
- comparison with experimental ARPES `d_z2` participation claims.

Key outputs:

- `results/robustness_v1.csv`
- `notes/PHASE5_ROBUSTNESS.md`

## 8. Figure Plan

| Figure | Content | Purpose |
|---|---|---|
| Fig. 1 | Bilayer two-orbital model schematic and current decomposition workflow | Establish method and physical controls. |
| Fig. 2 | `D_s,total`, `D_s,conv`, `D_s,geom` vs `t_perp_z` | Main mechanism test. |
| Fig. 3 | `geom_fraction(mu, t_perp_z)` heat map | Show filling dependence. |
| Fig. 4 | Pairing-channel comparison | Test whether result is symmetry-specific. |
| Fig. 5 | Literature parameter bands overlaid on scan | Connect model result to nickelate papers without claiming direct `T_c` prediction. |

## 9. Decision Gates

Proceed toward a short paper if at least one condition is met:

- `D_s,geom / D_s,total` is consistently above `15-20%` in realistic bilayer regimes.
- `geom_fraction` changes sharply with `t_perp_z`, `delta_cf`, or filling in a way that matches the interlayer-coherence narrative.
- full-model versus retained-band calculations show a strong remote-band/interband contribution.
- pairing-channel comparison gives a clear diagnostic difference.

Pause or downgrade to internal note if:

- the geometric term is numerically unstable after validation;
- all realistic parameter sets give trivial or near-zero geometric contribution;
- conclusions depend entirely on one poorly constrained parameter set.

## 10. Expected Manuscript Positioning

This project should be positioned as:

> a controlled tight-binding/BdG theory study motivated by bilayer nickelate interlayer hybridization, not a first-principles calculation and not a direct `T_c` prediction.

The cleanest manuscript type is a short theory paper or computational note.

