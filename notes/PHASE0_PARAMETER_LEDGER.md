# Phase 0 Parameter Ledger and Model Freeze

**Created:** 2026-05-12  
**Status:** complete for first implementation  
**Project:** bilayer nickelate superfluid-weight decomposition

**Audit note, 2026-05-13:** this is an early implementation-freeze note. The
final paragraph describes the original planned plot, but Phase 2b later fixed
the primary total-stiffness convention as `D_phase_twist`. Use Phase 2b and
Phase 3 notes for current claims.

## Outputs

- `references/parameter_ledger_v1.csv`
- `models/model_parameter_sets_v1.json`
- Local source archive additions:
  - `private_literature/npj_2026_interlayer_pairing/s41535-026-00849-9.pdf`
  - `private_literature/prb_2023_two_orbital_tb/PhysRevB.108.214522.pdf`

## Main Decision

The first computational implementation should use:

```text
npj2026_25gpa_nn_literature_anchor
```

Reason:

- it is a compact nearest-neighbor bilayer two-orbital model;
- it gives all key normal-state parameters in one place;
- it directly targets pressurized `La3Ni2O7`;
- it has the right physics for this project: dominant interlayer `d_z2` hopping and `s_pm` pairing motivation.

Key parameters:

| Parameter | Value | Unit |
|---|---:|---|
| `t_xx_nn` | `-0.515` | eV |
| `t_zz_nn` | `-0.110` | eV |
| `t_xz_nn_x` | `0.243` | eV |
| `t_xz_nn_y` | `-0.243` | eV |
| `t_zz_interlayer` | `0.666` | eV |
| `epsilon_x_minus_z` | `0.506` | eV |
| target filling | `1.5` | electrons per site |

## Secondary Anchors

### Nat. Commun. 2024 Pressure Endpoints

Use these as pressure-like controls:

| Pressure | `t_zz_interlayer` | `t_xx_nn` | `t_xz_x` | `delta_cf` |
|---:|---:|---:|---:|---:|
| `0 GPa` | `-0.603` | `-0.455` | `0.208` | `0.474` |
| `50 GPa` | `-0.719` | `-0.559` | `0.270` | `0.551` |

These endpoints show that pressure changes not only interlayer hopping but also in-plane bandwidth, interorbital hybridization, and crystal-field splitting. Therefore, Phase 3 should include both single-axis and coupled pressure-like scans.

### PRB 108 Table I Multihop Model

Use this only after the nearest-neighbor implementation passes validation.

It provides a richer table with:

- onsite `x` and `z` energies;
- first, second, and third intralayer hoppings;
- same-cell and neighbor interlayer hoppings;
- nonzero interorbital terms with sign conventions.

This is the best cross-check for whether the NN model misses remote-band or multihop contributions to `D_s,geom`.

## Exchange-Only Context

The following sources remain useful but should not define the first normal-state Hamiltonian:

| Source | Use |
|---|---|
| PRL 132, 146002 | Converts DFT hopping estimates into `J_perp/J_parallel ~ 1.75`; useful for mechanism interpretation. |
| npj Quantum Materials 2024 t-J RMFT | Supports `J_perp = 2 J_parallel = 0.18 eV`; useful for pairing-channel motivation. |
| PRL 132, 036502 | Tensor-network bilayer t-J context; useful for interlayer pairing but not a two-orbital BdG Hamiltonian. |
| CPL 2026 thin-film superexchange | Gives film-like `J_perp/J_parallel ~ 1.25-1.34`; useful for a thin-film comparison band. |

## Phase 0 Gaps

1. The exact sign convention for `t_xz` and interlayer `t_zz` must be implemented source-by-source.
2. The chemical potential must be solved numerically to match target filling; do not hard-code `mu`.
3. The pairing matrix is not uniquely determined by the normal-state TB model. First-pass pairings remain probes: `mirror_s_pm`, `d_x2_y2`, and orbital-selective `s`.
4. The 2024 npj t-J paper points to Supplementary Note 1 for hopping parameters, but the first implementation does not need it because the 2026 compact model and PRB Table I already provide usable TB anchors.
5. The first manuscript claim should be about superfluid-weight decomposition in a model, not about predicting experimental `T_c`.

## Phase 1 Starting Point

Implement the following sequence:

1. `H0(k)` for `npj2026_25gpa_nn_literature_anchor`.
2. Analytic velocities and second derivatives for the NN Hamiltonian.
3. Chemical-potential solver for target filling `1.5`.
4. BdG builder for `mirror_s_pm`, `d_x2_y2`, and orbital-selective `s`.
5. Full-current and intra/inter-current Kubo response.
6. QC checks:
   - channel sum;
   - `Dxx` versus `Dyy`;
   - k-mesh convergence;
   - weak-interlayer control.

## Phase 0 Conclusion

The project was ready for Phase 1. The originally planned first plot was:

```text
D_s,total, D_s,conv, D_s,geom, D_s,cross, and geom_fraction versus t_zz_interlayer
```

using the `npj2026_25gpa_nn_literature_anchor` model and the weak/strong interlayer controls.
After Phase 2b, any current version of this figure must use `D_phase_twist` as
the primary total stiffness and treat `phase1_plus` channel quantities as
diagnostic.
