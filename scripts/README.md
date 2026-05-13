# Scripts

Future implementation files should live here.

Current files:

- `nickelate_sw_model.py`: nearest-neighbor and PRB 2023 multihop Hamiltonians,
  derivatives, BdG, current split.
- `run_single_point.py`: smoke-test calculation.
- `run_phase2_qc.py`: k-mesh, gauge, decoupled-limit, and one-band BCS validation.
- `plot_qc_kmesh.py`: Phase 2 k-mesh convergence plot.
- `run_phase2b_convention.py`: phase-twist convention, offset averaging, and phase-gradient-step checks.
- `plot_phase2b_convention.py`: Phase 2b convention and phase-twist QC plot.
- `run_phase3_tperp_scan.py`: first interlayer `d_z2` hopping scan.
- `plot_phase3_tperp_scan.py`: Phase 3 first scan figure.
- `run_phase3_pressure_path_scan.py`: coupled 0-50 GPa pressure-like parameter-path scan.
- `plot_phase3_pressure_path.py`: Phase 3b pressure-path figure.
- `run_phase3_parameter_attribution.py`: one-parameter-group-at-a-time Phase 3c attribution scan.
- `plot_phase3_parameter_attribution.py`: Phase 3c attribution figure.
- `run_phase3_filling_dependence.py`: Phase 3d filling-dependent attribution scan.
- `plot_phase3_filling_dependence.py`: Phase 3d filling-dependence figure.
- `run_phase3_epsilon_tperp_heatmap.py`: Phase 3e epsilon/tperp heat-map scan.
- `plot_phase3_epsilon_tperp_heatmap.py`: Phase 3e heat-map figure.
- `run_phase3_eta_z_scan.py`: Phase 3f orbital-selective gap-amplitude scan.
- `plot_phase3_eta_z_scan.py`: Phase 3f eta-z scan figure.
- `run_prb2023_multihop_checks.py`: Phase PRB-1 validation for the PRB 2023
  Table I multihop Hamiltonian.
- `run_prb2023_multihop_sensitivity.py`: Phase PRB-2 local sensitivity scan
  around the PRB 2023 Table I multihop anchor.
- `plot_prb2023_multihop_sensitivity.py`: Phase PRB-2 sensitivity figure.
- `run_prb2023_multihop_robustness.py`: Phase PRB-3 `nk`, offset, `q`, and
  `Delta0` robustness tests for the PRB 2023 multihop anchor.
- `plot_prb2023_multihop_robustness.py`: Phase PRB-3 robustness figure.
- `plot_prb2023_multihop_remote_split.py`: supplemental split of the PRB-2
  remote group into in-plane remote and subleading interlayer terms.

Planned next files:

- `freeze_theory_dataset_v1.py`: copy current scripts/results/figures/notes into a stable versioned snapshot.

Every script should write outputs under `../results/` and figures under `../figures/`.
