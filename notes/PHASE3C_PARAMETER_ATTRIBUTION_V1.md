# Phase 3c Parameter-Attribution Scan

**Created:** 2026-05-12  
**Status:** first pass plus endpoint refined check complete  
**Primary convention:** total stiffness is the phase-gradient energy curvature, `D_phase_twist`  
**Primary channel:** `mirror_s_pm`  

## Question

Phase 3b found that the coupled 0 to 50 GPa pressure-like path increases
`D_phase_twist`, even though Phase 3a showed that increasing only
`t_zz_interlayer` suppresses it.  Phase 3c asks which pressure-correlated
tight-binding parameter group is responsible for the positive gain.

## Parameter Groups

Starting from the Nat. Commun. 2024 0 GPa endpoint, each group is moved toward
its 50 GPa value while all other parameters remain fixed at the 0 GPa endpoint.

| group | moved parameters |
|---|---|
| `tperp_only` | `t_zz_interlayer` |
| `t_xx_only` | `t_xx_nn_x`, `t_xx_nn_y` |
| `t_zz_inplane_only` | `t_zz_nn_x`, `t_zz_nn_y` |
| `t_xz_only` | `t_xz_nn_x`, `t_xz_nn_y` |
| `epsilon_x_only` | `epsilon_x` |
| `all_except_tperp` | all pressure-like changes except `t_zz_interlayer` |
| `all_coupled` | all pressure-like changes together |

The interlayer hopping sign is handled as in Phase 3b: absolute value is used
to match the npj 2026 layer-gauge convention.

## Outputs

| File | Purpose |
|---|---|
| `scripts/run_phase3_parameter_attribution.py` | Parameter-attribution scan runner. |
| `scripts/plot_phase3_parameter_attribution.py` | Attribution plotting script. |
| `results/scan_phase3_parameter_attribution_v1.csv` | Main `nk=32`, three-offset path scan. |
| `results/scan_phase3_parameter_attribution_endpoint_refine_v1.csv` | `nk=48`, five-offset endpoint check. |
| `figures/phase3_parameter_attribution_v1.png` | Main Phase 3c figure. |

## Main Scan Setup

| Setting | Value |
|---|---|
| `kmesh` | `32 x 32` |
| offset mode | `three` offsets |
| `lambda` nodes | `0`, `0.25`, `0.5`, `0.75`, `1.0` |
| `phase_gradient_step` | `0.005` |
| `Delta0` | `0.01 eV` |
| target filling | `1.5 electrons/site` |
| pairing channel | `mirror_s_pm` |

Endpoint refined check:

| Setting | Value |
|---|---|
| `kmesh` | `48 x 48` |
| offset mode | `five` offsets |
| `lambda` nodes | `0`, `1` |

## Primary Result

At the endpoint, the coupled-path stiffness gain is mainly an in-plane
bandwidth and hybridization effect, while `t_zz_interlayer` and `epsilon_x`
are negative single-axis contributions.

Main `nk=32` endpoint attribution:

| group | endpoint `D_phase_twist` | delta from 0 GPa | share of full coupled gain |
|---|---:|---:|---:|
| `tperp_only` | `0.136025` | `-0.004913` | `-0.096` |
| `t_xx_only` | `0.172798` | `0.031861` | `0.625` |
| `t_zz_inplane_only` | `0.160093` | `0.019156` | `0.376` |
| `t_xz_only` | `0.160459` | `0.019522` | `0.383` |
| `epsilon_x_only` | `0.133831` | `-0.007107` | `-0.139` |
| `all_except_tperp` | `0.202874` | `0.061937` | `1.214` |
| `all_coupled` | `0.191939` | `0.051002` | `1.000` |

The `nk=48`, five-offset endpoint check confirms the ranking:

| group | endpoint `D_phase_twist` | delta from 0 GPa | share of full coupled gain |
|---|---:|---:|---:|
| `tperp_only` | `0.136048` | `-0.004824` | `-0.094` |
| `t_xx_only` | `0.172170` | `0.031298` | `0.607` |
| `t_zz_inplane_only` | `0.160201` | `0.019328` | `0.375` |
| `t_xz_only` | `0.161127` | `0.020255` | `0.393` |
| `epsilon_x_only` | `0.133458` | `-0.007414` | `-0.144` |
| `all_except_tperp` | `0.203649` | `0.062777` | `1.217` |
| `all_coupled` | `0.192459` | `0.051587` | `1.000` |

## Interpretation

The pressure-path gain is not driven by interlayer hopping alone.  In this
nearest-neighbor bilayer model:

1. `|t_xx|` is the largest single positive contributor.
2. `|t_xz|` and in-plane `|t_zz|` provide similar medium-sized positive gains.
3. `t_zz_interlayer` is a weak negative contributor over the 0 to 50 GPa range.
4. `epsilon_x` is the strongest negative single-axis contributor in this setup.
5. Moving all parameters except `t_zz_interlayer` overshoots the full coupled
   gain, so the full pressure path is best read as a positive in-plane/hybrid
   bandwidth effect partially reduced by interlayer splitting.

The simple mechanistic sentence is:

```text
Pressure enhances phase stiffness primarily through in-plane kinetic and
x-z hybridization channels, while interlayer dz2 splitting acts as a
compensating negative term by reducing useful near-Fermi dz2 weight.
```

This sharply refines the Phase 3b conclusion.  The result is not merely that
pressure has many axes; the model now identifies the sign structure of those
axes.

## Near-Fermi dz2 Weight

The endpoint orbital-weight diagnostics support the interpretation:

| group | endpoint near-EF `d_z2` weight |
|---|---:|
| `tperp_only` | `0.5899` |
| `t_xx_only` | `0.6882` |
| `t_zz_inplane_only` | `0.6325` |
| `t_xz_only` | `0.6383` |
| `epsilon_x_only` | `0.6475` |
| `all_except_tperp` | `0.6793` |
| `all_coupled` | `0.6435` |

`tperp_only` strongly reduces near-Fermi `d_z2` weight and reduces stiffness.
In contrast, `t_xx_only` raises both stiffness and near-Fermi `d_z2` weight in
the fixed-filling calculation.  The full pressure path keeps near-Fermi `d_z2`
weight near `0.64`, showing that the positive in-plane terms counterbalance the
spectral-window cost of stronger interlayer splitting.

## Implication For Paper Direction

The current best paper claim is now:

> In a literature-anchored bilayer nickelate tight-binding model, pressure-like
> parameter evolution enhances phase stiffness through in-plane kinetic and
> orbital-hybridization channels, not through a monotonic interlayer-hopping
> mechanism.  Interlayer `d_z2` splitting instead acts as a compensating
> negative contribution, making the superconducting-relevant pressure response
> a multi-axis balance.

This is a stronger and more specific mechanism than the initial geometric
superfluid-weight transfer idea.

## Remaining Phase 3 Work

1. Repeat the attribution logic across filling, at least for `tperp_only`,
   `t_xx_only`, `t_xz_only`, and `all_coupled`.
2. Add `epsilon_x`/`tperp` heat map to connect the theory model to rare-earth
   chemical pressure.
3. Vary orbital-selective gap amplitude `eta_z`.
4. Recheck the `d_x2_y2` channel at the 50 GPa endpoint with denser integration
   before using it in any claim.
