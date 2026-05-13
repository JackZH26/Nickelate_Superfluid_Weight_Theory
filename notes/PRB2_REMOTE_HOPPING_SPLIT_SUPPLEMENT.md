# PRB-2 Remote-Hopping Split Supplement

**Created:** 2026-05-13  
**Status:** supplemental split complete  
**Parent analysis:** Phase PRB-2 multihop sensitivity cross-check

## Purpose

Phase PRB-2 grouped all remote and subleading hoppings together. This
supplement splits that group into:

1. `inplane_remote_hoppings`;
2. `interlayer_remote_hoppings`.

The dominant same-cell interlayer `d_z2` term `t0z_zz` remains excluded from
the remote split because it is already analyzed as a core axis.

## Parameter Groups

`inplane_remote_hoppings`:

```text
t2_xx
t3_xx
t2_zz
t3_zz
t3_xz_abs
```

`interlayer_remote_hoppings`:

```text
t0z_xx
t1z_xx
t1z_zz
t0z_xz
t1z_xz_abs
```

## Outputs

| File | Purpose |
|---|---|
| `results/prb2023_multihop_remote_split_v1.csv` | Main `nk=24`, three-offset split scan. |
| `results/prb2023_multihop_remote_split_refine_1p50_v1.csv` | `nk=32`, five-offset filling-1.50 check. |
| `figures/prb2023_multihop_remote_split_v1.png` | Supplemental remote-split figure. |
| `scripts/plot_prb2023_multihop_remote_split.py` | Figure generator. |

## Main Results

Main `nk=24`, three-offset central slopes:

| filling | remote all | in-plane remote | interlayer remote |
|---:|---:|---:|---:|
| `1.35` | `+0.027647` | `+0.037223` | `-0.009533` |
| `1.50` | `+0.008520` | `+0.028380` | `-0.019118` |
| `1.65` | `+0.043490` | `+0.044791` | `-0.001510` |

Refined `nk=32`, five-offset check at filling `1.50`:

| group | central slope | normalized slope |
|---|---:|---:|
| in-plane remote | `+0.038560` | `+0.200` |
| interlayer remote | `-0.012296` | `-0.064` |

## Interpretation

The positive signal of the original `remote_hoppings_all` group is mainly an
in-plane remote-hopping effect. The subleading interlayer remote terms are
negative at fillings `1.35` and `1.50`, and nearly neutral at filling `1.65`.

This reinforces the main PRB mechanism:

```text
Positive stiffness sensitivity is concentrated in in-plane kinetic and
hybridization channels, while interlayer channels are conditional and do not
become the dominant positive axis in the tested multihop model.
```

## Manuscript Use

This is best suited for Supplemental Material:

- it clarifies that the remote group is not hiding a positive interlayer
  contribution;
- it avoids overcomplicating the main figure sequence;
- it supports the claim that the multihop cross-check strengthens, rather than
  weakens, the in-plane/hybridization interpretation.
