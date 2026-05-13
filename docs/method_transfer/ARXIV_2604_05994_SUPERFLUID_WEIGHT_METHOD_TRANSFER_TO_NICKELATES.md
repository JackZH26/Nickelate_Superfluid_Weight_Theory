# Method Transfer Note: Superfluid-Weight Decomposition from arXiv:2604.05994 to Nickelates

**Created:** 2026-05-12  
**Source paper:** arXiv:2604.05994, *Band-basis decomposition of superfluid weight in magic-angle twisted bilayer graphene: Quantifying geometric and conventional contributions*  
**Source URL:** https://arxiv.org/abs/2604.05994  
**Local working archive:** `private_literature/arxiv_2604_05994/`
**Related local memo:** `private_literature/arxiv_2604_05994/nickelates-superfluid-weight-decomposition.md`

**Audit note, 2026-05-13:** this document is a Phase 0 method-transfer note.
After Phase 2b, the primary lattice stiffness convention is
`D_phase_twist`; the band-basis `phase1_plus` split is retained only as a
diagnostic unless explicitly recalibrated.

## 1. Source Paper Summary

The paper decomposes the superfluid weight `Ds` of magic-angle twisted bilayer graphene into:

```text
Ds = Ds_conv + Ds_geom + Ds_cross
```

where:

- `Ds_conv` is the conventional intraband contribution from band velocities.
- `Ds_geom` is the interband-coherence contribution tied to Berry connection / quantum metric.
- `Ds_cross` is the interference term between intraband and interband current channels.

The normal-state Hamiltonian is diagonalized at each k:

```text
H(k) = U(k) epsilon(k) U†(k)
```

The velocity operator is then decomposed in the band basis:

```text
v_x^band = U† (dH/dk_x) U
         = v_x^intra + v_x^inter
```

with:

```text
[v_x^intra]_nn = d epsilon_n / dk_x
[v_x^inter]_nm = (epsilon_n - epsilon_m) A^x_nm
```

This splitting is inserted into a BdG/Kubo superfluid-weight calculation.

## 2. Key Numerical Claims from arXiv:2604.05994

For MATBG:

- Flat-band subspace: geometric contribution is about `22-26%` of `Ds`.
- Including remote bands: geometric fraction rises to about `55-58%`.
- The conventional part converges quickly when more bands are included.
- Additional remote-band contribution enters mainly through interband coherence.
- Cross terms are negligible for symmetric pairing channels.
- The geometric fraction peaks near fillings where MATBG superconductivity is strongest.

## 3. Relationship to the Current Nickelate Project

### 3.1 Overlap

The overlap is conceptual and mechanistic, not database-operational.

| Dimension | Current nickelate five-axis project | arXiv:2604.05994 method | Overlap |
|---|---|---|---|
| Main object | Paper-level superconducting nickelate data | Model Hamiltonian superfluid weight | Partial |
| Core variable | Tc, pressure, strain, oxygen, rare-earth chemistry, Jperp evidence | `Ds_conv`, `Ds_geom`, `Ds_cross` | Mechanism-level |
| Central mechanism | RP bilayer/interlayer exchange and hybridization | Interband coherence / quantum metric | Strong conceptual overlap |
| Data source | SCLib + literature reconciliation | Tight-binding/continuum model | Different |
| Computation cost | Low to moderate | Low to moderate if model Hamiltonian is available | Feasible |
| Role in current paper | Main empirical result | Optional theory companion | Supportive, not required |

The strongest connection is the current project's `Jperp / interlayer hybridization` axis. In bilayer nickelates, pressure and rare-earth chemical pressure likely change the `d_z2-p_z-d_z2` channel, which could also modify interband Berry-connection matrix elements and therefore the geometric part of the superfluid weight.

### 3.2 Difference from QE/EPW Plan

This method is much lighter than QE/EPW.

It does not require:

- structural relaxation;
- phonons;
- electron-phonon coupling;
- large supercells;
- high CPU pressure.

It does require:

- an explicit tight-binding or downfolded multiorbital Hamiltonian `H(k)`;
- pairing matrix assumptions;
- k-space diagonalization;
- BdG/Kubo implementation;
- careful gauge and k-mesh handling.

Therefore, this can be done as a Python/NumPy theoretical model project, not as a heavy first-principles workflow.

## 4. Can the Method Be Applied to Nickelates?

Yes, but only to a reduced model, not directly to the current SCLib paper-level table.

The best target is not all nickelates. The best first target is:

```text
La3Ni2O7 / La2PrNi2O7 bilayer RP n=2 tight-binding model
```

The reason is that the nickelate route most aligned with the method is the RP bilayer route, where the key physics is interlayer `d_z2-p_z-d_z2` hybridization and interlayer exchange.

## 5. Proposed Nickelate Theory Subproject

### 5.1 Candidate Title

**Geometric and Conventional Contributions to the Superfluid Weight of Bilayer Nickelates**

Alternative:

**Interlayer-Hybridization-Driven Quantum Geometry in Bilayer Nickelate Superconductivity**

### 5.2 First Model

Start from a minimal bilayer two-orbital model:

- Ni `d_x2-y2`
- Ni `d_z2`
- two layers
- interlayer `d_z2-d_z2` hopping through apical oxygen
- optional oxygen-mediated effective hopping already absorbed into model parameters

The minimal Hamiltonian should include:

```text
epsilon_x(k)
epsilon_z(k)
hybridization_xz(k)
t_perp_z
chemical_potential mu
```

