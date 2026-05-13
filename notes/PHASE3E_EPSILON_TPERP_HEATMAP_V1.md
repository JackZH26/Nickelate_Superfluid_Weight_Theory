# Phase 3e Epsilon-x / Interlayer-tperp Heat Map

**Created:** 2026-05-13  
**Status:** first pass plus anchor-subgrid refined check complete  
**Primary convention:** total stiffness is the phase-gradient energy curvature, `D_phase_twist`  
**Primary channel:** `mirror_s_pm`  

## Question

Phase 3d showed that the sign of the interlayer-hopping contribution changes
with filling.  Phase 3e asks whether crystal-field tuning, represented by
`epsilon_x`, changes or shifts that sign structure.

The scan isolates the two-dimensional `epsilon_x` / `t_zz_interlayer` plane by
holding the other tight-binding parameters at the Nat. Commun. 2024 0 GPa
endpoint values.

## Outputs

| File | Purpose |
|---|---|
| `scripts/run_phase3_epsilon_tperp_heatmap.py` | Epsilon/tperp heat-map scan runner. |
| `scripts/plot_phase3_epsilon_tperp_heatmap.py` | Heat-map plotting script. |
| `results/scan_phase3_epsilon_tperp_heatmap_v1.csv` | Main 7x7x3 heat-map data. |
| `results/scan_phase3_epsilon_tperp_heatmap_refine_v1.csv` | Refined anchor-subgrid check. |
| `figures/phase3_epsilon_tperp_heatmap_v1.png` | Main Phase 3e figure. |

## Scan Design

Main grid:

| Setting | Value |
|---|---|
| `kmesh` | `28 x 28` |
| offset mode | `three` offsets |
| target fillings | `1.35`, `1.50`, `1.65` |
| `epsilon_x` values | `0.420`, `0.450`, `0.474`, `0.506`, `0.551`, `0.580`, `0.610` |
| `t_zz_interlayer` values | `0.550`, `0.603`, `0.630`, `0.666`, `0.690`, `0.719`, `0.760` |
| `phase_gradient_step` | `0.005` |
| `Delta0` | `0.01 eV` |

Refined check:

| Setting | Value |
|---|---|
| `kmesh` | `48 x 48` |
| offset mode | `five` offsets |
| target fillings | `1.35`, `1.50`, `1.65` |
| `epsilon_x` values | `0.474`, `0.506`, `0.551` |
| `t_zz_interlayer` values | `0.550`, `0.603`, `0.719` |

The reference markers in the figure are:

| marker | `epsilon_x` | `t_zz_interlayer` |
|---|---:|---:|
| 0 GPa | `0.474` | `0.603` |
| 25 GPa | `0.506` | `0.666` |
| 50 GPa | `0.551` | `0.719` |

## Main Result

The heat map confirms the Phase 3d sign change:

1. At filling `1.35`, increasing `t_zz_interlayer` is negative across the
   entire scanned `epsilon_x` range.
2. At filling `1.50`, the response is nonmonotonic: low-to-high `tperp`
   remains net negative, but the larger-`tperp` side partially recovers,
   especially at larger `epsilon_x`.
3. At filling `1.65`, increasing `t_zz_interlayer` is weakly positive across
   the scanned `epsilon_x` range.

Main-grid endpoint effect from `tperp = 0.550` to `0.760`:

| filling | positive epsilon columns | negative epsilon columns | min delta | max delta |
|---:|---:|---:|---:|---:|
| `1.35` | `0/7` | `7/7` | `-0.018945` | `-0.014365` |
| `1.50` | `0/7` | `7/7` | `-0.014851` | `-0.000608` |
| `1.65` | `7/7` | `0/7` | `0.003410` | `0.005274` |

The refined check gives the same sign structure:

| filling | positive epsilon columns | negative epsilon columns | min delta | max delta |
|---:|---:|---:|---:|---:|
| `1.35` | `0/3` | `3/3` | `-0.016224` | `-0.016115` |
| `1.50` | `0/3` | `3/3` | `-0.011950` | `-0.005960` |
| `1.65` | `3/3` | `0/3` | `0.003810` | `0.004117` |

## Anchor-Subgrid Details

The refined subgrid makes the filling dependence explicit:

| filling | `epsilon_x` | `D(0.603)` | `D(0.719)` | `D(0.719)-D(0.603)` |
|---:|---:|---:|---:|---:|
| `1.35` | `0.474` | `0.132249` | `0.122521` | `-0.009729` |
| `1.35` | `0.506` | `0.129370` | `0.119479` | `-0.009890` |
| `1.35` | `0.551` | `0.125235` | `0.115306` | `-0.009929` |
| `1.50` | `0.474` | `0.140872` | `0.136048` | `-0.004824` |
| `1.50` | `0.506` | `0.137896` | `0.135861` | `-0.002035` |
| `1.50` | `0.551` | `0.133458` | `0.135490` | `0.002032` |
| `1.65` | `0.474` | `0.156021` | `0.158632` | `0.002611` |
| `1.65` | `0.506` | `0.155666` | `0.158298` | `0.002632` |
| `1.65` | `0.551` | `0.155005` | `0.157475` | `0.002470` |

At the baseline filling `1.50`, `epsilon_x` shifts the interlayer response
toward neutrality: at `epsilon_x = 0.551`, moving from `tperp = 0.603` to
`0.719` becomes weakly positive, even though the full low-to-high `tperp`
range remains net negative relative to `tperp = 0.550`.

## Interpretation

`epsilon_x` does not overturn the main Phase 3d conclusion.  Filling is the
primary switch for the sign of the interlayer contribution.  Crystal-field
tuning changes where the nonmonotonic valley sits and can make the
`0.603 -> 0.719` interval weakly favorable near filling `1.50`, but it does not
make interlayer splitting a dominant positive mechanism by itself.

The concise mechanism is:

```text
Interlayer splitting creates a stiffness valley whose sign depends mainly on
filling.  Larger epsilon_x can shift the high-tperp side toward recovery, but
the dominant positive pressure-path gain still requires in-plane bandwidth and
x-z hybridization changes.
```

This connects the theory result back to the five-axis language:

- oxygen/filling control can move the material across the interlayer sign
  boundary;
- rare-earth/chemical-pressure crystal-field tuning can move the local valley
  position;
- pressure-like in-plane hopping changes are still required for the large
  positive stiffness gain seen in the coupled path.

## Manuscript Use

This figure is a good Extended Data or secondary main-text panel.  It supports
the statement that the interlayer axis is not intrinsically monotonic; it is
conditional on filling and crystal-field environment.

For a short paper, the main sequence can be:

1. Phase 3a: single-axis `tperp` is not a monotonic positive mechanism.
2. Phase 3b: coupled pressure path produces a robust positive stiffness gain.
3. Phase 3c: in-plane `|t_xx|` dominates that gain.
4. Phase 3d/3e: interlayer sign is conditional on filling and weakly shifted
   by `epsilon_x`.

## Remaining Work

1. Add an orbital-selective gap scan over `eta_z`.
2. Perform denser QC for the `d_x2_y2` channel before using pairing-channel
   differences in any claim.
3. Start Phase 4 interpretation: draft figure order, paper thesis, and
   manuscript skeleton.
