# Homogenising baryon-fraction measurements

Two measurements can be compared only once five conventions match. In order of
how big the effect usually is:

| # | Convention | Typical size of the effect | Handled by |
|---|------------|----------------------------|------------|
| 1 | **Mass proxy**: hydrostatic vs. lensing vs. scaling relation | hydrostatic bias $b=0.2$ shifts $M_{500}$ by **+37%** and $f_{\rm gas}$ by **−17%** | `apply_hse_bias(b)`, `filter(mass_proxy=…)` |
| 2 | **Overdensity / aperture**: $r_{2500c}$, $r_{500c}$, $r_{200c}$, $r_{200m}$, shells | $M_{200c}/M_{500c}=1.38$–$1.63$; $f_{\rm gas}(<r_{200})/f_{\rm gas}(<r_{500}) = 1.13$ ($\eta=0.3$) to 1.5 ($\eta=1$) | `to_delta(…, eta_gas=…, f_bcg=…)` |
| 3 | **Stellar IMF** | Salpeter → Chabrier: **×0.63** | `to_imf("chabrier")` |
| 4 | **Assumed cosmology** (mostly $h$) | $h$ 0.70 → 0.677: $M\times1.03$, $f_{\rm gas}\times1.05$, $f_\star\times1.03$ | `to_cosmology("Planck18")` |
| 5 | **Content**: ICL included? satellites mass-limited? | up to ×1.5 on $f_\star$ in groups | metadata only (`stellar.includes_icl`) |

The rule in BaryCon is **no silent homogenisation**. Every conversion returns a new object
and appends a line to `.history`. The model-dependent conversions (1 and 2) have **no
default** for their key astrophysical parameter.

## 1. Cosmology at fixed observables

The full derivation, with numerical checks, is in {doc}`notes/cosmology_rescaling`
(also as a {download}`PDF <notes/cosmology_rescaling.pdf>`). Here is the summary.

The observables are fluxes, surface brightnesses, temperatures and shears inside a fixed angle
$\theta$. A value $X^{(1)}$ published in the authors' cosmology $\mathcal{C}^{(1)}$ becomes $X^{(2)}$ in a
target cosmology $\mathcal{C}^{(2)}$. At fixed redshift the distances change by

$$
s \equiv \frac{d_A^{(2)}(z)}{d_A^{(1)}(z)} = \frac{d_L^{(2)}(z)}{d_L^{(1)}(z)} ,
$$

and a quantity with distance exponent $p$ changes as $X^{(2)}=s^{p}X^{(1)}$. Inside a fixed
angle,

$$
M^{(2)}(<\theta) = Q\,M^{(1)},\qquad
M_{\rm gas}^{(2)}(<\theta) = s^{p_{\rm gas}}\,M_{\rm gas}^{(1)},\qquad
M_\star^{(2)}(<\theta) = s^{2}\,M_\star^{(1)} ,
$$

with $Q = s^{p_M}\,\mathcal{E}^{\gamma}$, $\mathcal{E}\equiv E^{(2)}(z)/E^{(1)}(z)$, for the total mass
($p_M$ is its distance exponent, $\gamma$ the exponent of $E(z)$ in a scaling relation). The exponents
depend on how each quantity was measured, and are stored in the metadata:

| quantity | method | exponent | metadata |
|---|---|---|---|
| $M$ | X-ray hydrostatic, spectroscopic $T$ ($M\propto r\,kT$) | $p_M=1$ | `mass.distance_exponent` (default 1) |
| $M$ | hydrostatic from SZ pressure + X-ray density ($P_e\propto d_A^{-1}$, $n_e\propto d_A^{-1/2}$) | $p_M=1/2$ | `mass.distance_exponent: 0.5` |
| $M$ | weak lensing ($M\propto D_l D_s/D_{ls}$; exact in $h$, first order in $\Omega_{\rm m}$) | $p_M=1$ | default |
| $M$ | dynamical ($\sigma^2 R$) | $p_M=1$ | default |
| $M$ | scaling relation $M\propto(\mathcal{O}\,d_A^k)^\beta E(z)^\gamma$, normalisation held fixed | $p_M=k\beta$ ($\approx1.4$ for $M$–$Y_X$, 0 for $M$–$T_X$) | `distance_exponent`, `E_exponent` |
| $M$ | same relation, calibrated on direct masses at $z_c$ that move with the cosmology | $Q=s^{p_M}s_c^{1-p_M}(\mathcal{E}/\mathcal{E}_c)^\gamma$, $s_c$, $\mathcal{E}_c$ at $z_c$; $Q=s$ at $z=z_c$ | add `mass.calibration_redshift` |
| $M_{\rm gas}$ | X-ray emission measure ($n\propto d_A^{-1/2}$) | $p_{\rm gas}=5/2$ | `gas.distance_exponent` (default 2.5) |
| $M_{\rm gas}$ | SZ pressure / X-ray temperature ($n_e\propto d_A^{-1}$) | $p_{\rm gas}=2$ | `gas.distance_exponent: 2.0` |
| $M_\star$ | luminosity × $M/L$ | 2 | – |

