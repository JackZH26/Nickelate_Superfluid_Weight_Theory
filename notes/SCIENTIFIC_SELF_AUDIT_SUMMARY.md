# Scientific Self-Audit Summary

**Created:** 2026-05-13  
**Status:** complete for pre-outline decision

## What Was Checked

I audited the standalone repository along six axes:

1. repository integrity and public-release hygiene;
2. model convention and numerical benchmarks;
3. parameter provenance;
4. claim-to-data traceability;
5. figure suitability;
6. allowed and prohibited manuscript claims.

Detailed files:

- `docs/SCIENTIFIC_AUDIT_PLAN.md`
- `docs/REPRODUCIBILITY_CHECKLIST.md`
- `notes/AUDIT_FINDINGS_AND_CLAIM_TRACEABILITY.md`

## Main Scientific Decision

The project can proceed to a manuscript outline, but the paper should be framed
as a lightweight model-mechanism study.

The defensible core claim is:

```text
In the present literature-anchored bilayer two-orbital model, pressure-like
enhancement of phase stiffness is mainly controlled by in-plane kinetic energy
and x-z hybridization, while the isolated interlayer dz2 hopping contribution
is filling-sensitive and not the dominant positive axis.
```

## What Should Not Be Claimed

Do not claim:

- direct prediction of experimental `T_c`;
- calibrated physical geometric fraction from `phase1_plus`;
- proof that interlayer pairing is unimportant in real nickelates;
- material-specific guidance for oxygen, substrate, or strain without adding
  external data or first-principles validation;
- PRB 2023 multihop-model confirmation before implementing that Hamiltonian.

## Highest-Value Next Step

Draft the manuscript framework around four audited figures:

1. convention and benchmark figure from Phase 2b;
2. pressure path and `tperp` contrast;
3. endpoint parameter attribution;
4. filling and `eta_z` robustness.

The Methods section should be written before the Introduction becomes too
ambitious, because the paper's credibility depends on keeping the convention,
pairing probes, and attribution logic precise.
