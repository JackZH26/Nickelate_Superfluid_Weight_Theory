# Scientific Self-Audit Plan

**Created:** 2026-05-13  
**Repository:** NickelateSuperfluidWeightTheory  
**Scope:** pre-manuscript audit of conclusions, data tables, figures, model
conventions, and provenance for the bilayer nickelate superfluid-weight theory
project.

## Audit Goal

Before drafting the manuscript, every candidate claim must pass three tests:

1. It is traceable to a specific script, CSV row set, figure, and literature
   parameter source.
2. It is stated within the actual model assumptions: nearest-neighbor bilayer
   two-orbital tight binding, solved filling, imposed pairing probe, and
   phase-gradient stiffness convention.
3. It does not overstate diagnostic quantities as experimentally measured
   observables or as calibrated decompositions of the physical stiffness.

## Phase A: Repository Integrity

Checks:

- confirm git-tracked content excludes full-text PDFs and source archives;
- confirm `private_literature/` is ignored and not staged;
- compile all Python scripts;
- validate JSON parameter files;
- remove or annotate migrated parent-project paths.

Exit gate:

- only analysis code, derived CSVs, figures, notes, and small literature tables
  are tracked;
- stale paths are either corrected or explicitly marked as legacy notes.

## Phase B: Model and Numerical Convention

Checks:

- identify the primary stiffness convention;
- rerun Phase 2b phase-gradient benchmark;
- verify the one-band benchmark against the analytic phase-gradient result;
- check phase-gradient step sensitivity;
- check offset-averaged Brillouin-zone integration stability;
- verify chemical-potential solving accuracy for scanned fillings.

Exit gate:

- manuscript-level stiffness trends must use `D_phase_twist`;
- `phase1_plus` current-channel quantities may be shown only as diagnostics
  unless an additional derivation calibrates them to `D_phase_twist`.

## Phase C: Parameter Provenance

Checks:

- match every implemented parameter set to a DOI/arXiv source or mark it as an
  internal control;
- confirm source publication status through DOI/arXiv metadata;
- verify that pressure endpoint values and sign-convention handling are
  documented;
- mark deferred models, especially PRB 2023 Table I multihop parameters, as
  unused in the current numerical claims.

Exit gate:

- no claim may cite a parameter source that is not listed in
  `references/parameter_ledger_v1.csv`;
- controls derived from literature anchors must not be described as independent
  literature parameter sets.

## Phase D: Claim Traceability

Checks:

- list each core candidate claim;
- connect it to the exact result table and figure;
- classify the claim as strong, moderate, exploratory, or prohibited;
- identify required caveats for each claim.

Exit gate:

- paper outline can only use claims marked strong or moderate;
- exploratory claims may appear as motivation or future work only.

## Phase E: Figure Quality and Anti-Misleading Review

Checks:

- ensure every figure axis names the correct convention;
- avoid labels implying calibrated physical geometric fractions;
- verify figure files exist, have nontrivial dimensions, and correspond to the
  current CSV tables;
- identify any legacy figures that should not enter the manuscript.

Exit gate:

- manuscript figures must use `D_phase_twist` as the primary ordinate;
- diagnostic panels must be labeled as such.

## Phase F: Final Boundaries

Checks:

- produce an allowed/prohibited claim list;
- list residual risks and missing validation;
- recommend whether the project is ready for manuscript framing.

Exit gate:

- proceed to manuscript outline only if the central mechanism claim remains
  supported after all caveats are attached.
