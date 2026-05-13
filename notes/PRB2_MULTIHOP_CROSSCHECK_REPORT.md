# Phase PRB-2 Multihop Sensitivity Cross-Check

**Created:** 2026-05-13  
**Status:** first local-sensitivity pass complete  
**Hamiltonian:** PRB 2023 Table I multihop bilayer two-orbital model  
**Primary convention:** `D_phase_twist`

## Question

Phase PRB-2 tests whether the core nearest-neighbor conclusion survives a
richer PRB 2023 Table I Hamiltonian:

```text
Is the pressure-like stiffness mechanism mainly in-plane/hybridization-driven,
with interlayer dz2 hopping conditional rather than monotonically dominant?
```

The PRB 2023 Table I model is a single DFT-fit Hamiltonian, not a pressure
endpoint pair. Therefore this phase uses local parameter sensitivity around
the multihop anchor, not a second pressure path.

## Outputs

| File | Purpose |
|---|---|
| `scripts/run_prb2023_multihop_sensitivity.py` | Main local-sensitivity runner. |
| `scripts/plot_prb2023_multihop_sensitivity.py` | Figure generator. |
| `results/prb2023_multihop_sensitivity_v1.csv` | Main `nk=24`, three-offset scan. |
| `results/prb2023_multihop_sensitivity_refine_1p50_v1.csv` | `nk=32`, five-offset filling-1.50 slope check. |
| `figures/prb2023_multihop_sensitivity_v1.png` | Phase PRB-2 figure. |

## Scan Design

Each parameter group is perturbed symmetrically around the PRB 2023 anchor:

```text
fraction = -0.10, -0.05, 0.00, +0.05, +0.10
```

For hopping groups, positive fraction means multiplying the selected hopping
amplitudes by `1 + fraction`, so negative hoppings become larger in magnitude
when fraction is positive.

For the crystal-field group, the onsite average is preserved and
`onsite_x - onsite_z` is scaled by `1 + fraction`.

The central slope is:

```text
[D(+0.05) - D(-0.05)] / 0.10
```

It should be read as a local sensitivity, not as an additive decomposition.

Main scan:

| Setting | Value |
|---|---|
| `kmesh` | `24 x 24` |
| offset mode | three offsets |
| fillings | `1.35`, `1.50`, `1.65` |
| pairing channel | `mirror_s_pm` |
| `Delta0` | `0.01 eV` |
| phase-gradient step | `0.005` |

Refined check:

| Setting | Value |
|---|---|
| `kmesh` | `32 x 32` |
| offset mode | five offsets |
| filling | `1.50` |
| fractions | `-0.05`, `0`, `+0.05` |

## Main Result

The PRB 2023 multihop cross-check supports the nearest-neighbor mechanism.

Main `nk=24`, three-offset central slopes:

| filling | `t1_xx` | `t1_xz` | `t1_zz` | remote | crystal field | `t0z_zz` |
|---:|---:|---:|---:|---:|---:|---:|
| `1.35` | `+0.160959` | `+0.073532` | `+0.048012` | `+0.027647` | `-0.018273` | `-0.064333` |
| `1.50` | `+0.167658` | `+0.079723` | `+0.065496` | `+0.008520` | `-0.037753` | `-0.088316` |
| `1.65` | `+0.091990` | `+0.058181` | `+0.008444` | `+0.043490` | `-0.001706` | `+0.002896` |

Refined `nk=32`, five-offset check at filling `1.50`:

| group | central slope | normalized slope |
|---|---:|---:|
| `t1_xx` | `+0.141909` | `+0.735` |
| `t1_xz` | `+0.071237` | `+0.369` |
| `t1_zz` | `+0.049105` | `+0.254` |
| remote | `+0.025120` | `+0.130` |
| crystal field | `-0.020662` | `-0.107` |
| `t0z_zz` | `-0.061038` | `-0.316` |

The refined check preserves the important sign and ranking structure:

```text
t1_xx is the largest positive axis.
t1_xz is the second positive axis.
t0z_zz is negative at filling 1.50.
```

## Interpretation

The multihop result materially strengthens the PRB case:

1. The dominant positive stiffness sensitivity remains the in-plane
   `d_x2-y2` hopping axis.
2. The `x-z` hybridization axis remains positive and substantial.
3. The same-cell interlayer `d_z2` hopping axis is negative at fillings
   `1.35` and `1.50`, and only turns into a tiny positive sensitivity at
   `1.65`.
4. Remote/subleading hoppings do not destroy the mechanism; at high filling
   they become more important but still do not make `t0z_zz` dominant.
5. Crystal-field scaling is weakly negative or nearly neutral in this local
   PRB 2023 anchor test.

The key PRB-facing sentence can now be strengthened:

```text
The conclusion that interlayer dz2 hopping is not the dominant positive
phase-stiffness axis survives a PRB 2023 Table I multihop Hamiltonian
cross-check.
```

## Relation To Phase 3

Phase 3 used a nearest-neighbor pressure-endpoint path and found:

- in-plane `t_xx` dominates the pressure-like gain;
- `t_xz` is secondary and positive;
- isolated interlayer `t_zz_interlayer` is filling-sensitive.

Phase PRB-2 is not the same analysis, because PRB 2023 does not supply a
0-to-50 GPa endpoint pair. Nevertheless, the local sensitivity ranking around
the multihop anchor is consistent with the Phase 3 mechanism.

## Remaining Work

Phase PRB-2 is strong enough to justify moving forward, but it is not the final
PRB robustness package. The next phase should be PRB-3:

1. repeat the multihop sensitivity at denser `nk`;
2. test phase-gradient step sensitivity for the multihop anchor;
3. test `Delta0 = 0.005`, `0.01`, and `0.02 eV`;
4. decide whether the remote-hopping group should be split into in-plane remote
   and interlayer-neighbor subgroups for the Supplemental Material.

## Current Verdict

Phase PRB-2 passes the scientific gate for proceeding toward a PRB Regular
Article draft:

```text
The multihop cross-check supports, rather than weakens, the audited mechanism.
```
