# Model Specification: Bilayer Two-Orbital Nickelate Superfluid Weight

**Created:** 2026-05-12  
**Purpose:** define the first implementable tight-binding model and the arXiv:2604.05994-style current decomposition.

## 1. Normal-State Basis

Use one spin block first. Spin degeneracy can be restored by an overall factor if spin-orbit coupling is absent.

```text
Psi_k = (
  c_{1,x,k},
  c_{1,z,k},
  c_{2,x,k},
  c_{2,z,k}
)^T

x = Ni d_x2-y2
z = Ni d_z2
1,2 = bilayer index
```

The normal Hamiltonian is:

```text
H0(k) = [ H_layer(k)   H_perp(k)  ]
        [ H_perp(k)^T H_layer(k)  ]
```

with:

```text
H_layer(k) = [ eps_x(k)   V_xz(k)  ]
             [ V_xz(k)   eps_z(k)  ]

H_perp(k)  = [ t_perp_x(k)    t_perp_xz(k) ]
             [ t_perp_xz(k)   t_perp_z(k)  ]
```

The minimal first-pass model may set:

```text
t_perp_x = 0
t_perp_xz = 0
t_perp_z(k) = constant t_perp_z
```

## 2. In-Plane Dispersion

Use lattice units `a = 1` and:

```text
c_x = cos(k_x)
c_y = cos(k_y)
c_2x = cos(2 k_x)
c_2y = cos(2 k_y)
```

First-pass dispersions:

```text
eps_x(k) =
  e_x
  - 2 t_x  (c_x + c_y)
  - 4 t_xp c_x c_y
  - 2 t_xpp (c_2x + c_2y)
  - mu

eps_z(k) =
  e_z
  - 2 t_z  (c_x + c_y)
  - 4 t_zp c_x c_y
  - 2 t_zpp (c_2x + c_2y)
  - mu

V_xz(k) = 2 t_xz (c_x - c_y)
```

The crystal-field parameter is:

```text
delta_cf = e_z - e_x
```

## 3. Mirror Basis Diagnostics

Because the bilayer is symmetric in the first model, define mirror-even and mirror-odd combinations:

```text
c_{+,alpha} = (c_{1,alpha} + c_{2,alpha}) / sqrt(2)
c_{-,alpha} = (c_{1,alpha} - c_{2,alpha}) / sqrt(2)
```

This gives:

```text
H_+(k) = H_layer(k) + H_perp(k)
H_-(k) = H_layer(k) - H_perp(k)
```

Diagnostics:

- mirror splitting near the Fermi level;
- `d_z2` weight on Fermi-surface sheets;
- interband velocity matrix elements between mirror sectors.

## 4. Pairing Probes

The first version should treat pairing channels as controlled probes, not as established microscopic facts.

### 4.1 Mirror `s_pm`

Sign change between mirror-even and mirror-odd sectors:

```text
Delta_+(k) = +Delta0
Delta_-(k) = -Delta0
```

This is the closest simple proxy for bilayer bonding-antibonding sign reversal.

### 4.2 `d_x2-y2`

Cuprate-like comparison:

```text
Delta_d(k) = Delta0 * (cos(k_x) - cos(k_y)) / 2
```

### 4.3 Orbital-Selective `s`

Different gap amplitude on `d_x2-y2` and `d_z2`:

```text
Delta_x = Delta0
Delta_z = eta_z * Delta0
```

Scan:

```text
eta_z in {0.25, 0.5, 1.0, 2.0}
```

## 5. Band-Basis Current Decomposition

For each k point, diagonalize:

```text
H0(k) U(k) = U(k) epsilon(k)
```

Compute normal-state velocity:

```text
v_mu(k) = dH0(k) / dk_mu
```

Transform to the normal-band basis:

```text
v_mu_band(k) = U(k)^\dagger v_mu(k) U(k)
```

Split:

```text
v_mu_intra(k) = diag(v_mu_band(k))
v_mu_inter(k) = v_mu_band(k) - v_mu_intra(k)
```

This avoids direct finite-difference Berry-connection gauges; the off-diagonal current is equivalent to:

```text
[v_mu_inter]_{nm} = [epsilon_m(k) - epsilon_n(k)] <u_n(k)| d_mu u_m(k)>
```

