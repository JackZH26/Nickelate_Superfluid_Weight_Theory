# Nickelate Superfluid Weight Theory

This repository contains a compact theory project on bilayer nickelate
superfluid stiffness.  It was separated from a larger nickelate control-axis
research folder so the code, data tables, figures, and notes for this specific
study can be developed and eventually shared more cleanly.

## Research Question

Can the pressure response of bilayer nickelates be understood through a
two-orbital tight-binding superfluid-weight calculation, and is interlayer
`d_z2` hopping itself the main positive stiffness mechanism?

The current answer from the Phase 3 scans is:

> In the present literature-anchored model, pressure-like stiffness gain is
> dominated by in-plane `d_x2-y2` kinetic energy and assisted by `x-z`
> hybridization.  Interlayer `d_z2` splitting is filling-sensitive: negative at
> lower filling, nearly neutral near the baseline, and weakly positive at
> higher filling.  Increasing the `d_z2` gap weight does not make the interlayer
> axis dominant.

## Repository Layout

| Path | Contents |
|---|---|
| `scripts/` | Python model, QC, scans, and plotting scripts. |
| `models/` | Bilayer two-orbital model specification and parameter sets. |
| `references/` | Parameter ledger and literature-source notes. |
| `results/` | CSV outputs from validation and Phase 3 scans. |
| `figures/` | Generated plots used for interpretation. |
| `notes/` | Phase reports from setup through Phase 3f. |
| `docs/` | Repository manifest, method-transfer notes, and release checklist. |
| `data_literature/` | Small literature-mined tables used as context. |
| `private_literature/` | Local full-text/source archives, excluded from git tracking. |

## Main Results So Far

Current convention:

- The primary total stiffness reported in Phase 3 is `D_phase_twist`, the
  phase-gradient energy curvature.
- The `phase1_plus` band-basis current components are retained as diagnostics;
  they are not yet a calibrated physical decomposition of the phase-twist
  stiffness.

The key reports are:

- `notes/PHASE2B_CONVENTION_AND_TWIST_REPORT.md`
- `notes/PHASE3_TPERP_SCAN_V1.md`
- `notes/PHASE3B_PRESSURE_PATH_SCAN_V1.md`
- `notes/PHASE3C_PARAMETER_ATTRIBUTION_V1.md`
- `notes/PHASE3D_FILLING_DEPENDENCE_V1.md`
- `notes/PHASE3E_EPSILON_TPERP_HEATMAP_V1.md`
- `notes/PHASE3F_ETA_Z_ORBITAL_SELECTIVE_SCAN_V1.md`

The main figure sequence is:

- `figures/phase3_tperp_scan_v1.png`
- `figures/phase3_pressure_path_v1.png`
- `figures/phase3_parameter_attribution_v1.png`
- `figures/phase3_filling_dependence_v1.png`
- `figures/phase3_epsilon_tperp_heatmap_v1.png`
- `figures/phase3_eta_z_scan_v1.png`

## Reproducing Results

The scripts require Python 3 with NumPy and Matplotlib.

```bash
python3 -m pip install -r requirements.txt
```

Examples:

```bash
python3 scripts/run_phase3_parameter_attribution.py
python3 scripts/plot_phase3_parameter_attribution.py

python3 scripts/run_phase3_filling_dependence.py
python3 scripts/plot_phase3_filling_dependence.py

python3 scripts/run_phase3_eta_z_scan.py
python3 scripts/plot_phase3_eta_z_scan.py
```

The scripts write outputs under `results/` and `figures/`.

## Public Release Note

The folder `private_literature/` contains local working copies of papers and
source archives.  It is excluded from git tracking by `.gitignore`.  Before any
public release, review `docs/PUBLIC_RELEASE_CHECKLIST.md`.

## Authorship

Manuscript-related files should use the authorship rules in `AGENTS.md`.
