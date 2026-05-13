# Phase 3 First Scan: Interlayer `d_z2` Hopping Axis

**Created:** 2026-05-12  
**Status:** first pass complete  
**Model:** `npj2026_25gpa_nn_literature_anchor`  
**Primary variable:** `t_zz_interlayer`

## Outputs

| File | Purpose |
|---|---|
| `scripts/run_phase3_tperp_scan.py` | Interlayer hopping scan runner. |
| `scripts/plot_phase3_tperp_scan.py` | Phase 3 plotting script. |
| `results/scan_tperp_v1.csv` | Main first-pass scan, 33 rows. |
| `results/scan_tperp_anchor_refine_v1.csv` | Higher-grid check for three literature anchor points. |
| `figures/phase3_tperp_scan_v1.png` | Main Phase 3 figure. |
| `figures/geom_fraction_vs_tperp.png` | Same figure saved under the planned figure name. |

## Scan Setup

Main scan:

| Setting | Value |
|---|---|
| `kmesh` | `32 x 32` |
| offset mode | `three` offsets |
| `phase_gradient_step` | `0.005` |
| `Delta0` | `0.01 eV` |
| target filling | `1.5 electrons/site` |
| pairing channels | `mirror_s_pm`, `d_x2_y2`, `orbital_selective_s` |
| scanned `t_zz_interlayer` | `0.0` to `1.0 eV` |

Refined anchor check:

| Setting | Value |
|---|---|
| `kmesh` | `64 x 64` |
| offset mode | `five` offsets |
| pairing channel | `mirror_s_pm` |
| anchor `t_zz_interlayer` | `0.603`, `0.666`, `0.719 eV` |

## Main Finding

At fixed filling and fixed gap amplitude, increasing interlayer `d_z2` hopping does **not** monotonically enhance total phase stiffness.

For `mirror_s_pm`:

| `t_zz_interlayer` | `D_phase_twist` | normalized to `0.666 eV` | `phase1_plus` geom diagnostic | near-EF `d_z2` weight |
|---:|---:|---:|---:|---:|
| `0.000` | `0.220446` | `1.279` | `0.219807` | `0.8110` |
| `0.603` | `0.178821` | `1.038` | `0.157286` | `0.6672` |
| `0.666` | `0.172352` | `1.000` | `0.192157` | `0.6421` |
| `0.719` | `0.165771` | `0.962` | `0.150984` | `0.6231` |
| `0.850` | `0.155321` | `0.901` | `0.179258` | `0.5777` |
| `1.000` | `0.157443` | `0.913` | `0.150198` | `0.5078` |

The refined `nk=64`, five-offset check confirms the same trend across the literature anchor band:

| `t_zz_interlayer` | anchor label | refined `D_phase_twist` | refined geom diagnostic | near-EF `d_z2` weight |
|---:|---|---:|---:|---:|
| `0.603` | NatComm2024 0 GPa absolute value | `0.179522` | `0.160523` | `0.6656` |
| `0.666` | npj2026 25 GPa value | `0.172706` | `0.178543` | `0.6430` |
| `0.719` | NatComm2024 50 GPa absolute value | `0.165908` | `0.184964` | `0.6230` |

## Interpretation

The original working hypothesis was:

```text
larger interlayer hopping -> stronger interband coherence -> larger stiffness
```

The first scan does not support this as a simple monotonic statement.

A better interpretation is:

```text
Increasing t_zz_interlayer splits the d_z2 bonding/antibonding sectors and reduces d_z2 weight near the Fermi level at fixed filling. The total phase stiffness can therefore decrease even while the band-basis interband-current diagnostic changes.
```

This is potentially more interesting than a simple positive result. It suggests a window problem:

```text
interlayer hybridization must be strong enough to create bilayer coherence,
but too-large splitting may move useful d_z2 spectral weight away from the Fermi level.
```

That phrasing fits nickelate phenomenology better than a one-axis monotonic rule.

## Pairing-Channel Notes

### `mirror_s_pm`

This is the primary channel for interpretation. It gives a smooth, mostly decreasing `D_phase_twist` trend as `t_zz_interlayer` increases.

### `orbital_selective_s`

With `eta_z = 1.0`, it is numerically identical to the `mirror_s_pm` total-stiffness trend in the symmetric first-pass model. This is useful as a code check, but future scans should vary `eta_z`.

### `d_x2_y2`

The `d_x2_y2` channel is less stable at weak interlayer hopping and even gives negative phase stiffness at `t_zz_interlayer = 0` in the first-pass grid. Near the literature anchor band it becomes comparable to the other channels:

| `t_zz_interlayer` | `D_phase_twist` |
|---:|---:|
| `0.603` | `0.166081` |
| `0.666` | `0.172062` |
| `0.719` | `0.165529` |

Treat this as a pairing-symmetry sensitivity flag, not yet as a pairing conclusion.

## Scientific Implication

The light theory project now has a clearer possible contribution:

> A bilayer two-orbital nickelate model shows that interlayer `d_z2` hopping affects total phase stiffness and band-basis interband-current diagnostics in different ways. The relevant physics is not simply "more interlayer hopping gives more stiffness"; it is a balance between bilayer coherence and preserving useful near-Fermi `d_z2` spectral weight.

This is a more nuanced and publishable direction than the original monotonic-hybridization hypothesis.

## Next Phase 3 Work

Do not yet write this as a final mechanism claim. The next scans should test whether the trend survives when other pressure-correlated variables move together:

1. Coupled pressure-like path:
   - interpolate `t_zz_interlayer`, `t_xx`, `t_xz`, and `epsilon_x` from the 0 GPa to 50 GPa endpoint parameters.

2. Filling/interlayer scan:
   - map `D_phase_twist(mu, t_zz_interlayer)`;
   - check whether stronger interlayer hopping helps at a different filling.

3. Crystal-field/interlayer scan:
   - map `D_phase_twist(epsilon_x, t_zz_interlayer)`;
   - test whether rare-earth/chemical-pressure proxies can restore stiffness.

4. Orbital-selective gap scan:
   - vary `eta_z`;
   - ask whether larger `d_z2` gap amplitude changes the interlayer trend.

