# Literature and Parameter Sources

**Created:** 2026-05-12  
**Purpose:** identify the source papers and local files for the lightweight superfluid-weight theory project.

**Audit note, 2026-05-13:** this note was migrated from the parent research
folder. Paths below now refer to the standalone repository. Full-text files
and source archives are local working material under `private_literature/` and
are intentionally excluded from git.

## 1. Method Source

| Source | Role | Local files |
|---|---|---|
| arXiv:2604.05994, *Band-basis decomposition of superfluid weight in magic-angle twisted bilayer graphene* | Method template for band-basis current splitting; after Phase 2b this is diagnostic rather than the primary total-stiffness convention | `private_literature/arxiv_2604_05994/2604.05994.pdf`; `private_literature/arxiv_2604_05994/source/MATBG_superfluid_weight_PRB.tex`; `docs/method_transfer/ARXIV_2604_05994_SUPERFLUID_WEIGHT_METHOD_TRANSFER_TO_NICKELATES.md` |

Key transfer rule:

```text
Use the band-basis intra/inter current split, but adapt the response formula to a lattice model with a nonzero diamagnetic term.
```

## 2. Bilayer Nickelate Model Sources Already Tracked Locally

| Local source id | Status | Use in this project | Current numeric clue |
|---|---|---|---|
| `npj_2024_bilayer_two_orbital_tj` | peer-reviewed | Primary two-orbital bilayer pairing-model anchor | `J_perp = 2 J_parallel = 0.18 eV` in the tracked extraction table. |
| `prl_2024_interlayer_coupling_driven` | peer-reviewed | Interlayer-coupling and pressure-axis model prior | realistic ratio estimate near `J_perp/J_parallel ~ 1.75`; scans `1`, `1.5`, `2`. |
| `prb_2024_two_orbital_model` | peer-reviewed | Cross-check for orbital-resolved bilayer model assumptions | listed as bilayer two-orbital model source in local queue. |
| `cpl_2026_superexchanges_thin_film` | peer-reviewed | Thin-film superexchange and strain-sensitive anchor | `J_perp/J_parallel ~ 1.25-1.34` across U scan. |
| `commphys_2024_mixd_bec_bcs_crossover` | peer-reviewed | Energy-scale and mixed-dimensional sensitivity context | `J_perp ~ 0.3 eV`, `t_parallel/J_perp ~ 0.7-1.5`. |

Local tables:

- `data_literature/jperp_theory_mining/jperp_source_queue.csv`
- `data_literature/jperp_theory_mining/jperp_extracted_values.csv`

## 3. Experimental / Spectroscopic Motivation Sources

| Local record | Use |
|---|---|
| parent-project daily note, 2026-04-17, Zhang nickelate interlayer item | Motivates interlayer `d_z2-p_z-d_z2` coherence as a superconductivity-enabling channel. |
| `sclib_nickelate_paper_metadata_raw.csv` record for arXiv:2604.14701 | Reports interlayer hybridization enabling superconductivity in bilayer nickelate films. |
| `sclib_nickelate_paper_metadata_raw.csv` record for arXiv:2604.08430 | Reports 3D electronic structure and finite `d_z2`-derived dispersion in superconducting bilayer films. |

These sources motivate the parameter scans but should not be used as direct numerical tight-binding parameter sets unless the paper reports extractable values.

## 4. Required Phase 0 Extraction

Create:

```text
references/parameter_ledger_v1.csv
models/model_parameter_sets_v1.json
```

**Phase 0 status:** complete for first implementation as of 2026-05-12.

Created files:

- `parameter_ledger_v1.csv`
- `../models/model_parameter_sets_v1.json`
- `../notes/PHASE0_PARAMETER_LEDGER.md`

Additional local source archive:

- `private_literature/npj_2026_interlayer_pairing/s41535-026-00849-9.pdf`
- `private_literature/prb_2023_two_orbital_tb/PhysRevB.108.214522.pdf`

Minimum columns for `parameter_ledger_v1.csv`:

```text
source_id
doi_or_arxiv
publication_status
material
sample_context
model_type
orbital_basis
parameter_name
parameter_value
parameter_unit
source_location
use_in_project
confidence
notes
```

Minimum model parameter sets:

1. `dimensionless_smoke_test`
2. `peer_reviewed_pressure_like`
3. `peer_reviewed_thin_film_like`
4. `weak_interlayer_control`
5. `strong_interlayer_control`

## 5. Citation/Claim Discipline

For the future manuscript:

- cite arXiv:2604.05994 for the band-basis current-splitting method;
- cite the selected bilayer nickelate model papers for Hamiltonian and parameter choices;
- cite film spectroscopy papers only for motivation unless they provide numerical model parameters;
- do not present the tight-binding scan as a direct `T_c` prediction;
- describe `t_perp_z`, `delta_cf`, and filling as controlled proxies.
