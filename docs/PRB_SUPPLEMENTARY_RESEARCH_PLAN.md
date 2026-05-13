# PRB Supplementary Research Plan

**Created:** 2026-05-13  
**Purpose:** strengthen the bilayer nickelate superfluid-weight theory project
for a possible Physical Review B submission.  
**Current repository checkpoint:** `9a304b9`

## 1. PRB Target Framing

PRB's current public guidance identifies the journal as a venue for significant
developments in condensed matter and materials physics, including
superconductivity, and states that submitted work should add to existing
knowledge, make a significant contribution in a specific area, and be an
authoritative addition to the literature:

- https://journals.aps.org/prb/about

The current PRB article-type page lists:

- Regular Articles, with no fixed length limit;
- Letters, limited to 4500 words and requiring important results in a short,
  accessible format;
- Comments/Replies and Errata.

Source:

- https://journals.aps.org/prb/authors

Therefore the practical target should be:

```text
Primary target: PRB Regular Article
Stretch target: PRB Letter only if the multihop cross-check strongly confirms
the mechanism and the narrative becomes compact enough.
```

Do not rely on editorial familiarity. The cover letter should instead explain
the scientific continuity with arXiv:2604.05994 and, if that paper is accepted
before submission, cite the final PRB version rather than only the arXiv record.

## 2. Current Audited Core

The audited result is:

```text
In the current literature-anchored nearest-neighbor bilayer nickelate model,
pressure-like phase stiffness gain is mainly controlled by in-plane dx2-y2
kinetic energy and x-z hybridization. The isolated interlayer dz2 hopping
contribution is filling-sensitive and is not the dominant positive axis.
```

This is original enough for a PRB attempt only if we harden it against the most
obvious referee objection:

```text
Does the conclusion survive a less minimal bilayer tight-binding Hamiltonian,
or is it an artifact of the nearest-neighbor truncation?
```

## 3. Supplementary Research Phases

### Phase PRB-1: Multihop Hamiltonian Implementation

Goal:

- implement the PRB 2023 Table I multihop bilayer two-orbital model already
  recorded as `prb2023_tableI_multihop_crosscheck`.

Tasks:

1. Re-read the PRB 2023 model equations and Table I from the local working
   archive and DOI source.
2. Write a short convention memo before coding:
   - basis order;
   - onsite common-shift handling;
   - first/second/third in-plane hopping Fourier factors;
   - same-cell and neighbor interlayer terms;
   - `x-z` hopping signs along `x` and `y`;
   - layer/orbital gauge transformations that leave spectra invariant.
3. Add `h0_multihop_tableI`, velocity, and curvature functions in
   `scripts/nickelate_sw_model.py`.
4. Add a loader guard so unsupported Hamiltonian families fail loudly.
5. Add unit-style numerical checks:
   - Hermiticity for random `k`;
   - `E(k) = E(-k)` where symmetry requires it;
   - gauge/sign-flip invariance of spectra;
   - chemical-potential solve at filling 1.5;
   - reduction to nearest-neighbor-like limits when remote hoppings are set to
     zero.

Deliverables:

- `models/PRB2023_MULTIHOP_CONVENTION.md`
- `scripts/run_prb2023_multihop_checks.py`
- `results/prb2023_multihop_validation.csv`
- `notes/PRB1_MULTIHOP_IMPLEMENTATION_REPORT.md`

Pass gate:

- all symmetry and gauge checks pass at numerical precision;
- phase-twist stiffness can be computed for the multihop anchor without
  convention warnings.

### Phase PRB-2: Multihop Sensitivity Cross-Check

Goal:

- test whether the Phase 3 mechanism survives when remote hoppings and
  interlayer neighbor terms are included.

Important limitation:

- PRB 2023 Table I is not a 0-to-50 GPa endpoint pair. It should not be used as
  a second pressure path unless the paper provides pressure-dependent
  parameters. Use it as a structural Hamiltonian cross-check and local
  sensitivity test.

Tasks:

