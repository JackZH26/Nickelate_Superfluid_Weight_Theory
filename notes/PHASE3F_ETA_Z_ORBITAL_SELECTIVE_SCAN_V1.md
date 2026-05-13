# Phase 3f Orbital-Selective Gap Scan

**Created:** 2026-05-13  
**Status:** first pass plus refined check complete  
**Primary convention:** total stiffness is the phase-gradient energy curvature, `D_phase_twist`  
**Pairing channel:** `orbital_selective_s`  

## Question

Phase 3d/3e showed that the interlayer-hopping contribution is mainly
filling-sensitive.  Phase 3f asks whether making the gap more `d_z2`-weighted
can amplify the interlayer contribution enough to change the attribution
ranking.

The scan uses the `orbital_selective_s` pairing probe:

```text
Delta_x = Delta0
Delta_z = eta_z * Delta0
```

where `eta_z > 1` means a larger gap amplitude on the `d_z2` orbital.

## Outputs

| File | Purpose |
|---|---|
| `scripts/run_phase3_eta_z_scan.py` | Orbital-selective `eta_z` scan runner. |
| `scripts/plot_phase3_eta_z_scan.py` | `eta_z` scan plotting script. |
| `results/scan_phase3_eta_z_v1.csv` | Main `eta_z` scan. |
| `results/scan_phase3_eta_z_refine_v1.csv` | Refined three-eta check. |
| `figures/phase3_eta_z_scan_v1.png` | Main Phase 3f figure. |

## Scan Design

Main scan:

| Setting | Value |
|---|---|
| `kmesh` | `28 x 28` |
| offset mode | `three` offsets |
| fillings | `1.35`, `1.50`, `1.65` |
| `eta_z` values | `0.25`, `0.50`, `0.75`, `1.00`, `1.50`, `2.00`, `3.00` |
| groups | `tperp_only`, `t_xx_only`, `t_xz_only`, `all_coupled` |
| `lambda` nodes | `0`, `1` |
| `Delta0` | `0.01 eV` |

Refined check:

| Setting | Value |
|---|---|
| `kmesh` | `48 x 48` |
| offset mode | `five` offsets |
| fillings | `1.35`, `1.50`, `1.65` |
| `eta_z` values | `0.25`, `1.00`, `3.00` |

## Main Result

Changing `eta_z` does not alter the attribution ranking.  Across the scanned
range `eta_z = 0.25` to `3.00`:

1. `t_xx_only` remains the largest single positive contribution.
2. `t_xz_only` remains positive and secondary.
3. `tperp_only` remains negative at filling `1.35` and `1.50`, and weakly
   positive at filling `1.65`.
4. `all_coupled` remains positive for every filling and `eta_z`.

Main-scan ranges over all `eta_z` values:

| filling | group | delta range | share range |
|---:|---|---:|---:|
| `1.35` | `tperp_only` | `-0.009545` to `-0.009109` | `-0.194` to `-0.183` |
| `1.35` | `t_xx_only` | `0.034695` to `0.035064` | `0.703` to `0.706` |
| `1.35` | `t_xz_only` | `0.023048` to `0.023173` | `0.462` to `0.469` |
| `1.50` | `tperp_only` | `-0.004866` to `-0.004401` | `-0.093` to `-0.085` |
| `1.50` | `t_xx_only` | `0.030731` to `0.031411` | `0.588` to `0.607` |
| `1.50` | `t_xz_only` | `0.020898` to `0.021264` | `0.404` to `0.408` |
| `1.65` | `tperp_only` | `0.002118` to `0.002197` | `0.052` to `0.054` |
| `1.65` | `t_xx_only` | `0.026353` to `0.026560` | `0.646` to `0.649` |
| `1.65` | `t_xz_only` | `0.008750` to `0.009527` | `0.215` to `0.232` |

The refined `nk=48`, five-offset check gives the same conclusion:

| filling | group | delta range | share range |
|---:|---|---:|---:|
| `1.35` | `tperp_only` | `-0.009799` to `-0.009721` | `-0.199` to `-0.196` |
| `1.35` | `t_xx_only` | `0.034434` to `0.034551` | `0.695` to `0.700` |
| `1.35` | `t_xz_only` | `0.022969` to `0.023397` | `0.467` to `0.471` |
| `1.50` | `tperp_only` | `-0.004962` to `-0.004633` | `-0.096` to `-0.090` |
| `1.50` | `t_xx_only` | `0.031144` to `0.031531` | `0.605` to `0.613` |
| `1.50` | `t_xz_only` | `0.020148` to `0.020255` | `0.391` to `0.393` |
| `1.65` | `tperp_only` | `0.002469` to `0.002636` | `0.060` to `0.065` |
| `1.65` | `t_xx_only` | `0.026667` to `0.026843` | `0.654` to `0.658` |
| `1.65` | `t_xz_only` | `0.008004` to `0.008745` | `0.198` to `0.213` |

## Interpretation

Increasing the `d_z2` gap amplitude does not make the interlayer axis a
dominant positive stiffness mechanism in this model.  The `eta_z` scan is
almost flat compared with the filling dependence and pressure-parameter
attribution effects.

The mechanism statement becomes:

```text
The sign and size of the interlayer contribution are controlled much more by
filling and band placement than by simply assigning a larger pairing amplitude
to the d_z2 orbital.
```

This is useful because it prevents an overclaim: even if the superconducting
gap has stronger `d_z2` participation, the phase-stiffness gain in the
pressure-like path remains dominated by in-plane kinetic and hybridization
changes.

## Updated Paper Logic

The lightweight paper now has a robust mechanism chain:

1. `tperp` alone is not a monotonic positive mechanism.
2. Coupled pressure-like evolution produces a positive stiffness gain.
3. Parameter attribution shows the gain is dominated by `|t_xx|`, with `|t_xz|`
   as a secondary positive channel.
4. Filling controls the sign of the isolated interlayer contribution.
5. `epsilon_x` shifts the interlayer valley but does not make `tperp` dominant.
6. `eta_z` does not overturn the attribution ranking.

## Remaining Work

The next work should move from Phase 3 scanning to Phase 4 interpretation:

1. freeze the current theory dataset version;
2. draft the manuscript figure sequence;
3. write the mechanism summary with precise claim boundaries;
4. decide whether `d_x2_y2` channel QC is needed for the first manuscript or
   should remain an appendix/future-work item.
