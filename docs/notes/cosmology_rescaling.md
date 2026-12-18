# Derivation: halo masses and baryon fractions varying cosmology

*The derivation of the scalings used by {func}`barycon.conversions.cosmology_factors`. Also
available as {download}`PDF <cosmology_rescaling.pdf>` (LaTeX source alongside).*

A measurement of a halo mass or a baryon fraction is made inside an **angular** aperture and
converted to physical units with the distances of an assumed cosmology. We derive how each
quantity changes when the cosmology is changed while the observables (angles, fluxes, surface
brightnesses, temperatures, shears) are held fixed, including the re-solution of the overdensity
radius $r_\Delta$. The result reduces exactly to the familiar $M\propto h^{-1}$,
$f_{\rm gas}\propto h^{-3/2}$, $f_\star\propto h^{-1}$ for a change of $h$ alone, provided the mass
scales linearly with distance.

## 1. Set-up and notation

All quantities refer to one halo at redshift $z$, which is fixed (measured spectroscopically or
photometrically, it does not depend on cosmology). Observed are angles $\theta$ on the sky,
fluxes $F$ and surface brightnesses $S(\theta)$, spectroscopic temperatures $T$, colours and shears
$\gamma_t(\theta)$. None of these depends on the cosmology used to interpret them. A cosmology
enters only through

* the angular-diameter distance $d_A(z)$, which turns angles into lengths, $r=d_A\theta$;
* the luminosity distance $d_L(z)=(1+z)^2 d_A(z)$, which turns fluxes into luminosities,
  $L=4\pi d_L^2F$;
* the reference density $\rho_{\rm ref}(z)$ that defines the overdensity radius:
  $\rho_{\rm ref}=\rho_c(z)=3H^2(z)/(8\pi G)$ for the critical density, or
  $\rho_{\rm ref}=\Omega_{\rm m}(z)\rho_c(z)=\Omega_{\rm m,0}\rho_{c,0}(1+z)^3$ for the mean matter density.

Since $z$ is fixed, the duality relation gives the same factor for both distances:

$$
a \equiv \frac{d_A^{\rm new}(z)}{d_A^{\rm old}(z)} = \frac{d_L^{\rm new}(z)}{d_L^{\rm old}(z)} .
$$ (eq-a)

We write $X\propto d_A^{p}$ to mean that, at fixed observables, $X^{\rm new}=a^{p}X^{\rm old}$.

## 2. Masses inside a fixed angle

### Hydrostatic mass: $M(<\theta)\propto d_A$

Hydrostatic equilibrium of a spherical gas with density $n(r)$ and temperature $T(r)$ gives

$$
M_{\rm HSE}(<r) = -\frac{k_B\,T(r)\,r}{G\mu m_p}\left[\frac{d\ln n}{d\ln r}+\frac{d\ln T}{d\ln r}\right].
$$ (eq-hse)

At fixed angle, $r=d_A\theta\propto a$. The temperature is spectroscopic and independent of distance;
the logarithmic slopes are independent of distance too, because changing $d_A$ only rescales the
radial coordinate and the density by constants. Hence $M_{\rm HSE}(<\theta)\propto d_A$, i.e. $p_M=1$.

This needs a spectroscopic temperature. When the pressure comes from the SZ effect and the density
from X-rays (X-COP-like analyses), $M\propto r\,P_e/n_e$ with $P_e\propto d_A^{-1}$ (the Compton $y$ is a
line-of-sight integral of $P_e$) and $n_e\propto d_A^{-1/2}$ (section on gas below), so
$P_e/n_e\propto d_A^{-1/2}$ and $M_{\rm HSE}(<\theta)\propto d_A^{1/2}$: $p_M=1/2$.

### Weak-lensing mass

The projected mass inside $\theta$ is $M_{\rm 2D}(<\theta)=\pi(D_l\theta)^2\,\bar\kappa(<\theta)\,\Sigma_{\rm crit}$ with
$\Sigma_{\rm crit}=\frac{c^2}{4\pi G}\frac{D_s}{D_lD_{ls}}$. The convergence $\bar\kappa$ is fixed by the
measured shear, so

$$
M_{\rm WL}(<\theta)\propto D_l\,\frac{D_s}{D_{ls}} = d_A(z)\,\frac{D_s}{D_{ls}} .
$$

The ratio $D_s/D_{ls}$ does not depend on $H_0$, so $p_M=1$ exactly for a change of $h$. If
$\Omega_{\rm m}$ or $w$ change, $D_s/D_{ls}$ changes by a factor that depends on the source redshift
distribution; it is close to unity for low-redshift lenses ("first order" below). A deprojected
(NFW-fit) mass inherits the same scaling.