1. Compute baseline `D_phase_twist` for the multihop model at filling 1.5.
2. Run single-axis local sensitivity scans around the PRB 2023 anchor:
   - dominant in-plane `t1_xx`;
   - interorbital `t1_xz`;
   - dominant interlayer `t0z_zz`;
   - crystal-field splitting from onsite difference;
   - selected remote hoppings, grouped rather than one by one.
3. Run filling dependence at `1.35`, `1.50`, and `1.65`.
4. Compare signs and ranking with the NN Phase 3 result:
   - `t_xx` remains positive and large;
   - `x-z` hybridization remains positive or mechanistically important;
   - interlayer `dz2` term remains conditional rather than monotonic.
5. If the ranking changes, classify the change:
   - remote-hopping effect;
   - Fermi-surface topology effect;
   - crystal-field/band-placement effect;
   - sign-convention or gauge artifact.

Deliverables:

- `results/prb2023_multihop_sensitivity_v1.csv`
- `figures/prb2023_multihop_crosscheck_v1.png`
- `notes/PRB2_MULTIHOP_CROSSCHECK_REPORT.md`

Pass gate for PRB Regular Article:

- the main conclusion survives qualitatively, or the multihop model explains a
  controlled and interesting boundary to the NN result.

Pass gate for PRB Letter:

- the multihop cross-check strongly confirms the mechanism with a compact,
  visually clear figure.

### Phase PRB-3: Convention and Robustness Stress Tests

Goal:

- eliminate avoidable numerical objections.

Tasks:

1. Repeat phase-gradient step tests for the multihop anchor:
   - `q = 0.01`, `0.005`, `0.0025`.
2. Run offset/k-mesh tests:
   - `nk = 32`, `48`, `64`;
   - five offsets for final tables.
3. Run gap-amplitude sensitivity:
   - `Delta0 = 0.005`, `0.01`, `0.02 eV`.
4. Confirm target filling accuracy:
   - maximum filling error below `1e-7`.
5. Keep `phase1_plus` only as diagnostic:
   - do not use it as the physical total stiffness;
   - do not report a calibrated geometric fraction unless a new derivation is
     added.

Deliverables:

- `results/prb_multihop_convention_stress_tests.csv`
- `figures/prb_convention_stress_tests.png`
- `notes/PRB3_NUMERICAL_ROBUSTNESS_REPORT.md`

Pass gate:

- the sign/ranking conclusions are unchanged within reasonable numerical
  uncertainty.

### Phase PRB-4: Pairing-Channel Scope Control

Goal:

- make the paper robust without turning it into an uncontrolled pairing survey.

Tasks:

1. Keep `mirror_s_pm` as the main channel.
2. Use `orbital_selective_s` to test whether larger `dz2` pairing weight
   overturns the conclusion.
3. Treat `d_x2_y2` as appendix/future work unless it passes a dedicated
   convention check.
4. State that the gap is imposed, not self-consistently computed.

Deliverables:

- `results/prb_pairing_scope_checks.csv`
- `notes/PRB4_PAIRING_SCOPE_REPORT.md`

Pass gate:

- no main claim depends on an unvalidated pairing channel.

### Phase PRB-5: Manuscript Figure Architecture

Goal:

- align figures with PRB readability and referee expectations.

Candidate main figures:

1. Model and convention:
   - bilayer two-orbital schematic;
   - `D_phase_twist` benchmark and phase-gradient convention.
2. NN pressure-path result:
   - `tperp_only` contrast;
   - coupled 0-to-50 GPa endpoint path.
3. Attribution:
   - endpoint contributions for `t_xx`, `t_xz`, `tperp`, `epsilon_x`, and
     `all_coupled`.
4. Robustness:
   - filling dependence;
   - `eta_z` check.
5. Multihop cross-check:
   - PRB 2023 Table I local sensitivities;
   - comparison with NN mechanism.

Supplemental figures:

- full k-mesh/offset convergence;
- phase-gradient step sensitivity;
- gauge convention checks;
- full parameter ledger.