up to the sign convention used for the Berry connection.

## 6. BdG Construction

Build:

```text
H_BdG(k) = [ H0(k)              Delta(k)        ]
           [ Delta(k)^\dagger  -H0^T(-k)       ]
```

The BdG current operator is:

```text
J_mu(k) = [ v_mu(k)       0             ]
          [ 0            -v_mu^T(-k)    ]
```

For channel decomposition, the clean first implementation should work in the normal-band basis:

```text
h_band(k) = epsilon(k)
Delta_band(k) = U(k)^\dagger Delta_orb(k) U^*(-k)
J_mu_intra/inter(k) = Nambu lift of v_mu_intra/inter(k)
```

The full-current result should also be computed in the original orbital basis as a cross-check. The two totals must agree within numerical tolerance.

At zero temperature, use the BdG eigenbasis Kubo sum with a small degeneracy-safe tolerance:

```text
D_para^{ab} ~ sum_{k,m,n} [f(E_m) - f(E_n)] / [E_m - E_n]
              * <m|J_a|n><n|J_b|m>
```

The exact sign convention should be fixed once in code and then verified by the channel-sum and diamagnetic-sum rules.

## 7. Lattice Diamagnetic Term

Unlike the arXiv:2604.05994 continuum model, a lattice tight-binding model has:

```text
K_munu(k) = d^2 H0(k) / dk_mu dk_nu
```

Therefore the first implementation must compute:

```text
D_s,total = D_dia + D_para(full, full)
```

and the channel split should be reported as:

```text
D_s,conv  = D_dia + D_para(intra, intra)
D_s,geom  = D_para(inter, inter)
D_s,cross = D_para(intra, inter) + D_para(inter, intra)
```

Every output table must also include `D_dia` separately, so the convention remains transparent.

### Phase 2b Convention Update

After Phase 2b validation, the primary total stiffness for this lattice model is:

```text
D_phase_twist = [E(+q) + E(-q) - 2 E(0)] / q^2
```

where `E(q)` is the BdG ground-state energy under a uniform pair phase gradient. The finite phase gradient is implemented as:

```text
electron sector:       h(k + q/2)
time-reversed partner: h(-k + q/2)
```

The band-basis current decomposition is retained as a diagnostic channel split:

```text
D_phase1_plus_conv
D_phase1_plus_geom
D_phase1_plus_cross
```

but `D_phase1_plus_geom / D_phase1_plus_total` should not be described as the final physical geometric fraction until it is calibrated against the phase-twist total.

## 8. Required Output Columns

Each scan row should include:

```text
run_id
parameter_set_id
kmesh
pairing_channel
mu
Delta0
delta_cf
t_x
t_z
t_xz
t_perp_z
Dxx_total
Dxx_dia
Dxx_conv
Dxx_geom
Dxx_cross
Dyy_total
Dyy_dia
Dyy_conv
Dyy_geom
Dyy_cross
geom_fraction_x
geom_fraction_y
cross_fraction_x
cross_fraction_y
orbital_weight_z_near_EF
mirror_splitting_near_EF
bandwidth_near_EF
qc_channel_sum_error
qc_symmetry_error
```

## 9. Validation Rules

Before interpretation:

1. Channel sum:

```text
abs(D_total - D_conv - D_geom - D_cross) / max(abs(D_total), eps) < 1e-6
```

2. Tetragonal symmetry:

```text
abs(Dxx_total - Dyy_total) / max(abs(Dxx_total), eps) < tolerance
```

3. k-mesh convergence:

```text
geom_fraction changes by less than 2 percentage points between final two meshes
```

4. Decoupled limit:

```text
t_perp_z = 0 and t_xz = 0 should strongly suppress interlayer-driven geometric structure
```

5. Gauge stability:

Random phase rotations of normal eigenvectors must not change reported observables.

## 10. First Parameter Sets

Use dimensionless parameters for smoke tests:

```text
baseline:
  t_x = 1.00
  t_xp = -0.25
  t_xpp = 0.10
  t_z = 0.35
  t_zp = -0.08
  t_zpp = 0.03
  t_xz = 0.25
  delta_cf = 0.50
  t_perp_z = 0.50
```

Then replace or bracket these with literature-derived sets in Phase 0. The smoke-test set is not a manuscript parameter set.