Pressure proxy:

```text
t_perp_z increases under pressure
```

Rare-earth chemical pressure proxy:

```text
increase t_perp_z
modify crystal-field splitting delta_e = epsilon_z - epsilon_x
modify bandwidths
```

Strain proxy:

```text
change in-plane hopping and crystal-field splitting
```

### 5.3 Pairing Channels to Test

Use three pairing assumptions:

1. `s_pm_interlayer`
   - sign change between bonding and antibonding or layer-related sectors;
   - closest to interlayer pairing narratives.

2. `d_x2_y2`
   - cuprate-like comparison.

3. `orbital_selective_s`
   - stronger gap on `d_z2` or interlayer channel;
   - useful as a mechanism stress test.

### 5.4 Key Scans

| Scan | Range | Purpose |
|---|---|---|
| `t_perp_z` | low to high | pressure / interlayer coupling axis |
| `delta_e_z_minus_x` | negative to positive | orbital splitting / rare-earth chemical pressure |
| `mu` | hole/electron filling around relevant bands | doping/filling axis |
| `Delta0` | small gap range | check fraction stability |
| `n_keep` | 2, 4, all model bands | check remote-band / orbital contribution |
| pairing channel | three channels above | test symmetry dependence |

### 5.5 Required Outputs

For each parameter point:

```text
Ds_total
Ds_conv
Ds_geom
Ds_cross
geom_fraction = Ds_geom / Ds_total
enhancement = Ds_total / Ds_conv
integrated_quantum_metric
bandwidth_near_EF
orbital_weights_near_EF
```

For direct connection to the current five-axis paper:

```text
geom_fraction_vs_t_perp_z
geom_fraction_vs_pressure_proxy
geom_fraction_vs_rare_earth_proxy
geom_fraction_vs_pairing_symmetry
geom_fraction_vs_route_label
```

## 6. Expected Scientific Payoff

The method could answer a new question not covered by the current database paper:

> If interlayer hybridization is central to RP nickelate superconductivity, does it enhance Tc only through exchange/pairing strength, or also through geometric superfluid weight?

Possible outcomes:

### Outcome A: Strong geometric contribution

If `Ds_geom / Ds_total` is large and grows with `t_perp_z`, this supports a new mechanism layer:

```text
pressure / rare-earth chemistry
→ stronger interlayer hybridization
→ larger quantum metric / interband coherence
→ enhanced superfluid stiffness
```

This would be highly publishable as a theory companion to the five-axis map.

### Outcome B: Weak geometric contribution

If `Ds_geom` is small, then interlayer coupling likely matters mainly through exchange/pairing and band reconstruction, not geometric stiffness.

This is still useful, because it narrows the interpretation of the Jperp axis.

### Outcome C: Strong pairing-symmetry dependence

If `Ds_geom` changes strongly between `s_pm`, `d`, and orbital-selective gaps, then superfluid-weight decomposition could become a diagnostic for pairing symmetry in bilayer nickelates.

## 7. Fit with Current Research Direction

### Recommended Classification

This should not replace the current main paper.

Classify it as:

```text
Future / parallel theory subproject
```

or:

```text
Optional Section 7 mechanism outlook if quick minimal-model results are obtained
```

### Why Not Mainline Now?

The current paper is already coherent as:

- data curation;
- evidence grading;
- route-stratified analysis;
- underidentification result;
- literature mechanism synthesis.

Adding a new BdG/geometric-superfluid model would change the paper type and could delay writing.

### Best Integration Point

Use it in the current manuscript as an outlook paragraph:

> The same interlayer-hybridization axis that appears in the route-stratified data map naturally suggests a band-geometric superfluid-stiffness analysis. A future tight-binding BdG calculation could decompose bilayer-nickelate superfluid weight into conventional and geometric parts as a function of pressure-enhanced interlayer hopping.

## 8. Feasibility Assessment

| Requirement | Difficulty | Comment |
|---|---:|---|
| Minimal two-orbital bilayer Hamiltonian | Medium | Can be assembled from literature parameters. |
| BdG implementation | Medium | Similar to arXiv:2604.05994; Python feasible. |
| Berry connection / band-basis current | Medium-high | Needs gauge-stable numerical derivatives. |
| Full material specificity | High | Needs DFT/Wannier parameters; not needed for first model. |
| Comparison to experiment | Medium | Use qualitative pressure/filling trends, not direct Tc. |
| CPU load | Low-medium | Much lighter than QE/EPW. |

## 9. Recommended Action

Do not merge this into the active data-paper workflow immediately.

Recommended path:

1. Finish current five-axis data paper first.
2. In parallel, create a small `theory_superfluid_weight_nickelates/` sandbox.
3. Implement a minimal bilayer two-orbital model.
4. Reproduce the decomposition algorithm on that model.
5. Generate one pilot figure:

```text
Ds_geom / Ds_total vs t_perp_z
```

6. If the result is strong, promote it to a second paper or a companion theoretical note.

## 10. Bottom Line

The overlap with the current research direction is real but one level deeper:

- Current project: identifies `interlayer coupling / Jperp / RP bilayer route` as a key axis from data and literature.
- arXiv:2604.05994 method: provides a way to ask whether that interlayer axis also enhances superfluid stiffness through quantum geometry.

This is a promising theory extension, but it should be framed as a **separate or follow-up project**, not as a replacement for the current data-driven nickelate paper.