Figure rules from PRB contributor guidance:

- prepare figures for journal column widths;
- make captions self-contained;
- avoid putting explanatory text inside the figure when it belongs in the
  caption;
- use clear axis units and readable lettering.

Source:

- https://journals.aps.org/prb/info/infoB.html

### Phase PRB-6: Manuscript Claim Discipline

Goal:

- make the paper sound like PRB physics, not a data-mining note.

Allowed central claim:

```text
Pressure-like enhancement of phase stiffness in a literature-anchored bilayer
nickelate model is a multi-axis band-structure effect dominated by in-plane
kinetic energy and x-z hybridization, while isolated interlayer dz2 hopping is
conditional on filling and band placement.
```

Allowed method claim:

```text
Band-basis current splitting from the MATBG superfluid-weight literature can
be transferred to bilayer nickelate tight-binding models as a diagnostic, but
the physical lattice stiffness is more safely fixed by phase-twist curvature.
```

Prohibited or unsafe claims:

- direct prediction of experimental `T_c`;
- proof that interlayer pairing is unimportant in real nickelates;
- calibrated physical geometric fraction from `phase1_plus`;
- material-specific oxygen/substrate/strain guidance without adding data;
- pressure-path claims from PRB 2023 Table I unless pressure-dependent
  parameters are available.

## 4. PRB Submission Strategy

### Conservative Track: Regular Article

Use this track if:

- multihop cross-check is complete;
- numerical robustness checks pass;
- the article needs detailed Methods and Supplemental Material.

Likely title style:

```text
Phase-stiffness attribution in bilayer nickelate tight-binding models
```

### Stretch Track: Letter

Use this track only if:

- arXiv:2604.05994 is accepted and can be cited as the published method source;
- multihop cross-check confirms the core claim cleanly;
- the story can be told in four figures and under 4500 words;
- the cover letter can justify why rapid, short-format publication is needed.

Likely title style:

```text
Interlayer hopping is not the dominant phase-stiffness axis in bilayer nickelates
```

## 5. Cover Letter Preparation

The PRB cover letter should include:

1. Context:
   - bilayer nickelates, pressure-enhanced superconductivity, interlayer
     hybridization narrative.
2. Advance:
   - a phase-stiffness attribution workflow combining phase-twist stiffness and
     band-basis diagnostics.
3. Key finding:
   - interlayer hopping alone is conditional and not the dominant positive
     stiffness axis in the tested literature-anchored models.
4. Relationship to arXiv:2604.05994:
   - this work transfers the current-splitting idea to a different lattice
     model and identifies where the lattice convention must differ.
5. Data/code availability:
   - state that derived CSVs, scripts, and figures are available in the
     repository.

APS guidance notes that the cover letter should explain context, significance,
submission history, and referee suggestions:

- https://journals.aps.org/prb/authors

## 6. Go / No-Go Criteria

Go for PRB Regular Article if:

- PRB 2023 multihop implementation passes validation;
- NN and multihop models agree qualitatively on the central mechanism, or the
  difference yields a clear, controlled physical boundary;
- phase-gradient convention checks remain stable;
- the paper avoids `T_c` and calibrated-geometric-fraction overclaims.

Go for PRB Letter if:

- all Regular Article criteria pass;
- the result is visually compact and strongly counterintuitive;
- the method-source paper is accepted or otherwise stable enough to cite
  cleanly;
- the manuscript can stay within 4500 words without hiding key caveats.

Do not submit to PRB yet if:

- multihop signs are ambiguous;
- remote hoppings reverse the conclusion without a physical explanation;
- figures rely on legacy geometric-fraction plots;
- pairing-channel conclusions depend on unvalidated `d_x2_y2` calculations.

## 7. Recommended Immediate Next Work

Start with:

```text
Phase PRB-1: PRB 2023 Table I multihop convention memo and implementation.
```

This is the highest-leverage addition because it directly addresses the most
predictable PRB referee critique of the current nearest-neighbor model.
