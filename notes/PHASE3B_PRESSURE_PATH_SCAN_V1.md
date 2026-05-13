# Phase 3b Coupled Pressure-Path Scan

**Created:** 2026-05-12  
**Status:** first pass plus refined anchor check complete  
**Primary convention:** total stiffness is the phase-gradient energy curvature, `D_phase_twist`  
**Model family:** nearest-neighbor bilayer two-orbital nickelate model  

## Question

Phase 3a showed that increasing only `t_zz_interlayer` reduces the total
phase-twist stiffness near the literature anchor.  Phase 3b tests whether this
survives when pressure-correlated tight-binding parameters move together.

The coupled path linearly interpolates the Nat. Commun. 2024 0 GPa and 50 GPa
nearest-neighbor endpoints:

| parameter | 0 GPa endpoint | 50 GPa endpoint |
|---|---:|---:|
| `epsilon_x` | `0.474` | `0.551` |
| `t_xx_nn_x = t_xx_nn_y` | `-0.455` | `-0.559` |
| `t_zz_nn_x = t_zz_nn_y` | `-0.088` | `-0.125` |
| `t_xz_nn_x` | `0.208` | `0.270` |
| `t_xz_nn_y` | `-0.208` | `-0.270` |
| `|t_zz_interlayer|` | `0.603` | `0.719` |

The interlayer hopping is converted to an absolute value to match the layer
gauge of the npj 2026 anchor used in Phase 3a.

## Outputs

| File | Purpose |
|---|---|
| `scripts/run_phase3_pressure_path_scan.py` | Coupled pressure-path scan runner. |
| `scripts/plot_phase3_pressure_path.py` | Coupled-path plotting script. |
| `results/scan_pressure_path_v1.csv` | Main `nk=32`, three-offset scan. |
| `results/scan_pressure_path_anchor_refine_v1.csv` | `nk=64`, five-offset check for `0`, `25`, `50` GPa plus the npj anchor. |
| `figures/phase3_pressure_path_v1.png` | Main Phase 3b figure. |

## Main Scan Setup

| Setting | Value |
|---|---|
| `kmesh` | `32 x 32` |
| offset mode | `three` offsets |
| `phase_gradient_step` | `0.005` |
| `Delta0` | `0.01 eV` |
| target filling | `1.5 electrons/site` |
| pairing channels | `mirror_s_pm`, `d_x2_y2`, `orbital_selective_s` |
| pressure proxy nodes | `0`, `6.25`, `12.5`, `18.75`, `25`, `31.25`, `37.5`, `43.75`, `50` GPa |

## Primary Result

The coupled path reverses the Phase 3a single-axis trend.

For the primary `mirror_s_pm` channel:

| pressure proxy | `t_zz_interlayer` | `D_phase_twist` | norm. to linear 25 GPa | near-EF `d_z2` weight |
|---:|---:|---:|---:|---:|
| `0.0` | `0.603` | `0.140938` | `0.843` | `0.6460` |
| `12.5` | `0.632` | `0.154332` | `0.923` | `0.6414` |
| `25.0` | `0.661` | `0.167206` | `1.000` | `0.6443` |
| `37.5` | `0.690` | `0.179530` | `1.074` | `0.6437` |
| `50.0` | `0.719` | `0.191939` | `1.148` | `0.6435` |

The `nk=64`, five-offset refined check gives the same conclusion:

| node | `D_phase_twist` |
|---|---:|
| linear 0 GPa | `0.140877` |
| linear 25 GPa | `0.167162` |
| linear 50 GPa | `0.192473` |
| independent npj 2026 25 GPa anchor | `0.172706` |

Refined ratios:

| comparison | ratio |
|---|---:|
| linear 50 GPa / linear 0 GPa | `1.366` |
| linear 50 GPa / linear 25 GPa | `1.151` |
| npj 2026 anchor / linear 25 GPa | `1.033` |

## Interpretation

The first model result is no longer:

```text
larger interlayer hopping gives larger stiffness
```

or:

```text
larger interlayer hopping always suppresses stiffness
```

The more robust statement is:

```text
interlayer splitting alone suppresses the stiffness near the anchor,
but pressure-correlated increases in in-plane hopping and x-z hybridization
can more than compensate for that suppression.
```

This is a stronger paper direction than the original single-axis test.  It
turns the calculation into a disentangling problem: pressure does not act
through one knob.  The total phase stiffness is controlled by a competition
between:

1. `t_zz_interlayer`, which splits bonding/antibonding `d_z2` sectors;
2. `|t_xx|`, which increases in-plane kinetic stiffness;
3. `|t_xz|`, which changes orbital mixing and current matrix elements;
4. `epsilon_x`, which shifts orbital polarization and the Fermi-surface window.

The coupled path keeps near-Fermi `d_z2` weight almost constant around `0.64`.
This differs sharply from the single-axis `t_zz_interlayer` scan, where near-EF
`d_z2` weight fell strongly as `t_zz_interlayer` increased.  That difference
explains why the two scans have opposite total-stiffness trends.

## Pairing-Channel Notes

`mirror_s_pm` and `orbital_selective_s` remain numerically identical in this
symmetric `eta_z = 1.0` first-pass model.  This is useful as a consistency
check, but it is not yet a physical distinction.

`d_x2_y2` follows the same increasing trend up to `43.75` GPa, but the 50 GPa
point has large offset sensitivity:

```text
D_phase_twist = 0.170610, offset std = 0.014458
```

Treat this as a warning flag.  The d-wave endpoint needs a denser grid or a
separate phase-gradient stability check before using it in a manuscript claim.

## Figure Reading

`figures/phase3_pressure_path_v1.png` should be read as follows:

1. Top-left: total phase-twist stiffness rises along the coupled path.
2. Top-right: the same `t_zz_interlayer` increase gives opposite trends when
   other parameters are fixed versus pressure-coupled.
3. Middle-left: the band-basis geometric diagnostic is nonmonotonic and should
   remain a diagnostic, not the final physical fraction.
4. Middle-right: near-Fermi `d_z2` weight is stable while the mirror-splitting
   proxy grows.
5. Bottom-left: pressure path changes several tight-binding terms together.
6. Bottom-right: the primary channel gains about `15%` from linear 25 GPa to
   linear 50 GPa.

## Updated Working Hypothesis

The lightweight paper can now be framed around a clean negative-positive pair:

```text
Single-axis result:
Increasing interlayer d_z2 hopping alone reduces phase stiffness because it
pushes useful d_z2 spectral weight away from the Fermi window.

Coupled-path result:
Pressure-like simultaneous changes increase phase stiffness because in-plane
kinetic energy and x-z hybridization compensate the interlayer-splitting cost.
```

This supports a publishable title closer to:

```text
Disentangling Interlayer and In-Plane Contributions to Superfluid Weight in
Bilayer Nickelate Tight-Binding Models
```

## Next Phase 3 Work

The immediate next task is a parameter-attribution scan.  Starting from the
0 GPa endpoint, move one parameter group at a time to its 50 GPa value:

1. `t_zz_interlayer` only;
2. `t_xx` only;
3. `t_zz` only;
4. `t_xz` only;
5. `epsilon_x` only;
6. all parameters together.

This will identify which pressure-correlated axis produces most of the
positive stiffness gain and which axis creates the main compensation term.
