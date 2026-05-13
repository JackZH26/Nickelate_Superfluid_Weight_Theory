# Phase 2 Validation Report

**Created:** 2026-05-12  
**Status:** partial pass with a numerical/convention warning  
**Model:** `npj2026_25gpa_nn_literature_anchor`  
**Main scripts:** `scripts/run_phase2_qc.py`, `scripts/plot_qc_kmesh.py`

**Phase 2b update:** see `PHASE2B_CONVENTION_AND_TWIST_REPORT.md`. The primary total stiffness convention is now fixed as the phase-gradient energy curvature `D_phase_twist`; the Kubo/current decomposition remains a diagnostic channel split.

## Outputs

| File | Purpose |
|---|---|
| `results/qc_convergence_table.csv` | k-mesh convergence for three pairing probes. |
| `results/qc_decoupled_limit.csv` | interlayer/orbital-hybridization decoupling tests. |
| `results/qc_gauge_test.csv` | random normal-band phase gauge test. |
| `results/qc_oneband_bcs.csv` | one-band BdG curvature benchmark. |
| `figures/qc_kmesh_convergence.png` | visual comparison of convergence under two response conventions. |

## Important Phase 2 Correction

Phase 1 proved that the code could run and that channel closure worked. Phase 2 then exposed a key lattice-response issue:

```text
The Nambu-curvature diamagnetic term alone is not the right lattice BCS diamagnetic kernel.
```

The implementation now reports two conventions:

1. `bcs_density` convention:
   - `D_dia = Tr[rho_e d2h/dk2]`;
   - paramagnetic contribution uses `-1/2 * raw Kubo sum`;
   - stored in the main columns such as `Dxx_total`, `Dxx_geom`, and `Dxx_geom_fraction`.

2. `phase1_plus` convention:
   - preserves the Phase 1 / arXiv-style transferred raw convention for comparison;
   - stored in columns such as `Dxx_phase1_plus_total` and `Dxx_phase1_plus_geom_fraction`.

This dual reporting is intentional. It prevents us from hiding a convention choice inside one ambiguous number.

## Test Results

### 1. Gauge Random-Phase Test

Passed.

Random phase rotations of the normal-band eigenvectors change the reported response only at floating-point precision:

```text
max_abs_diff across seeds = 2.78e-15
```

This means the band-basis current split is implemented in a gauge-stable way for the tested model.

### 2. Channel Closure

Passed.

For all Phase 2 rows:

```text
D_total = D_conv + D_geom + D_cross
```

within numerical precision.

### 3. Decoupled Limit

Passed in the strict decoupled limit.

At `t_zz_interlayer = 0` and `t_xz = 0`:

```text
Dxx_geom = 0
```

This confirms that the interband geometric channel disappears when both interlayer and interorbital mixing are removed.

Important nuance:

If `t_zz_interlayer = 0` but `t_xz` is kept finite, `Dxx_geom` remains nonzero. Therefore, in this two-orbital model, the geometric channel is not purely an interlayer effect; in-plane `d_x2-y2 / d_z2` hybridization also contributes.

### 4. One-Band BdG Curvature Benchmark

Passed as an internal algebra check.

The one-band benchmark agrees with the direct lattice BdG curvature expression:

```text
max_abs_error = 1.95e-14
```

This validates the code-level Kubo/diamagnetic algebra used in the `bcs_density` convention. It does not by itself settle the final electromagnetic-response convention for manuscript-level interpretation.

### 5. k-Mesh Convergence

Not passed yet for the `bcs_density` convention.

For `mirror_s_pm`, `Delta0 = 0.01 eV`:

| k-mesh | `Dxx_total` | `Dxx_geom_fraction` |
|---:|---:|---:|
| 16 | `0.242236` | `-0.737740` |
| 24 | `-0.807796` | `0.229029` |
| 32 | `0.093242` | `-1.980556` |
| 48 | `0.110009` | `-1.665133` |
| 64 | `0.031761` | `-5.764973` |

The total response is a small difference of larger terms and is not stable enough for physical interpretation.

The `phase1_plus` convention is more stable after `nk >= 32`, but still not final:

| k-mesh | `Dxx_phase1_plus_total` | `Dxx_phase1_plus_geom_fraction` |
|---:|---:|---:|
| 32 | `1.922081` | `0.192157` |
| 48 | `1.896912` | `0.193134` |
| 64 | `2.051052` | `0.178543` |

This means the original 19-22% geometric fraction remains a useful implementation signal, but it cannot yet be presented as the final physical result.

## Phase 2 Verdict

Phase 2 is a useful partial pass:

- gauge stability: pass;
- channel closure: pass;
- strict decoupled limit: pass;
- one-band internal algebra: pass;
- k-mesh convergence under the stricter lattice convention: not passed.

Therefore:

```text
Do not proceed to publication-style Phase 3 scans yet.
```

The next technical step should be a Phase 2b stabilization pass.

## Recommended Phase 2b

1. Separate response conventions explicitly in the manuscript plan:
   - source-paper current-decomposition convention;
   - lattice electromagnetic-response convention.

2. Implement a finite-pair-momentum or phase-twist benchmark for the same bilayer model.

3. Improve Brillouin-zone integration:
   - denser k meshes;
   - Fermi-surface-adaptive sampling;
   - small broadening sensitivity;
   - gap-amplitude sensitivity.

4. Run convergence not only on `D_total`, but also on:
   - `D_dia`;
   - raw paramagnetic terms;
   - `D_phase1_plus` terms;
   - orbital/geometric terms.

5. Only after Phase 2b passes, run the full `t_zz_interlayer` Phase 3 scan.

## Research Implication

The lightweight theory direction remains viable, but the first publishable claim should not yet be:

```text
Bilayer nickelates have a X% geometric superfluid weight.
```

The safer near-term claim is:

```text
The band-basis decomposition can be implemented in a bilayer two-orbital nickelate model, is gauge stable, and cleanly separates interlayer/interorbital mixing effects; however, the lattice superfluid-weight convention and k-space convergence must be fixed before quantitative claims.
```
