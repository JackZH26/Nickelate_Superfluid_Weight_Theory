# Literature Sources

This file records literature dependencies for the standalone repository.  Full
text working copies are kept under `private_literature/`, which is not tracked
by git.

## Method Source

- arXiv:2604.05994
- Local working archive: `private_literature/arxiv_2604_05994/`
- Project note: `docs/method_transfer/ARXIV_2604_05994_SUPERFLUID_WEIGHT_METHOD_TRANSFER_TO_NICKELATES.md`

## Nickelate Tight-Binding / Parameter Sources

- npj Quantum Materials 2026 interlayer-pairing source
  - DOI recorded in `models/model_parameter_sets_v1.json`
  - Local working archive: `private_literature/npj_2026_interlayer_pairing/`

- PRB 2023 two-orbital tight-binding source
  - DOI recorded in `models/model_parameter_sets_v1.json`
  - Local working archive: `private_literature/prb_2023_two_orbital_tb/`

- Nat. Commun. 2024 pressure-dependent endpoint parameters
  - Parameter values encoded in `models/model_parameter_sets_v1.json`
  - Phase 3b/3c/3d/3e/3f scans use the 0 GPa and 50 GPa endpoints.

## Parameter Ledger

The compact parameter table is:

```text
references/parameter_ledger_v1.csv
```

The model parameter JSON is:

```text
models/model_parameter_sets_v1.json
```

## Jperp/Theory-Mining Context

Small derived tables are tracked under:

```text
data_literature/jperp_theory_mining/
```

Full-text working copies for those rows are kept locally under:

```text
private_literature/jperp_theory_mining/full_text/
```

## Public Release Guidance

Do not publish full-text PDFs or source archives unless redistribution rights
are explicitly clear.  The code, derived parameter tables, generated results,
and original analysis notes are the public-facing core of this repository.