### Masses from scaling relations

If the mass comes from a calibrated relation $M=A\,[\mathcal{O}\,d_A^{k}]^{\beta}E(z)^{\gamma}$, with
$\mathcal{O}$ an observable and $\mathcal{O}d_A^k$ its distance-corrected version, then
$M(<\theta)\propto d_A^{k\beta}$, i.e. $p_M=k\beta$, times $R^\gamma$ with $R\equiv E^{\rm new}(z)/E^{\rm old}(z)$.
Examples: $M$–$T_X$ has $p_M=0$; $M$–$L_X$ with $L\propto d_L^2$ and $\beta\simeq0.6$ gives $p_M\simeq1.2$;
$M$–$Y_{\rm SZ}$ with $Y d_A^2\propto M^{1.79}$ gives $p_M\simeq1.1$; $M$–$Y_X$ with
$Y_X=M_{\rm gas}T\propto d_A^{5/2}$ and $\beta\simeq0.57$ gives $p_M\simeq1.4$.

This holds only if the normalisation $A$ is held fixed (e.g. taken from simulations). Usually $A$ is
calibrated against direct masses $M_i$ (hydrostatic or lensing, $p=1$) of a sample at redshift $z_c$,
in the same cosmology. Moving the calibration as well, $M_i\to a_cM_i$ and
$\mathcal{O}_id_A^k\to a_c^k\,\mathcal{O}_id_A^k$ with $a_c\equiv a(z_c)$, the refitted normalisation is
$A^{\rm new}=A\,a_c^{1-k\beta}R_c^{-\gamma}$ ($R_c\equiv R(z_c)$), and

$$
Q\equiv\frac{M^{\rm new}(<\theta)}{M^{\rm old}(<\theta)} = a^{p_M}\,a_c^{\,1-p_M}\left(\frac{R}{R_c}\right)^{\gamma},
\qquad p_M=k\beta .
$$ (eq-qcal)

At $z=z_c$, and for any $z$ when only $h$ changes, $Q=a$: a relation calibrated on direct masses moves
like a direct mass. Without a calibration redshift, $Q=a^{p_M}R^\gamma$. In BaryCon these are
`mass.distance_exponent` $=p_M$, `mass.E_exponent` $=\gamma$ and `mass.calibration_redshift` $=z_c$;
the default $p_M=1$, $\gamma=0$ is the calibrated case at $z\simeq z_c$.

### Gas mass from X-ray emission: $M_{\rm gas}(<\theta)\propto d_A^{5/2}$

The X-ray surface brightness is an emission-measure integral along the line of sight,

$$
S_X(\theta)=\frac{1}{4\pi(1+z)^4}\int n_en_H\,\Lambda(T,Z)\,dl,\qquad dl=d_A\,d\theta_\parallel .
$$

$\Lambda$ depends only on the spectroscopic $T$ and the metallicity, and $(1+z)$ is fixed, so at fixed
$S_X$ one has $n^2d_A=$ const, i.e. $n\propto d_A^{-1/2}$. The gas mass inside $r=d_A\theta$ is then

$$
M_{\rm gas}(<\theta)=\mu_em_p\int_0^{r}4\pi r'^2n_e\,dr'\propto d_A^{-1/2}\,d_A^{3}=d_A^{5/2}.
$$

The density profile changes only by a constant factor, which is why the slopes in {eq}`eq-hse` are
unchanged. If instead the density is the deprojected SZ pressure over an X-ray temperature,
$n_e=P_e/k_BT$ with $P_e\propto d_A^{-1}$, then $M_{\rm gas}(<\theta)\propto d_A^{2}$. We write
$M_{\rm gas}(<\theta)\propto d_A^{p_{\rm gas}}$ with $p_{\rm gas}=5/2$ or 2 (`gas.distance_exponent`).

### Stellar mass: $M_\star(<\theta)\propto d_L^2$

The stellar mass is a luminosity times a mass-to-light ratio, $M_\star=\Upsilon L$ with $L=4\pi d_L^2F$.
At fixed $z$ and colour, $\Upsilon$ and the $k$-correction are fixed, so $M_\star(<\theta)\propto a^2$.

### Summary at fixed angle

$$
M(<\theta)\to Q\,M,\qquad M_{\rm gas}(<\theta)\to a^{p_{\rm gas}}M_{\rm gas},\qquad M_\star(<\theta)\to a^{2}M_\star .
$$ (eq-fixedangle)

These hold at *any* angle, so the whole angular profile of each quantity is rescaled by a constant.
What changes the problem is that the aperture $\theta_\Delta$ itself depends on the cosmology. Below we
write $Q=a^{p_M}$ and $p_{\rm gas}=5/2$ for clarity; the general case follows by substitution.

