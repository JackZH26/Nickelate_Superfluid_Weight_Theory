# Reproducibility Checklist

**Created:** 2026-05-13  
**Purpose:** exact pre-manuscript checks for regenerating the current numerical
evidence and figures.

## Environment

```bash
python3 -m pip install -r requirements.txt
python3 -m py_compile scripts/*.py
python3 -m json.tool models/model_parameter_sets_v1.json >/dev/null
```

## Repository Hygiene

```bash
git status --short --ignored
git ls-files | rg '\.(pdf|tar|docx|pptx|xlsx)$' || true
rg -n 'archive_sources|working_data|notes/method_transfer' \
  README.md docs models notes references scripts results \
  --glob '!docs/REPRODUCIBILITY_CHECKLIST.md' || true
```

Expected:

- `private_literature/` is ignored;
- no full-text paper files or source archives are tracked;
- no migrated parent-project paths remain in tracked files.

## Convention and Benchmark Checks

```bash
python3 scripts/run_phase2b_convention.py
```

Expected checks:

- best one-band benchmark relative error is below `1e-6`;
- `D_phase_twist` is stable for `phase_gradient_step <= 0.005`;
- offset-averaged `D_phase_twist` converges toward the `nk=96` summary.

## Core Result Regeneration

Main Phase 3 scans:

```bash
python3 scripts/run_phase3_tperp_scan.py
python3 scripts/run_phase3_pressure_path_scan.py
python3 scripts/run_phase3_parameter_attribution.py
python3 scripts/run_phase3_filling_dependence.py
python3 scripts/run_phase3_epsilon_tperp_heatmap.py
python3 scripts/run_phase3_eta_z_scan.py
```

Refined endpoint checks used for claim hardening:

```bash
python3 scripts/run_phase3_parameter_attribution.py \
  --kmesh 48 --offset-mode five --lambdas 0 1 \
  --output scan_phase3_parameter_attribution_endpoint_refine_v1.csv

python3 scripts/run_phase3_filling_dependence.py \
  --kmesh 48 --offset-mode five --fillings 1.35 1.50 1.65 \
  --lambdas 0 1 \
  --output scan_phase3_filling_dependence_refine_v1.csv

python3 scripts/run_phase3_epsilon_tperp_heatmap.py \
  --kmesh 48 --offset-mode five \
  --fillings 1.35 1.50 1.65 \
  --epsilon-values 0.474 0.506 0.551 \
  --tperp-values 0.603 0.666 0.719 \
  --output scan_phase3_epsilon_tperp_heatmap_refine_v1.csv

python3 scripts/run_phase3_eta_z_scan.py \
  --kmesh 48 --offset-mode five \
  --fillings 1.35 1.50 1.65 \
  --eta-z-values 0.25 1.00 3.00 \
  --lambdas 0 1 \
  --output scan_phase3_eta_z_refine_v1.csv
```

## Figure Regeneration

```bash
python3 scripts/plot_phase2b_convention.py
python3 scripts/plot_phase3_tperp_scan.py
python3 scripts/plot_phase3_pressure_path.py
python3 scripts/plot_phase3_parameter_attribution.py
python3 scripts/plot_phase3_filling_dependence.py
python3 scripts/plot_phase3_epsilon_tperp_heatmap.py
python3 scripts/plot_phase3_eta_z_scan.py
```

After plotting:

```bash
file figures/*.png
```

Expected:

- all manuscript-candidate figures are nonempty PNG files;
- axis labels use `D_phase_twist` for the physical stiffness panels;
- `phase1_plus` quantities are visibly labeled as diagnostic if shown.

## Manuscript Gate

Before manuscript drafting:

- freeze the exact git commit hash;
- record the command history or this checklist version;
- decide whether the PRB 2023 multihop model remains future work or becomes an
  appendix cross-check;
- decide whether `d_x2_y2` pairing is excluded from the main claims or rerun
  with a dedicated convention check.
