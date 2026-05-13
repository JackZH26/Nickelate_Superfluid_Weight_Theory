# Phase PRB-3 Numerical Robustness Report

**Created:** 2026-05-13  
**Status:** first robustness pass complete  
**Hamiltonian:** PRB 2023 Table I multihop bilayer two-orbital model  
**Primary convention:** `D_phase_twist`

## Question

Phase PRB-3 checks whether the PRB-2 multihop result depends on numerical
choices:

- k-mesh density;
- Brillouin-zone offset averaging;
- phase-gradient step `q`;
- imposed pairing amplitude `Delta0`;
- ranking stability under combined stress settings.

The goal is to prepare the multihop cross-check for PRB-level scrutiny before
manuscript writing.

## Outputs

| File | Purpose |
|---|---|
| `scripts/run_prb2023_multihop_robustness.py` | Robustness runner. |
| `scripts/plot_prb2023_multihop_robustness.py` | Robustness figure generator. |
| `results/prb2023_multihop_robustness_v1.csv` | Anchor-level `nk`, offset, `q`, and `Delta0` tests. |
| `results/prb2023_multihop_ranking_stress_v1.csv` | Core-group ranking stress table. |
| `figures/prb2023_multihop_robustness_v1.png` | Phase PRB-3 robustness figure. |

## Test Design

All tests use:

```text
Hamiltonian: prb2023_tableI_multihop_crosscheck
pairing channel: mirror_s_pm
target filling: 1.50 electrons per Ni site
primary stiffness: D_phase_twist
```

Anchor tests:

| Test | Values |
|---|---|
| k-mesh | `16`, `24`, `32`, `40` |
| offset mode | centered, three offsets, five offsets |
| phase-gradient step | `0.02`, `0.01`, `0.005`, `0.0025`, `0.00125` |
| `Delta0` | `0.005`, `0.01`, `0.02`, `0.04 eV` |

Ranking stress tests:

| setting | meaning |
|---|---|
| `nk24_three_q005_D001` | PRB-2 main setting |
| `nk32_five_q005_D001` | denser/five-offset setting |
| `nk32_five_q0025_D001` | smaller phase-gradient step |
| `nk32_three_q005_D0005` | smaller gap amplitude |
| `nk32_three_q005_D002` | larger gap amplitude |

The ranking stress tracks only the three core axes:

- `t1_xx_magnitude`;
- `t1_xz_magnitude`;
- `t0z_zz_magnitude`.

## k-Mesh And Offset Result

Five-offset values:

| kmesh | `D_phase_twist` | offset std |
|---:|---:|---:|
| `16` | `0.191540078` | `2.96e-4` |
| `24` | `0.191017159` | `1.77e-3` |
| `32` | `0.192960616` | `7.84e-4` |
| `40` | `0.192962880` | `9.85e-4` |

The `nk=32` and `nk=40` five-offset means differ by only:

```text
2.26e-6
```

This supports using `nk >= 32` with five offsets for PRB-grade multihop
checks. Centered-only meshes are visibly less reliable and should not be used
for final claims.

## Phase-Gradient Step Result

At `nk=32`, five offsets, and `Delta0=0.01 eV`:

| q | `D_phase_twist` |
|---:|---:|
| `0.02` | `0.183927388` |
| `0.01` | `0.192959268` |
| `0.005` | `0.192960616` |
| `0.0025` | `0.192960953` |
| `0.00125` | `0.192961034` |

The `q=0.02` point is outside the quadratic-response plateau. The values for
`q <= 0.01` are stable to about `1.8e-6`.

Recommended setting:

```text
q = 0.005
```

This is already in the plateau and is less vulnerable to roundoff than the
smallest tested step.

## Gap-Amplitude Result

At `nk=32`, five offsets, and `q=0.005`:

| `Delta0` | `D_phase_twist` |
|---:|---:|
| `0.005` | `0.192673453` |
| `0.01` | `0.192960616` |
| `0.02` | `0.193790125` |
| `0.04` | `0.195821193` |

The total range over this eightfold gap-amplitude span is about `0.00315`,
roughly `1.6%` relative to the largest value. The stiffness scale changes
smoothly and modestly.

This means the PRB-2 mechanism is not a fragile artifact of choosing
`Delta0 = 0.01 eV`, although the final manuscript should still describe the
gap as an imposed probe.

## Ranking Stress Result

Normalized central slopes:

| setting | `t1_xx` | `t1_xz` | `t0z_zz` |
|---|---:|---:|---:|
| `nk24_three_q005_D001` | `+0.880` | `+0.419` | `-0.464` |
| `nk32_five_q005_D001` | `+0.735` | `+0.369` | `-0.316` |
| `nk32_five_q0025_D001` | `+0.735` | `+0.369` | `-0.316` |
| `nk32_three_q005_D0005` | `+0.756` | `+0.346` | `-0.290` |
| `nk32_three_q005_D002` | `+0.704` | `+0.357` | `-0.300` |

Across all stress settings:

```text
t1_xx remains the largest positive axis.
t1_xz remains positive and secondary.
t0z_zz remains negative.
```

This is the most important Phase PRB-3 result. It shows that the PRB-2
multihop mechanism is robust against the main numerical choices tested here.

## PRB-Level Interpretation

Phase PRB-3 supports the following manuscript-safe statement:

```text
The sign and ranking of the multihop local sensitivities are stable under
k-mesh, offset, phase-gradient-step, and pairing-amplitude stress tests.
```

The recommended final multihop setting for PRB tables is:

```text
kmesh >= 32
five offsets
q = 0.005
Delta0 = 0.01 eV for baseline, with Delta0 sensitivity shown in Supplemental Material
```

## Remaining Work

Before paper drafting, the remaining numerical work is optional but useful:

1. Run the full six-group PRB-2 sensitivity at `nk=32`, five offsets if compute
   time is acceptable.
2. Split the remote group into:
   - in-plane remote hoppings;
   - interlayer-neighbor hoppings.
3. Add Supplemental Material tables for the `q <= 0.01` plateau and
   `nk=32/40` five-offset comparison.

## Current Verdict

Phase PRB-3 passes the numerical robustness gate for proceeding toward the PRB
manuscript framework.
