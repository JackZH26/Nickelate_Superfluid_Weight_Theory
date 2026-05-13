# Project Scope and Handoff

**Created:** 2026-05-12  
**Direction:** bilayer nickelate tight-binding superfluid-weight decomposition  
**Immediate status:** ready for Phase 0 parameter extraction and Phase 1 prototype coding.

## Short Summary

The five-axis data paper is paused. The new target is a smaller theory project:

> Transfer the band-basis current decomposition from arXiv:2604.05994 to a bilayer two-orbital nickelate tight-binding model and test whether interlayer `d_z2` hybridization produces a sizable geometric contribution to superfluid stiffness.

This is feasible without QE/EPW. It is a Python numerical model project.

## Starting Point

Use the following local files first:

- `../README.md`
- `../RESEARCH_PLAN.md`
- `../models/BILAYER_TWO_ORBITAL_MODEL_SPEC.md`
- `../references/LITERATURE_AND_PARAMETER_SOURCES.md`
- `../../archive_sources/arxiv_2604_05994/source/MATBG_superfluid_weight_PRB.tex`
- `../../working_data/jperp_theory_mining/jperp_extracted_values.csv`

## First Concrete Tasks

1. Build `references/parameter_ledger_v1.csv` from the tracked bilayer model sources.
2. Build `models/model_parameter_sets_v1.json`.
3. Implement the smoke-test Hamiltonian in `scripts/nickelate_sw_model.py`.
4. Compute one single-point result for `s_pm`, `d`, and orbital-selective `s`.
5. Validate channel sum and k-mesh convergence before interpreting any trend.

## Main Technical Caution

arXiv:2604.05994 uses a continuum model with a vanishing diamagnetic term. The bilayer nickelate tight-binding model does not. Therefore:

- compute the exact total response with full current and diamagnetic term;
- report `D_dia` separately;
- define `D_s,conv`, `D_s,geom`, and `D_s,cross` as a transparent working convention;
- validate that channel components sum back to the exact total.

## Minimal Success Criterion

The first useful result is not a full manuscript. It is one validated plot:

```text
D_s,total, D_s,conv, D_s,geom, and geom_fraction versus t_perp_z
```

for one literature-anchored bilayer parameter set and at least two pairing channels.