A scaling relation whose normalisation was calibrated against direct masses in the authors'
cosmology moves like a direct mass when the calibration is moved too: for a pure change of $h$,
or at the calibration redshift, $Q=s$ exactly. This is why the default `distance_exponent: 1`
is kept for the scaling-relation entries; set `calibration_redshift` and `E_exponent` when the
paper gives them, or `distance_exponent:` $k\beta$ when the normalisation is external (e.g. from
simulations).

The overdensity radius must then be re-solved, because the threshold $\Delta\,\rho_{\rm ref}(z)$ also
changes: $\rho_{\rm ref}=\rho_c\propto H^2(z)$ for `c` definitions,
$\rho_{\rm ref}=\Omega_{\rm m}(z)\rho_c\propto\Omega_{\rm m,0}h^2(1+z)^3$ for `m` definitions, and
$\Delta_{\rm vir}(z)\rho_c$ (Bryan & Norman 1998) for `vir`. With local slopes
$M(<r)\propto r^{\alpha_M}$ and $f(<r)\propto r^{\eta}$ at $r_\Delta$, the aperture ratio
$t=\theta_\Delta^{(2)}/\theta_\Delta^{(1)}$ satisfies

$$
t^{\,3-\alpha_M} = Q\,s^{-3}\,\frac{\rho_{\rm ref}^{(1)}(z)}{\rho_{\rm ref}^{(2)}(z)} ,
$$

so that

$$
M_\Delta^{(2)} = Q\,t^{\alpha_M} M_\Delta^{(1)} ,\qquad
f_{\rm gas}^{(2)} = s^{p_{\rm gas}}\,Q^{-1}\,t^{\eta_{\rm gas}}\,f_{\rm gas}^{(1)} ,\qquad
f_\star^{(2)} = s^{2}\,Q^{-1}\,t^{\eta_\star}\,f_\star^{(1)} .
$$

* $\alpha_M$ is, by default, the NFW slope at $r_\Delta$ for each halo,
  $\alpha_M = x^2/[(1+x)^2\,m(x)]$ with $m(x)=\ln(1+x)-x/(1+x)$ and $x=r_\Delta/r_s$ from the
  concentration–mass relation (`cm_model`, Duffy+08 by default; `conversions.nfw_mass_slope`).
  At $r_{500c}$ it runs from 0.87 ($10^{13}\,M_\odot$) to 1.02 ($10^{15}\,M_\odot$) at $z=0.1$, and it is
  $\approx1.3$ at $r_{2500c}$, so a single value (the former default 0.9) was wrong at $r_{2500c}$.
  Pass `alpha_M=` (number or callable of the mass) to override.
* $\eta$ is the slope of the *enclosed* fraction $f(<r)$, not of the local density ratio
  (defaults $\eta_{\rm gas}=0.3$, $\eta_\star=0$).

Because $|\ln t|\lesssim0.03$ for realistic changes, the slopes enter only through $\alpha_M\ln t$
and $\eta\ln t$; the power law agrees with an exact NFW solution to better than $3\times10^{-4}$ in mass.

For a change of $h$ alone, $\rho_{\rm ref}\propto h^2$ for every definition and $E(z)$ does not
change, so $t^{3-\alpha_M}=s^{p_M-1}$: **$t=1$ exactly only when $p_M=1$**, and then the familiar
scalings come out for any profile:

$$
M\propto h^{-1},\qquad f_{\rm gas}\propto h^{-3/2},\qquad f_\star\propto h^{-1}.
$$

For $p_M=1/2$ (SZ + X-ray hydrostatic masses) one gets instead $M\propto h^{-0.29}$ and
$f_{\rm gas}\propto h^{-1.93}$ ($\alpha_M=0.9$, $\eta_{\rm gas}=0.3$).

Size of the effect (from `cosmology_factors`, $M_{500c}=10^{14}\,M_\odot$, NFW $\alpha_M$):

| change | $z$ | $\alpha_M$ | $M$ | $f_{\rm gas}$ | $f_\star$ |
|---|---|---|---|---|---|
| $(h,\Omega_{\rm m})=(0.70, 0.30)$ → Planck18 | 0.1 | 0.94 | 1.033 | 1.051 | 1.034 |
| $(h,\Omega_{\rm m})=(0.70, 0.30)$ → Planck18 | 1.0 | 1.05 | 1.021 | 1.040 | 1.028 |
| $\Omega_{\rm m}$ 0.30 → 0.35 | 0.1 | 0.94 | 0.993 | 0.993 | 0.996 |
| $\Omega_{\rm m}$ 0.30 → 0.35 | 1.0 | 1.05 | 0.946 | 0.951 | 0.972 |

$\Omega_{\rm m}$ matters only for high-$z$ samples (SPT, eRASS1, Mantz+22), but the code handles it
anyway. For a $200m$ aperture the $\Omega_{\rm m}$ 0.30 → 0.35 mass factor at $z=1$ is 0.936, against
0.952 for $200c$: the reference density matters.

Not handled: the change of $D_s/D_{ls}$ in lensing masses when $\Omega_{\rm m}$ or $w$ change
(sub-percent at low lens redshift), and SED stellar masses limited by the age of the Universe.

**Compilations.** When the rows of an entry come from papers with different cosmologies
(Grandis2024), the table carries `H0` and `Om0` columns and each row is converted from its own
cosmology.

**Masses in $M_\odot/h$.** Quoting a mass in $h^{-1}M_\odot$ removes its dependence on $h$ only when
$p_M=1$, and never its dependence on $\Omega_{\rm m}$ (through $d_A(z)$ and $\rho_{\rm ref}(z)$). Fractions
are not made $h$-independent by quoting masses in $h^{-1}M_\odot$: $f_{\rm gas}\propto h^{-3/2}$ and
$f_\star\propto h^{-1}$ remain.

**Units of the x-axis.** Masses are stored in physical $M_\odot$ for the authors' cosmology. With
`h_units=True` they are multiplied by the *current* $h$. That is meaningful only *after*
`to_cosmology`. Multiplying each paper's mass by its own $h$ is equivalent for pure-$h$
differences but is not the same operation.

## 2. Overdensity definitions and apertures

**Total masses** are converted under the NFW profile with a concentration–mass relation
(Duffy+08 built in; any `colossus` model, e.g. `diemer19`, via `cm_model=`). Where the paper
gives concentrations they can be passed with `c=`. The conversion depends on redshift and
mass:

| $M_{500c}$ [$M_\odot$] | $M_{200c}/M_{500c}$ at $z=0$ | at $z=1$ |
|---|---|---|
| $10^{13}$ | 1.38 | 1.48 |
| $10^{14}$ | 1.44 | 1.55 |
| $10^{15}$ | 1.50 | 1.63 |

**Fractions** cannot be converted with the total-mass profile alone:

* **Gas** is less concentrated than dark matter, so $f_{\rm gas}(<r)$ rises with $r$. BaryCon assumes a
  local power law $f_{\rm gas}\propto r^{\eta}$, and **$\eta$ must be given explicitly**. X-COP-like
  massive clusters have $\eta\approx0.2$–0.4 between $r_{500}$ and $r_{200}$. The $r_{500}$ and $r_{200}$
  fits of Popesso+24 imply $\eta\approx0.7$ at $10^{15}\,M_\odot$ and $\approx1$ at $10^{14}\,M_\odot$,
  because groups have very extended gas. Over $r_{500}\to r_{200}$ this gives a factor of 1.13
  ($\eta=0.3$) to 1.5 ($\eta=1$). `eta_gas` also accepts a callable $\eta(M)$.
