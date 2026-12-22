# Derivation: halo masses and baryon fractions varying cosmology

*The derivation of the scalings used by {func}`barycon.conversions.cosmology_factors`. Also
available as {download}`PDF <cosmology_rescaling.pdf>` (LaTeX source alongside). Every symbol is
listed in the [table at the end](#symbols).*

A measurement of a halo mass or a baryon fraction is made inside an **angular** aperture and
converted to physical units with the distances of an assumed cosmology. We derive how each
quantity changes when the cosmology is changed while the observables (angles, fluxes, surface
brightnesses, temperatures, shears) are held fixed, including the re-solution of the overdensity
radius $r_\Delta$. The result reduces exactly to the familiar $M\propto h^{-1}$,
$f_{\rm gas}\propto h^{-3/2}$, $f_\star\propto h^{-1}$ for a change of $h$ alone, provided the mass
scales linearly with distance.

## 1. Set-up and notation

**Two cosmologies.** A measurement is published in a cosmology $\mathcal{C}^{(1)}$ (the one assumed
by the authors) and is to be expressed in a cosmology $\mathcal{C}^{(2)}$ (the target, e.g. Planck18).
For any quantity $X$ derived from the same observations, $X^{(1)}$ is its value in $\mathcal{C}^{(1)}$
and $X^{(2)}$ its value in $\mathcal{C}^{(2)}$. In {func}`~barycon.conversions.cosmology_factors` they are the
arguments `cosmo_from` and `cosmo_to`.

**What is fixed.** All quantities refer to one halo at redshift $z$, which is fixed: it is measured
spectroscopically or photometrically and does not depend on cosmology. Observed are angles
$\theta$ on the sky (an aperture radius, a profile in angular bins), fluxes $F$ and surface
brightnesses $S(\theta)$, spectroscopic temperatures $T$, colours, and the reduced tangential shear
$g_t(\theta)$ of background galaxies. None of these depends on the cosmology used to interpret
them.

**Where the cosmology enters.** Only through

* the angular-diameter distance $d_A(z)$, which turns an angle into a physical length, $r=d_A\theta$;
* the luminosity distance $d_L(z)=(1+z)^2 d_A(z)$, which turns a flux into a luminosity,
  $L=4\pi d_L^2F$;
* the reference density $\rho_{\rm ref}(z)$ that defines the overdensity radius (below). With $H(z)$
  the Hubble rate at $z$, $H_0=H(0)=100\,h$ km s⁻¹ Mpc⁻¹, $E(z)\equiv H(z)/H_0$ and $G$ Newton's
  constant: $\rho_{\rm ref}=\rho_c(z)=3H^2(z)/(8\pi G)$ for an overdensity defined with respect to
  the critical density, or $\rho_{\rm ref}=\Omega_m(z)\rho_c(z)=\Omega_{m,0}\,\rho_{c,0}(1+z)^3$ for
  the mean matter density, where $\Omega_m(z)$ is the matter density parameter at $z$,
  $\Omega_{m,0}$ its present value and $\rho_{c,0}=\rho_c(0)$.

**Overdensity radius.** $r_\Delta$ is the radius inside which the mean density of the halo is
$\Delta$ times $\rho_{\rm ref}(z)$ (e.g. $\Delta=500$ with $\rho_{\rm ref}=\rho_c$ for "500c").
$M_\Delta\equiv M(<r_\Delta)$ is the total mass inside it, and $\theta_\Delta\equiv r_\Delta/d_A$ the
same radius as an angle. The gas and stellar fractions are
$f_{\rm gas}\equiv M_{\rm gas}(<r_\Delta)/M_\Delta$ and $f_\star\equiv M_\star(<r_\Delta)/M_\Delta$.

**Distance ratio.** Since $z$ is fixed, $(1+z)^2$ cancels between the two cosmologies and both
distances change by the same factor,

$$
s \equiv \frac{d_A^{(2)}(z)}{d_A^{(1)}(z)} = \frac{d_L^{(2)}(z)}{d_L^{(1)}(z)} .
$$ (eq-a)

**Distance exponents.** A quantity $X$ has distance exponent $p$, written $X\propto d_A^{\,p}$, if at
fixed observables

$$
X^{(2)}=s^{p}\,X^{(1)} .
$$ (eq-p)

The exponents of the total, gas and stellar masses inside a fixed angle are called $p_M$,
$p_{\rm gas}$ and $p_\star$; Section 2 derives them for each measurement method.

**Fixed angle, different radius.** The aperture of a measurement is an angle $\theta$. Changing
the cosmology does not change $\theta$, but it changes the physical radius that $\theta$
corresponds to: $r^{(2)}=d_A^{(2)}\theta=s\,r^{(1)}$. So the physical radius of a fixed angle
has distance exponent 1, $r\propto d_A$.

## 2. Masses inside a fixed angle

### Hydrostatic mass: $M(<\theta)\propto d_A$

Hydrostatic equilibrium of a spherical gas with number density $n(r)$ and temperature $T(r)$ gives

$$
M_{\rm HSE}(<r) = -\frac{k_B\,T(r)\,r}{G\mu m_p}\left[\frac{d\ln n}{d\ln r}+\frac{d\ln T}{d\ln r}\right],
$$ (eq-hse)

with $k_B$ the Boltzmann constant, $\mu$ the mean molecular weight and $m_p$ the proton mass.
Evaluate it at the radius $r=d_A\theta$ of a fixed angle. In $\mathcal{C}^{(2)}$ that radius is $s$
times larger (Section 1). The temperature is spectroscopic and does not depend on distance. The
logarithmic slopes do not depend on distance either: changing $d_A$ multiplies every radius by the
same constant and the density by a constant (gas section below), and neither changes
$d\ln n/d\ln r=d\ln n/d\ln\theta$. So only the factor $r$ in {eq}`eq-hse` changes, and
$M_{\rm HSE}^{(2)}(<\theta)=s\,M_{\rm HSE}^{(1)}(<\theta)$, i.e. $p_M=1$.

This needs the temperature to be spectroscopic. When the pressure comes instead from the SZ effect
and the density from X-rays (X-COP-like analyses), $M\propto r\,P_e/n_e$, with $P_e$ the electron
pressure and $n_e$ the electron density. The Compton parameter $y$ is a line-of-sight integral of
$P_e$, so at fixed $y$ one has $P_e\propto d_A^{-1}$; and $n_e\propto d_A^{-1/2}$ (gas section
below). The effective temperature $P_e/n_e$ then scales as $d_A^{-1/2}$ and
$M_{\rm HSE}(<\theta)\propto d_A^{1/2}$, i.e. $p_M=1/2$.

### Weak-lensing mass

The projected mass inside $\theta$ is

$$
M_{\rm 2D}(<\theta)=\pi(D_l\theta)^2\,\bar\kappa(<\theta)\,\Sigma_{\rm crit},\qquad
\Sigma_{\rm crit}=\frac{c^2}{4\pi G}\frac{D_s}{D_lD_{ls}},
$$

where $\bar\kappa(<\theta)$ is the mean convergence inside $\theta$, $\Sigma_{\rm crit}$ the critical
surface density, $c$ the speed of light, and $D_l=d_A(z)$, $D_s$ and $D_{ls}$ the angular-diameter
distances to the lens, to the sources, and from the lens to the sources. The convergence is fixed
by the measured shear profile, so

$$
M_{\rm WL}(<\theta)\propto D_l\,\frac{D_s}{D_{ls}} = d_A(z)\,\frac{D_s}{D_{ls}} .
$$

The ratio $D_s/D_{ls}$ does not depend on $H_0$, so $p_M=1$ exactly for a change of $h$ alone. If
$\Omega_{m,0}$ or the dark-energy equation of state $w$ change, $D_s/D_{ls}$ changes by a factor that
depends on the source redshift distribution; it is close to unity for low-redshift lenses, and it
is why $p_M=1$ holds only "to first order in $\Omega_m$" in the table of Section 7. A deprojected
(NFW-fit) mass inherits the same scaling to the same order.

### Masses from scaling relations

Let the mass come from a calibrated relation $M=A\,[\mathcal{O}\,d_A^{k}]^{\beta}E(z)^{\gamma}$, where
$\mathcal{O}$ is an observable, $\mathcal{O}d_A^k$ its distance-corrected version (e.g. $k=2$ for a
luminosity computed from a flux), $A$ the normalisation, $\beta$ the slope and $\gamma$ the exponent
of the self-similar evolution $E(z)$. Then $M(<\theta)\propto d_A^{k\beta}$, i.e. $p_M=k\beta$, times
$\mathcal{E}^\gamma$ with $\mathcal{E}\equiv E^{(2)}(z)/E^{(1)}(z)$, which is not a distance factor.
Examples, with $L_X$, $T_X$ the X-ray luminosity and temperature, $Y_{\rm SZ}$ the integrated
Compton parameter and $Y_X\equiv M_{\rm gas}T_X$: $M$–$T_X$ has $p_M=0$; $M$–$L_X$ with
$L\propto d_L^2$ and $\beta\simeq0.6$ gives $p_M\simeq1.2$; $M$–$Y_{\rm SZ}$ with
$Y_{\rm SZ}d_A^2\propto M^{1.79}$ gives $p_M\simeq1.1$; $M$–$Y_X$ with $Y_X\propto d_A^{5/2}$ and
$\beta\simeq0.57$ gives $p_M\simeq1.4$.

This holds only if the normalisation $A$ is held fixed (e.g. taken from simulations). Usually $A$
is calibrated against direct masses $M_i$ (hydrostatic or lensing, distance exponent 1) of a
sample of haloes $i$ with observables $\mathcal{O}_i$ at a calibration redshift $z_c$, in the same
cosmology $\mathcal{C}^{(1)}$. Moving the calibration to $\mathcal{C}^{(2)}$ as well, $M_i\to s_cM_i$
and $\mathcal{O}_id_A^k\to s_c^k\,\mathcal{O}_id_A^k$ with $s_c\equiv s(z_c)$, so the
refitted normalisation is $A^{(2)}=A^{(1)}s_c^{1-k\beta}\mathcal{E}_c^{-\gamma}$,
$\mathcal{E}_c\equiv\mathcal{E}(z_c)$. The total-mass factor is then

$$
Q\equiv\frac{M^{(2)}(<\theta)}{M^{(1)}(<\theta)} = s^{p_M}\,s_c^{\,1-p_M}\left(\frac{\mathcal{E}}{\mathcal{E}_c}\right)^{\gamma},
\qquad p_M=k\beta .
$$ (eq-qcal)

At $z=z_c$, and for any $z$ when only $h$ changes ($s$ independent of $z$, $\mathcal{E}=1$),
$Q=s$: a relation calibrated on direct masses moves like a direct mass. Without a
calibration redshift, $Q=s^{p_M}\mathcal{E}^\gamma$. In BaryCon these are
`mass.distance_exponent` $=p_M$, `mass.E_exponent` $=\gamma$ and `mass.calibration_redshift`
$=z_c$; the default $p_M=1$, $\gamma=0$ is the calibrated case at $z\simeq z_c$.

### Gas mass from X-ray emission: $M_{\rm gas}(<\theta)\propto d_A^{5/2}$

The X-ray surface brightness is an emission-measure integral along the line of sight,

$$
S_X(\theta)=\frac{1}{4\pi(1+z)^4}\int n_en_H\,\Lambda(T,Z)\,dl,\qquad dl=d_A\,d\theta_\parallel ,
$$

where $n_H$ is the hydrogen density, $\Lambda(T,Z)$ the emissivity (cooling function) at
temperature $T$ and metallicity $Z$, and $dl$ the line-of-sight length element, written as $d_A$
times an angular element $d\theta_\parallel$ of the deprojected spherical model. $\Lambda$ depends
only on the spectroscopic $T$ and on $Z$, and $(1+z)$ is fixed, so at fixed $S_X$ one has
$n^2d_A=$ const, i.e. $n\propto d_A^{-1/2}$ (with $n_e$, $n_H$ in fixed proportion). The gas mass
inside a sphere of radius $r=d_A\theta$ is then

$$
M_{\rm gas}(<\theta)=\mu_em_p\int_0^{r}4\pi x^2\,n_e(x)\,dx\propto d_A^{-1/2}\,d_A^{3}=d_A^{5/2},
$$

with $\mu_e$ the mean molecular weight per electron and $x$ the radial integration variable.
Equivalently, from the total flux: $L_X=4\pi d_L^2F=\Lambda\int n^2dV$, with $V\propto d_A^3$ the
emitting volume, so $n\propto d_L\,d_A^{-3/2}$ and $M_{\rm gas}\propto n\,d_A^3\propto d_L\,d_A^{3/2}$,
which at fixed $z$ is again $s^{5/2}$. The density profile changes only by a constant factor,
which is why the slopes in {eq}`eq-hse` are unchanged.

If instead the gas density is the deprojected SZ pressure divided by an X-ray temperature,
$n_e=P_e/k_BT$ with $P_e\propto d_A^{-1}$, then $M_{\rm gas}(<\theta)\propto d_A^{2}$. So
$p_{\rm gas}=5/2$ for X-ray gas masses and 2 for SZ-derived ones (`gas.distance_exponent`).

### Stellar mass: $M_\star(<\theta)\propto d_L^2$

The stellar mass is a luminosity times a stellar mass-to-light ratio, $M_\star=\Upsilon L$, with
$L=4\pi d_L^2F$. At fixed $z$ and colour, $\Upsilon$ and the $k$-correction (the change of band due
to the redshift) are fixed, so $M_\star(<\theta)\propto d_L^2$, i.e. $p_\star=2$.

### Summary at fixed angle

$$
M^{(2)}(<\theta)=s^{p_M}M^{(1)}(<\theta),\qquad
M_{\rm gas}^{(2)}(<\theta)=s^{5/2}M_{\rm gas}^{(1)}(<\theta),\qquad
M_\star^{(2)}(<\theta)=s^{2}M_\star^{(1)}(<\theta) .
$$ (eq-fixedangle)

For clarity the next sections use $s^{p_M}$ and $s^{5/2}$. In general, replace
$s^{p_M}$ by the total-mass factor $Q$ of {eq}`eq-qcal` and $5/2$ by $p_{\rm gas}$ everywhere
(with $t$, $\alpha_M$ and $\eta$ defined in Sections 3 and 4):
$t^{3-\alpha_M}=Q\,s^{-3}\rho_{\rm ref}^{(1)}/\rho_{\rm ref}^{(2)}$,
$M_\Delta^{(2)}=Q\,t^{\alpha_M}M_\Delta^{(1)}$,
$f_{\rm gas}^{(2)}=s^{p_{\rm gas}}Q^{-1}t^{\eta_{\rm gas}}f_{\rm gas}^{(1)}$ and
$f_\star^{(2)}=s^{2}Q^{-1}t^{\eta_\star}f_\star^{(1)}$.
{eq}`eq-fixedangle` holds at *any* angle, so the whole angular profile of each quantity is rescaled
by a constant. What changes the problem is that the aperture $\theta_\Delta$ itself depends on the
cosmology.

## 3. Re-solving the overdensity radius

In each cosmology the aperture is defined by

$$
M(<r_\Delta)=\frac{4\pi}{3}\,\Delta\,\rho_{\rm ref}(z)\,r_\Delta^3,\qquad r_\Delta=d_A\,\theta_\Delta .
$$ (eq-def)

Let $M^{(1)}(<\theta)$ be the mass profile measured in angle in $\mathcal{C}^{(1)}$, and
$t\equiv\theta_\Delta^{(2)}/\theta_\Delta^{(1)}$ the ratio of the two angular apertures. By
{eq}`eq-fixedangle`, $M^{(2)}(<\theta)=s^{p_M}M^{(1)}(<\theta)$ at every $\theta$. Writing
{eq}`eq-def` in $\mathcal{C}^{(2)}$ and dividing by the same equation in $\mathcal{C}^{(1)}$,

$$
\frac{s^{p_M}M^{(1)}(<t\,\theta_\Delta^{(1)})}{M^{(1)}(<\theta_\Delta^{(1)})}
=\frac{\rho_{\rm ref}^{(2)}}{\rho_{\rm ref}^{(1)}}\,\frac{(s d_A^{(1)}t\,\theta_\Delta^{(1)})^3}{(d_A^{(1)}\theta_\Delta^{(1)})^3}
=\frac{\rho_{\rm ref}^{(2)}}{\rho_{\rm ref}^{(1)}}\,s^3t^3 .
$$

With the normalised profile $\hat M(t)\equiv M^{(1)}(<t\,\theta_\Delta^{(1)})/M^{(1)}(<\theta_\Delta^{(1)})$
the exact condition is

$$
\boxed{\;\hat M(t)=s^{3-p_M}\,\frac{\rho_{\rm ref}^{(2)}(z)}{\rho_{\rm ref}^{(1)}(z)}\,t^3\;}
$$ (eq-exact)

For a Navarro–Frenk–White (NFW) profile with scale radius $r_s$ and concentration
$c_\Delta\equiv r_\Delta/r_s$, $\hat M(t)=m(c_\Delta t)/m(c_\Delta)$ with $m(x)=\ln(1+x)-x/(1+x)$.

Near the aperture, approximate the enclosed mass as a power law, $M(<r)\propto r^{\alpha_M}$, i.e.
$\hat M(t)=t^{\alpha_M}$, with $\alpha_M$ the local logarithmic slope

$$
\alpha_M=\left.\frac{d\ln M}{d\ln r}\right|_{r_\Delta},\qquad
\alpha_M^{\rm NFW}=\frac{c_\Delta^2}{(1+c_\Delta)^2\,m(c_\Delta)} .
$$

Then {eq}`eq-exact` becomes $t^{\alpha_M}=s^{3-p_M}(\rho_{\rm ref}^{(2)}/\rho_{\rm ref}^{(1)})t^3$, i.e.

$$
\boxed{\;t^{\,3-\alpha_M}=s^{\,p_M-3}\,\frac{\rho_{\rm ref}^{(1)}(z)}{\rho_{\rm ref}^{(2)}(z)}\;}
$$ (eq-t)

which is the BaryCon formula, with $\rho_{\rm ref}$ set by the overdensity definition. Since
$\alpha_M<3$ for any physical profile, the solution is unique. The physical aperture changes by
$r_\Delta^{(2)}/r_\Delta^{(1)}=s\,t$.

## 4. Transformed masses and fractions

**Total mass.** $M_\Delta^{(2)}=M^{(2)}(<\theta_\Delta^{(2)})=s^{p_M}M^{(1)}(<t\,\theta_\Delta^{(1)})$, so
$M_\Delta^{(2)}=s^{p_M}\,t^{\alpha_M}\,M_\Delta^{(1)}$ (equivalently, from {eq}`eq-def`,
$M_\Delta^{(2)}=(\rho_{\rm ref}^{(2)}/\rho_{\rm ref}^{(1)})\,s^3t^3M_\Delta^{(1)}$, the same by {eq}`eq-t`).

**Gas and stellar masses.** Let the enclosed fraction $f(<r)\equiv M_X(<r)/M(<r)$ of a component
$X$ (gas or stars) have local logarithmic slope $\eta$, $f(<r)\propto r^{\eta}$, so that
$M_{\rm gas}(<r)\propto r^{\alpha_M+\eta_{\rm gas}}$ and $M_\star(<r)\propto r^{\alpha_M+\eta_\star}$.
Within one cosmology the slope in $\theta$ equals the slope in $r$, so
$M_{\rm gas,\Delta}^{(2)}=s^{5/2}t^{\alpha_M+\eta_{\rm gas}}M_{\rm gas,\Delta}^{(1)}$ and
$M_{\star,\Delta}^{(2)}=s^{2}t^{\alpha_M+\eta_\star}M_{\star,\Delta}^{(1)}$.

**Fractions.** Dividing by the total mass,

$$
\boxed{\;f_{\rm gas}^{(2)}=s^{5/2-p_M}\,t^{\eta_{\rm gas}}\,f_{\rm gas}^{(1)},\qquad
f_\star^{(2)}=s^{2-p_M}\,t^{\eta_\star}\,f_\star^{(1)}\;}
$$

## 5. A change of $h$ alone

With $\Omega_{m,0}$, the dark-energy density parameter $\Omega_\Lambda$ and $w$ fixed, $E(z)$ is
unchanged and every distance scales as $c/H_0\propto h^{-1}$: $s=h^{(1)}/h^{(2)}$ and
$\rho_{\rm ref}^{(1)}/\rho_{\rm ref}^{(2)}=s^2$ for both $\rho_c\propto h^2E^2$ and
$\rho_m\propto\Omega_{m,0}h^2(1+z)^3$. {eq}`eq-t` gives $t^{3-\alpha_M}=s^{p_M-1}$, so
**$t=1$ exactly when $p_M=1$**, independently of $\alpha_M$ and $\eta$: the profile shape drops out.
Then

$$
M_\Delta\propto s\propto h^{-1},\qquad f_{\rm gas}\propto s^{3/2}\propto h^{-3/2},\qquad f_\star\propto s\propto h^{-1},
$$

and $M_{\rm gas}\propto h^{-5/2}$, $M_\star\propto h^{-2}$, $r_\Delta\propto h^{-1}$. The reason: for
$p_M=1$ the mean density inside a fixed angle, $M/r^3\propto s^{-2}$, scales exactly like the
reference density, $\propto h^2$, so the same angle still encloses the same overdensity. For
$p_M\neq1$, $t=s^{(p_M-1)/(3-\alpha_M)}$ and the result depends on $\alpha_M$: for
$p_M=1/2$, $M_\Delta\propto h^{-0.29}$ and $f_{\rm gas}\propto h^{-1.93}$ ($\alpha_M=0.9$,
$\eta_{\rm gas}=0.3$).

## 6. Numerical checks

Re-computed with {func}`barycon.conversions.cosmology_factors` (December 2026): every number below
agrees with the note to the last digit. Flat ΛCDM without radiation; $\mathcal{C}^{(1)}$ is
$(h,\Omega_{m,0})=(0.70,0.30)$ unless stated, "Planck18" $=(0.6766, 0.30966)$. $c_{500}$ is the NFW
concentration at $r_{500c}$.

Local slope of the NFW enclosed mass at $r_{500c}$:

| $c_{500}$ | 2 | 3 | 4 | 5 |
|---|---|---|---|---|
| $\alpha_M$ | 1.029 | 0.884 | 0.791 | 0.725 |

Factors $X^{(2)}/X^{(1)}$ from {eq}`eq-t` with $\alpha_M=0.9$, $\eta_{\rm gas}=0.3$, $\eta_\star=0$,
$p_M=1$, $\rho_{\rm ref}=\rho_c$:

| $\mathcal{C}^{(1)}\to\mathcal{C}^{(2)}$ | $z$ | $s$ | $t$ | $M_\Delta$ | $f_{\rm gas}$ | $f_\star$ |
|---|---|---|---|---|---|---|
| $(0.70,0.30)\to$ Planck18 | 0.1 | 1.0338 | 0.9993 | 1.0332 | 1.0510 | 1.0338 |
| | 1.0 | 1.0287 | 0.9951 | 1.0242 | 1.0419 | 1.0287 |
| $\Omega_{m,0}$ 0.30 → 0.35 | 0.1 | 0.9963 | 0.9964 | 0.9931 | 0.9934 | 0.9963 |
| | 1.0 | 0.9720 | 0.9764 | 0.9513 | 0.9514 | 0.9720 |
| $h$ 0.70 → 0.6766 | any | 1.0346 | 1.0000 | 1.0346 | 1.0523 | 1.0346 |

For $h$ only at $z=0.3$: $p_M=0.9$ gives $t=0.99838$, $M_\Delta=1.0296$; $p_M=1.1$ gives
$t=1.00162$, $M_\Delta=1.0396$.

**Power law versus exact NFW.** Solving {eq}`eq-exact` with the NFW $\hat M(t)$ for $c_{500}=2$ and 4
at $z=0.1$, 1 and 2, the mass factor of {eq}`eq-t` (with the matching $\alpha_M^{\rm NFW}$) agrees to
$1.6\times10^{-7}$ for $(0.70,0.30)\to$ Planck18 at $z=0.1$, to $1\times10^{-5}$ at $z=2$, and to
$2.4\times10^{-4}$ for $\Omega_{m,0}$ 0.30 → 0.35 at $z=2$. Because $|\ln t|\lesssim0.03$, an error of
0.1 in $\alpha_M$ or $\eta$ moves the result by at most $\sim0.3\%$.

## 7. Implementation and limitations

{func}`~barycon.conversions.cosmology_factors` implements the general form (it returns $s$
and $t$ under the keys `distance_ratio` and `aperture_ratio`): $Q$ of {eq}`eq-qcal` from `mass.distance_exponent` ($p_M$, default 1),
`mass.E_exponent` ($\gamma$, default 0) and `mass.calibration_redshift` ($z_c$); $p_{\rm gas}$ from
`gas.distance_exponent` (default 5/2); the reference density of the entry's overdensity, given by
the letter after $\Delta$ in its name: $\rho_c$ for `c` (e.g. 500c), $\Omega_m(z)\rho_c$ for `m`
(e.g. 200m), $\Delta_{\rm vir}(z)\rho_c$ for `vir`, with $\Delta_{\rm vir}(z)$ the virial overdensity
of Bryan & Norman (1998); $\alpha_M$ = the NFW slope at $r_\Delta$ for each halo, from a
concentration–mass relation ({func}`~barycon.conversions.nfw_mass_slope`).

Choices of $p_M$ by method, with $\sigma$ the velocity dispersion of member galaxies and $R$ the
radius at which it is measured:

| total mass from | $p_M$ |
|---|---|
| X-ray hydrostatic, spectroscopic $T$ | 1 |
| hydrostatic, SZ pressure + X-ray density | 1/2 |
| weak lensing (first order in $\Omega_m$) | 1 |
| dynamical ($\sigma^2R/G$) | 1 |
| scaling relation calibrated on direct masses | 1 (with $z_c$, $\gamma$ if known) |
| scaling relation with external normalisation | $k\beta$ |

Not handled: lensing beyond first order ($D_s/D_{ls}$ changes with $\Omega_{m,0}$ and $w$); stellar
masses from SED fits limited by the age of the Universe; several calibration redshifts in one
relation.

(symbols)=
## Symbols

| symbol | meaning |
|---|---|
| $\mathcal{C}^{(1)}$, $\mathcal{C}^{(2)}$; $X^{(1)}$, $X^{(2)}$ | published and target cosmology; quantity $X$ in each |
| $z$ | redshift of the halo (fixed) |
| $\theta$, $\theta_\Delta$ | angle on the sky; angular radius of the aperture $r_\Delta$ |
| $F$, $S(\theta)$, $S_X$ | flux; surface brightness; X-ray surface brightness |
| $T$, $T_X$, $g_t$ | (spectroscopic, X-ray) temperature; reduced tangential shear |
| $d_A$, $d_L$ | angular-diameter and luminosity distance to $z$ |
| $D_l$, $D_s$, $D_{ls}$ | angular-diameter distances lens, sources, lens–sources |
| $s$, $s_c$ | $d_A^{(2)}/d_A^{(1)}$ at $z$ and at $z_c$ ({eq}`eq-a`) |
| $p$; $p_M$, $p_{\rm gas}$, $p_\star$ | distance exponent ({eq}`eq-p`); of total, gas, stellar mass |
| $H(z)$, $H_0$, $h$, $E(z)$ | Hubble rate; its value today; $H_0/(100$ km s⁻¹ Mpc⁻¹); $H(z)/H_0$ |
| $\mathcal{E}$, $\mathcal{E}_c$ | $E^{(2)}/E^{(1)}$ at $z$ and at $z_c$ |
| $\Omega_m(z)$, $\Omega_{m,0}$, $\Omega_\Lambda$, $w$ | matter density parameter at $z$ and today; dark energy; its equation of state |
| $\rho_c$, $\rho_{c,0}$, $\rho_{\rm ref}$ | critical density at $z$ and today; reference density of $\Delta$ |
| $\Delta$, $\Delta_{\rm vir}$ | overdensity factor; virial overdensity |
| $r$, $r_\Delta$, $r_s$, $x$ | physical radius; overdensity radius; NFW scale radius; integration variable |
| $M$, $M_\Delta$ | total mass (enclosed); inside $r_\Delta$ |
| $M_{\rm gas}$, $M_\star$, $M_X$ | gas, stellar mass; mass of component $X$ |
| $f_{\rm gas}$, $f_\star$, $f(<r)$ | gas, stellar fraction inside $r_\Delta$; enclosed fraction |
| $M_{\rm 2D}$, $\bar\kappa$, $\Sigma_{\rm crit}$ | projected mass; mean convergence; critical surface density |
| $n$, $n_e$, $n_H$ | gas, electron, hydrogen number density |
| $P_e$, $y$ | electron pressure; Compton parameter |
| $k_B$, $G$, $c$, $m_p$ | Boltzmann constant, Newton's constant, speed of light, proton mass |
| $\mu$, $\mu_e$ | mean molecular weight; per electron |
| $\Lambda(T,Z)$, $Z$ | X-ray emissivity; metallicity |
| $L$, $L_X$, $V$, $\Upsilon$ | luminosity; X-ray luminosity; emitting volume; mass-to-light ratio |
| $A$, $\mathcal{O}$, $k$, $\beta$, $\gamma$ | scaling relation $M=A(\mathcal{O}d_A^k)^\beta E^\gamma$ |
| $Y_{\rm SZ}$, $Y_X$ | integrated Compton parameter; $M_{\rm gas}T_X$ |
| $z_c$, $M_i$, $\mathcal{O}_i$ | calibration redshift; direct masses and observables of the calibration sample |
| $Q$ | total-mass factor $M^{(2)}(<\theta)/M^{(1)}(<\theta)$ ({eq}`eq-qcal`) |
| $t$ | $\theta_\Delta^{(2)}/\theta_\Delta^{(1)}$ |
| $\hat M(t)$ | normalised mass profile $M^{(1)}(<t\theta_\Delta^{(1)})/M^{(1)}(<\theta_\Delta^{(1)})$ |
| $c_\Delta$, $c_{500}$, $m(x)$ | NFW concentration at $r_\Delta$, at $r_{500c}$; NFW mass function |
| $\alpha_M$, $\eta$ ($\eta_{\rm gas}$, $\eta_\star$) | local slope of $M(<r)$; of $f(<r)$ (gas, stars) |
| $\sigma$, $R$ | velocity dispersion; radius where it is measured |