## 3. Re-solving the overdensity radius

In each cosmology the aperture is defined by

$$
M(<r_\Delta)=\frac{4\pi}{3}\,\Delta\,\rho_{\rm ref}(z)\,r_\Delta^3,\qquad r_\Delta=d_A\,\theta_\Delta .
$$ (eq-def)

Let $s\equiv\theta_\Delta^{\rm new}/\theta_\Delta^{\rm old}$ and
$\mu(s)\equiv M^{\rm old}(<s\theta_\Delta^{\rm old})/M^{\rm old}(<\theta_\Delta^{\rm old})$ the normalised
profile. Writing {eq}`eq-def` in the new cosmology, using {eq}`eq-fixedangle` and dividing by the old
one gives the exact condition

$$
\boxed{\;\mu(s)=a^{3-p_M}\,\frac{\rho_{\rm ref}^{\rm new}(z)}{\rho_{\rm ref}^{\rm old}(z)}\,s^3\;}
$$ (eq-exact)

For an NFW profile with concentration $c_\Delta$, $\mu(s)=m(c_\Delta s)/m(c_\Delta)$ with
$m(x)=\ln(1+x)-x/(1+x)$.

Near the aperture, write $M(<r)\propto r^{\alpha_M}$, i.e. $\mu(s)=s^{\alpha_M}$, with

$$
\alpha_M=\left.\frac{d\ln M}{d\ln r}\right|_{r_\Delta},\qquad
\alpha_M^{\rm NFW}=\frac{c_\Delta^2}{(1+c_\Delta)^2\,m(c_\Delta)} .
$$

Then {eq}`eq-exact` becomes

$$
\boxed{\;s^{\,3-\alpha_M}=a^{\,p_M-3}\,\frac{\rho_{\rm ref}^{\rm old}(z)}{\rho_{\rm ref}^{\rm new}(z)}\;}
$$ (eq-s)

Since $\alpha_M<3$ for any physical profile, the solution is unique. The physical aperture changes by
$r_\Delta^{\rm new}/r_\Delta^{\rm old}=a\,s$.

## 4. Transformed masses and fractions

**Total mass.** $M_\Delta^{\rm new}=a^{p_M}M^{\rm old}(<s\theta_\Delta^{\rm old})$, so
$M_\Delta\to a^{p_M}\,s^{\alpha_M}\,M_\Delta$ (equivalently, from {eq}`eq-def`,
$M_\Delta\to(\rho_{\rm ref}^{\rm new}/\rho_{\rm ref}^{\rm old})\,a^3s^3M_\Delta$, the same by {eq}`eq-s`).

**Gas and stellar masses.** With enclosed fractions $f(<r)\propto r^{\eta}$,
$M_{\rm gas,\Delta}\to a^{5/2}s^{\alpha_M+\eta_{\rm gas}}M_{\rm gas,\Delta}$ and
$M_{\star,\Delta}\to a^{2}s^{\alpha_M+\eta_\star}M_{\star,\Delta}$.

**Fractions.** Dividing by the total mass,

$$
\boxed{\;f_{\rm gas}\to a^{5/2-p_M}\,s^{\eta_{\rm gas}}\,f_{\rm gas},\qquad
f_\star\to a^{2-p_M}\,s^{\eta_\star}\,f_\star\;}
$$

and in general $f_{\rm gas}\to a^{p_{\rm gas}}Q^{-1}s^{\eta_{\rm gas}}f_{\rm gas}$,
$f_\star\to a^{2}Q^{-1}s^{\eta_\star}f_\star$, with $s^{3-\alpha_M}=Q\,a^{-3}\rho_{\rm ref}^{\rm old}/\rho_{\rm ref}^{\rm new}$.

## 5. A change of $h$ alone

With $\Omega_{\rm m}$, $\Omega_\Lambda$, $w$ fixed, $E(z)$ is unchanged and every distance scales as $c/H_0$:
$a=h^{\rm old}/h^{\rm new}$ and $\rho_{\rm ref}^{\rm old}/\rho_{\rm ref}^{\rm new}=a^2$ for both $\rho_c$ and $\rho_m$.
{eq}`eq-s` gives $s^{3-\alpha_M}=a^{p_M-1}$, so **$s=1$ exactly when $p_M=1$**, independently of
$\alpha_M$ and $\eta$. Then

$$
M_\Delta\propto h^{-1},\qquad f_{\rm gas}\propto h^{-3/2},\qquad f_\star\propto h^{-1},
$$