* **Stars**: the BCG and its ICL are fully enclosed in both apertures, and satellites trace the
  total mass. Then

  $$
  f_{\star,\rm to} = f_{\star,\rm from}\left[f_{\rm BCG}\,\frac{M_{\rm from}}{M_{\rm to}} + (1-f_{\rm BCG})\right].
  $$

  `fbcg_akino22(M)` gives $f_{\rm BCG}=0.41$, 0.17 and 0.07 at $10^{13}$, $10^{14}$ and $10^{15}\,M_\odot$,
  so $f_\star(<r_{200})/f_\star(<r_{500})=0.89$, 0.95 and 0.98.
* **Shells** (e.g. Mantz+22, $0.8$–$1.2\,r_{2500c}$) are never converted. A shell gives the *local*
  fraction $M_{\rm gas}(r_1<r<r_2)/M(r_1<r<r_2)$, not the enclosed $f(<r)$ that the formulas above
  rescale. Turning it into $f(<r_{500c})$ would need the gas and total profiles inside $r_1$, core
  included, which is what a shell is chosen to avoid: Mantz+22 exclude the core because its gas
  fraction scatters and depends on the cluster's dynamical state, and the narrow shell is nearly
  model-independent. Converting would bring back the profile assumptions the measurement avoids, so
  shells keep their aperture (`Dataset.to_delta` refuses them, `Collection.to_delta` skips them with a
  warning) and are compared only with shells. Their mass column ($M_{2500c}$) is a sphere mass and is
  converted like any other.

## 3. Mass proxy

| proxy (`mass.proxy`) | entries | note |
|---|---|---|
| `hydrostatic` | Arnaud07, Vikhlinin06, Sun09, Ettori10, Landry13, Sanderson13, Mantz22, Wicker23 | biased low by $(1-b)$, $b\approx0.1$–0.3 |
| `weak_lensing` | Reyes12, Mulroy19, Akino22 (`_relation`, `_clusters`) | Mulroy uses posterior masses; Akino2022_clusters uses individual, not bias-corrected masses |
| `xray_scaling_relation` | Giodini09, Bulbul24, Kravtsov18 ($Y_X$), Gonzalez13 ($T_X$) | Giodini and Bulbul WL-calibrated; $Y_X$/$T_X$ calibrated on hydrostatic masses |
| `sz_scaling_relation` | Chiu18 | de Haan+16 $\xi$–$M$ relation |
| `dynamical` | Zhang11, Khalil26 | galaxy velocity dispersions (Zhang+11, Biviano+06 method); 2MRS group dynamical masses (Khalil+26) |
| `mixed` | Grandis24 (per row), Popesso24 | per-sample |

`apply_hse_bias(b)` moves both the mass *and the aperture*. For $b=0.2$: $M_{500}\times1.37$,
$r_{500}\times1.11$, $f_{\rm gas}\times0.83$, $f_\star\times0.80$ ($\eta_{\rm gas}=0.3$).

**Correlated errors.** For hydrostatic and scaling-relation masses the aperture is defined by
the same mass, so the errors on $M$ and $f$ are correlated. Plotting them as independent bars
overstates the scatter. Fitting code should use the long-format table and model the
correlation.

## 4. IMF and stellar content

`IMF_TO_CHABRIER` uses Madau & Dickinson (2014): Salpeter ×0.63, Kroupa ×0.94, and
"diet Salpeter" ×0.90. Recorded IMFs: Chabrier (Chiu18, Kravtsov18, Akino22, Grandis24), Salpeter
(Giodini09, Zhang11), Kroupa (Reyes12). Gonzalez13 uses a dynamical mass-to-light ratio,
$\Upsilon_I=2.65$, between Chabrier and Salpeter, and is left unchanged by `to_imf`.

ICL: Gonzalez+13 and Kravtsov+18 include it; Chiu+18, Giodini+09 and Zhang+11 do not. Chiu+18
also integrates satellites only down to $10^{10}\,M_\odot$. These differences explain part of the
factor of $\sim2$ offset between SPT and the low-$z$ samples in the stellar-fraction figure.

## 5. Per-entry assumptions

Generated from the metadata at every build (click an id for its page). The cosmology is the one
assumed by the authors.

```{include} generated/assumptions_table.md
```