and $M_{\rm gas}\propto h^{-5/2}$, $M_\star\propto h^{-2}$, $r_\Delta\propto h^{-1}$. The reason: for $p_M=1$
the mean density inside a fixed angle, $M/r^3\propto a^{-2}$, scales exactly like the reference
density, so the same angle still encloses the same overdensity. For $p_M\neq1$,
$s=a^{(p_M-1)/(3-\alpha_M)}$ and the result depends on $\alpha_M$: for $p_M=1/2$, $M_\Delta\propto h^{-0.29}$
and $f_{\rm gas}\propto h^{-1.93}$ ($\alpha_M=0.9$, $\eta_{\rm gas}=0.3$).

## 6. Numerical checks

Re-computed with {func}`barycon.conversions.cosmology_factors` (December 2026): every number below
agrees with the note to the last digit. Flat ΛCDM without radiation; fiducial
$(h,\Omega_{\rm m})=(0.70,0.30)$, "Planck18" $=(0.6766, 0.30966)$.

Local slope of the NFW enclosed mass at $r_{500c}$:

| $c_{500}$ | 2 | 3 | 4 | 5 |
|---|---|---|---|---|
| $\alpha_M$ | 1.029 | 0.884 | 0.791 | 0.725 |

Factors from {eq}`eq-s` with $\alpha_M=0.9$, $\eta_{\rm gas}=0.3$, $\eta_\star=0$, $p_M=1$, $\rho_{\rm ref}=\rho_c$:

| change | $z$ | $a$ | $s$ | $M_\Delta$ | $f_{\rm gas}$ | $f_\star$ |
|---|---|---|---|---|---|---|
| $(0.70,0.30)\to$ Planck18 | 0.1 | 1.0338 | 0.9993 | 1.0332 | 1.0510 | 1.0338 |
| | 1.0 | 1.0287 | 0.9951 | 1.0242 | 1.0419 | 1.0287 |
| $\Omega_{\rm m}$ 0.30 → 0.35 | 0.1 | 0.9963 | 0.9964 | 0.9931 | 0.9934 | 0.9963 |
| | 1.0 | 0.9720 | 0.9764 | 0.9513 | 0.9514 | 0.9720 |
| $h$ 0.70 → 0.6766 | any | 1.0346 | 1.0000 | 1.0346 | 1.0523 | 1.0346 |

For $h$ only at $z=0.3$: $p_M=0.9$ gives $s=0.99838$, $M=1.0296$; $p_M=1.1$ gives $s=1.00162$, $M=1.0396$.

**Power law versus exact NFW.** Solving {eq}`eq-exact` with the NFW $\mu(s)$ for $c_{500}=2$ and 4 at
$z=0.1$, 1 and 2, the mass factor of {eq}`eq-s` (with the matching $\alpha_M^{\rm NFW}$) agrees to
$1.6\times10^{-7}$ for $(0.70,0.30)\to$ Planck18 at $z=0.1$, to $1\times10^{-5}$ at $z=2$, and to
$2.4\times10^{-4}$ for $\Omega_{\rm m}$ 0.30 → 0.35 at $z=2$. Because $|\ln s|\lesssim0.03$, an error of 0.1 in
$\alpha_M$ or $\eta$ moves the result by at most $\sim0.3\%$.

## 7. Implementation and limitations

{func}`~barycon.conversions.cosmology_factors` implements the general form: $Q$ of {eq}`eq-qcal` from
`mass.distance_exponent` ($p_M$, default 1), `mass.E_exponent` ($\gamma$, default 0) and
`mass.calibration_redshift` ($z_c$); $p_{\rm gas}$ from `gas.distance_exponent` (default 5/2); the
reference density of the entry's overdensity ($\rho_c$ for `c`, $\Omega_{\rm m}(z)\rho_c$ for `m`,
$\Delta_{\rm vir}(z)\rho_c$ for `vir`); $\alpha_M$ = the NFW slope at $r_\Delta$ for each halo
({func}`~barycon.conversions.nfw_mass_slope`).

| total mass from | $p_M$ |
|---|---|
| X-ray hydrostatic, spectroscopic $T$ | 1 |
| hydrostatic, SZ pressure + X-ray density | 1/2 |
| weak lensing (first order in $\Omega_{\rm m}$) | 1 |
| dynamical ($\sigma^2R$) | 1 |
| scaling relation calibrated on direct masses | 1 (with $z_c$, $\gamma$ if known) |
| scaling relation with external normalisation | $k\beta$ |

Not handled: lensing beyond first order ($D_s/D_{ls}$ changes with $\Omega_{\rm m}$ and $w$); stellar masses
from SED fits limited by the age of the Universe; several calibration redshifts in one relation.
