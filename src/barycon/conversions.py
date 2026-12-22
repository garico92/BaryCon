r"""Homogenisation utilities: cosmology, overdensity definition, aperture, IMF.

Design rule: **nothing is converted silently**. Each function below returns the
converted values *and* every :class:`~barycon.dataset.Dataset` method that uses
them appends a human-readable line to ``dataset.history``.

Physics summary (see ``docs/homologation.md`` and ``docs/notes/cosmology_rescaling.pdf``)
-------------------------------------------------------------------------------------------
Observations measure quantities inside a fixed *angular* aperture :math:`\theta`.
Changing cosmology at fixed redshift rescales the angular-diameter distance by
:math:`s \equiv d_A^{(2)}(z)/d_A^{(1)}(z)`, from the cosmology :math:`\mathcal{C}^{(1)}`
(``cosmo_from``) to :math:`\mathcal{C}^{(2)}` (``cosmo_to``); the luminosity distance scales identically
at fixed z. A quantity with distance exponent :math:`p` changes as :math:`X^{(2)}=s^p X^{(1)}`,
so that inside a fixed angle

* total mass :math:`M^{(2)} = Q\,M^{(1)}` with :math:`Q = s^{p_M}\,\mathcal{E}^{\gamma}`,
  :math:`\mathcal{E}\equiv E^{(2)}(z)/E^{(1)}(z)`;
  :math:`p_M = 1` for hydrostatic masses with spectroscopic temperatures, lensing
  (to first order) and dynamical masses, :math:`p_M = 1/2` for hydrostatic masses
  from SZ pressure and X-ray density; :math:`\gamma` is the explicit :math:`E(z)`
  exponent of a scaling relation (0 otherwise);
* gas mass :math:`M_{\rm gas} \propto d_A^{p_{\rm gas}}`, :math:`p_{\rm gas}=5/2`
  from X-ray emission measure, :math:`2` from SZ pressure over X-ray temperature;
* stellar mass :math:`M_\star \propto d_L^2 \propto d_A^2` (luminosity).

The overdensity radius is then re-solved, because the threshold
:math:`\Delta\,\rho_{\rm ref}(z)` also changes (:math:`\rho_{\rm ref}=\rho_c`,
:math:`\Omega_m(z)\rho_c`, or :math:`\Delta_{\rm vir}(z)\rho_c`). Writing
:math:`M(<r) \propto r^{\alpha_M}` and :math:`f(<r) \propto r^{\eta}` locally
around :math:`r_\Delta`, the aperture becomes :math:`\theta_\Delta^{(2)} = t\,\theta_\Delta^{(1)}` with

.. math:: t^{3-\alpha_M} = Q\,s^{-3}\,
          \frac{\rho_{\rm ref}^{(1)}(z)}{\rho_{\rm ref}^{(2)}(z)},

and :math:`M_\Delta \to Q\,t^{\alpha_M} M_\Delta`,
:math:`f_{\rm gas} \to s^{p_{\rm gas}} Q^{-1} t^{\eta_{\rm gas}} f_{\rm gas}`,
:math:`f_\star \to s^{2} Q^{-1} t^{\eta_\star} f_\star`. By default
:math:`\alpha_M` is the NFW slope at :math:`r_\Delta` for each halo
(:func:`nfw_mass_slope`); :math:`\eta` is the slope of the *enclosed* fraction.

For a pure change of :math:`h`, :math:`t=1` exactly **only if** :math:`Q\propto s`
(:math:`p_M=1`, :math:`\gamma` irrelevant), and then
:math:`M\propto h^{-1}`, :math:`f_{\rm gas}\propto h^{-3/2}`,
:math:`f_\star\propto h^{-1}` for any profile. For :math:`p_M\neq1`,
:math:`t=s^{(p_M-1)/(3-\alpha_M)}` and the result depends on :math:`\alpha_M`.
"""
from __future__ import annotations

import re
from typing import Callable, Union

import numpy as np
from astropy import units as u
from scipy.optimize import brentq

from .cosmology import get_cosmology

ArrayLike = Union[float, np.ndarray]
SlopeLike = Union[float, Callable[[np.ndarray], np.ndarray]]

__all__ = [
    "distance_ratio",
    "cosmology_factors",
    "nfw_mass_slope",
    "hse_bias_factors",
    "parse_delta",
    "delta_threshold",
    "concentration",
    "convert_mass_definition",
    "radius_ratio",
    "convert_gas_fraction_aperture",
    "convert_stellar_fraction_aperture",
    "fraction_errors",
    "fbcg_akino22",
    "IMF_TO_CHABRIER",
    "imf_factor",
]

# --------------------------------------------------------------------------
# 1. Cosmology rescaling at fixed observables
# --------------------------------------------------------------------------

#: Local log-slope of M(<r) at r500c used when no mass is available to compute the
#: NFW slope (NFW with c500~3; 1.03 for c500=2, 0.79 for c500=4).
ALPHA_M_DEFAULT = 0.9
#: Default local log-slope of the enclosed gas fraction profile near r500c.
ETA_GAS_DEFAULT = 0.3
#: Default local log-slope of the enclosed stellar fraction profile near r500c.
ETA_STAR_DEFAULT = 0.0


def distance_ratio(z: ArrayLike, cosmo_from, cosmo_to) -> np.ndarray:
    """Distance ratio :math:`s = d_A^{(2)}(z)/d_A^{(1)}(z)`.

    From ``cosmo_from`` (1) to ``cosmo_to`` (2); identical for :math:`d_L` at fixed redshift.
    """
    c1, c2 = get_cosmology(cosmo_from), get_cosmology(cosmo_to)
    z = np.atleast_1d(np.asarray(z, dtype=float))
    zz = np.where(z <= 0, 1e-4, z)  # ratio is finite as z -> 0 (c/H0 limit)
    return (c2.angular_diameter_distance(zz) / c1.angular_diameter_distance(zz)).decompose().value


def cosmology_factors(
    z: ArrayLike,
    cosmo_from,
    cosmo_to,
    *,
    delta: str = "500c",
    mass: ArrayLike | None = None,
    mass_distance_exponent: float = 1.0,
    mass_E_exponent: float = 0.0,
    mass_calibration_redshift: float | None = None,
    gas_distance_exponent: float = 2.5,
    alpha_M: SlopeLike | None = None,
    eta_gas: float = ETA_GAS_DEFAULT,
    eta_star: float = ETA_STAR_DEFAULT,
    cm_model: str = "duffy08",
) -> dict:
    r"""Multiplicative factors to move a measurement between cosmologies.

    The derivation is in the documentation (*Derivation: halo masses and baryon fractions
    varying cosmology*, ``docs/notes/cosmology_rescaling.md``, also as PDF).

    Parameters
    ----------
    z : float or array
        Redshift(s) of the objects.
    cosmo_from, cosmo_to : cosmology specs (see :func:`barycon.get_cosmology`)
    delta : str
        Overdensity of the aperture (``'500c'``, ``'200m'``, ``'vir'``). Sets the
        reference density whose change moves the aperture: :math:`\rho_c(z)`,
        :math:`\Omega_m(z)\rho_c(z)`, or :math:`\Delta_{\rm vir}(z)\rho_c(z)`.
    mass : array, optional
        Total masses :math:`M_\Delta` (physical Msun, ``cosmo_from``), used only to
        compute the NFW slope when ``alpha_M`` is ``None``.
    mass_distance_exponent : float
        :math:`p_M` in :math:`M(<\theta)\propto d_A^{p_M}`: 1 for hydrostatic masses
        with spectroscopic temperatures, weak lensing (to first order) and dynamical
        masses; 1/2 for hydrostatic masses from SZ pressure and X-ray density;
        :math:`k\beta` for a scaling relation :math:`M\propto(\mathcal{O}d_A^k)^\beta`
        whose normalisation is held fixed. Only :math:`p_M=1` leaves the aperture
        unchanged for a pure change of :math:`h`.
    mass_E_exponent : float
        :math:`\gamma` of an explicit :math:`E(z)^\gamma` factor in the mass–observable
        relation (0 if none).
    mass_calibration_redshift : float, optional
        Redshift :math:`z_c` of the sample that calibrated the relation, if the
        calibration masses themselves move with the cosmology (:math:`p=1`). Then
        :math:`Q = s^{p_M}s_c^{1-p_M}(\mathcal{E}/\mathcal{E}_c)^{\gamma}` with
        :math:`\mathcal{E}=E^{(2)}/E^{(1)}` and :math:`s_c`, :math:`\mathcal{E}_c` at :math:`z_c`,
        which is :math:`s` at :math:`z=z_c`. ``None``: normalisation held fixed,
        :math:`Q = s^{p_M}\mathcal{E}^{\gamma}`.
    gas_distance_exponent : float
        :math:`p_{\rm gas}` in :math:`M_{\rm gas}(<\theta)\propto d_A^{p_{\rm gas}}`:
        5/2 from the X-ray emission measure, 2 from SZ pressure over X-ray temperature.
    alpha_M : float, callable or None
        Local slope :math:`d\ln M/d\ln r` at :math:`r_\Delta`. ``None`` (default): the
        NFW slope from the c–M relation ``cm_model`` if ``mass`` is given
        (:func:`nfw_mass_slope`), else ``ALPHA_M_DEFAULT``. A callable receives ``mass``.
    eta_gas, eta_star : float
        Local slopes :math:`d\ln f/d\ln r` of the **enclosed** fractions
        :math:`f_{\rm gas}(<r)`, :math:`f_\star(<r)` at :math:`r_\Delta`.

    Returns
    -------
    dict with keys ``mass``, ``f_gas``, ``f_star``, ``M_gas``, ``M_star``,
    ``radius`` (physical), ``aperture_ratio`` (:math:`t`, angular aperture ratio),
    ``distance_ratio`` (:math:`s`),
    ``Q`` (total-mass factor at fixed angle) and ``alpha_M`` (slope used).
    """
    c1, c2 = get_cosmology(cosmo_from), get_cosmology(cosmo_to)
    z = np.atleast_1d(np.asarray(z, dtype=float))
    M = None if mass is None else np.atleast_1d(np.asarray(mass, dtype=float))
    if M is not None:
        z = np.broadcast_to(z, np.broadcast_shapes(z.shape, M.shape)).copy()
        M = np.broadcast_to(M, z.shape)
    dist_ratio = distance_ratio(z, c1, c2)
    pM = mass_distance_exponent
    R = c2.efunc(z) / c1.efunc(z)
    if mass_calibration_redshift is None:
        Q = dist_ratio**pM * R**mass_E_exponent
    else:
        zc = float(mass_calibration_redshift)
        dist_ratio_c = distance_ratio(zc, c1, c2)
        Rc = c2.efunc(zc) / c1.efunc(zc)
        Q = dist_ratio**pM * dist_ratio_c ** (1.0 - pM) * (R / Rc) ** mass_E_exponent
    thr_ratio = delta_threshold(delta, z, c1) / delta_threshold(delta, z, c2)  # rho_ref^(1) / rho_ref^(2)
    if alpha_M is None:
        if M is None:
            alpha = np.full(z.shape, ALPHA_M_DEFAULT)
        else:
            alpha = nfw_mass_slope(M, z, delta, c1, cm_model=cm_model)
            alpha = np.where(np.isfinite(alpha), alpha, ALPHA_M_DEFAULT)
    elif callable(alpha_M):
        alpha = np.asarray(alpha_M(M), dtype=float)
    else:
        alpha = np.asarray(alpha_M, dtype=float)
    ap_ratio = (Q * dist_ratio**-3.0 * thr_ratio) ** (1.0 / (3.0 - alpha))
    pg = gas_distance_exponent
    return {
        "distance_ratio": dist_ratio,
        "aperture_ratio": ap_ratio,
        "Q": Q,
        "alpha_M": np.broadcast_to(alpha, z.shape),
        "mass": Q * ap_ratio**alpha,
        "radius": dist_ratio * ap_ratio,
        "M_gas": dist_ratio**pg * ap_ratio ** (alpha + eta_gas),
        "M_star": dist_ratio**2.0 * ap_ratio ** (alpha + eta_star),
        "f_gas": dist_ratio**pg / Q * ap_ratio**eta_gas,
        "f_star": dist_ratio**2.0 / Q * ap_ratio**eta_star,
    }


def hse_bias_factors(
    b: float,
    *,
    alpha_M: float = ALPHA_M_DEFAULT,
    eta_gas: float = ETA_GAS_DEFAULT,
    eta_star: float = ETA_STAR_DEFAULT,
) -> dict:
    """Factors to correct hydrostatic masses for a mass bias ``M_HSE=(1-b) M_true``.

    The true mass inside the *same* radius is larger by ``k = 1/(1-b)``; the
    overdensity radius therefore grows by ``s = k**(1/(3-alpha_M))``.
    """
    k = 1.0 / (1.0 - b)
    s = k ** (1.0 / (3.0 - alpha_M))
    return {
        "mass": k * s**alpha_M,
        "radius": s,
        "f_gas": s**eta_gas / k,
        "f_star": s**eta_star / k,
    }


# --------------------------------------------------------------------------
# 2. Overdensity definitions and NFW mass conversion
# --------------------------------------------------------------------------

_DELTA_RE = re.compile(r"^\s*(\d+(?:\.\d+)?)\s*([cm])\s*$")


def parse_delta(delta: str) -> tuple:
    """Parse ``'500c'``, ``'200m'``, ``'2500c'`` or ``'vir'``."""
    if str(delta).lower() == "vir":
        return ("vir", "c")
    m = _DELTA_RE.match(str(delta))
    if not m:
        raise ValueError(f"Cannot parse overdensity {delta!r}; use e.g. '500c', '200m', 'vir'")
    return float(m.group(1)), m.group(2)


def _rho_crit(z, cosmo) -> np.ndarray:
    return cosmo.critical_density(z).to(u.Msun / u.Mpc**3).value


def delta_threshold(delta: str, z: ArrayLike, cosmo) -> np.ndarray:
    """Density threshold :math:`\\Delta\\,\\rho_{\\rm ref}(z)` in Msun/Mpc^3."""
    cosmo = get_cosmology(cosmo)
    z = np.atleast_1d(np.asarray(z, dtype=float))
    val, ref = parse_delta(delta)
    rc = _rho_crit(z, cosmo)
    if val == "vir":  # Bryan & Norman (1998)
        x = cosmo.Om(z) - 1.0
        return (18 * np.pi**2 + 82 * x - 39 * x**2) * rc
    if ref == "c":
        return val * rc
    return val * cosmo.Om(z) * rc


def _m_nfw(x):
    return np.log1p(x) - x / (1.0 + x)


def concentration(M200c: ArrayLike, z: ArrayLike, cosmo, model: str = "duffy08") -> np.ndarray:
    """Concentration :math:`c_{200c}` for masses in Msun (physical).

    ``model='duffy08'`` uses Duffy et al. (2008), full sample, NFW, 200c.
    Any other string is passed to ``colossus.halo.concentration`` (optional
    dependency), e.g. ``'diemer19'`` or ``'ishiyama21'``.
    """
    cosmo = get_cosmology(cosmo)
    M = np.atleast_1d(np.asarray(M200c, dtype=float))
    z = np.broadcast_to(np.atleast_1d(np.asarray(z, dtype=float)), M.shape)
    if model == "duffy08":
        Mh = M * cosmo.h
        return 5.71 * (Mh / 2e12) ** (-0.084) * (1.0 + z) ** (-0.47)
    try:  # pragma: no cover - optional dependency
        from colossus.cosmology import cosmology as ccos
        from colossus.halo import concentration as cconc
    except ImportError as err:  # pragma: no cover
        raise ImportError("Install colossus to use concentration model %r" % model) from err
    ccos.setCosmology(
        "barycon_tmp",
        params=dict(flat=True, H0=cosmo.H0.value, Om0=cosmo.Om0, Ob0=0.049, sigma8=0.81, ns=0.96),
    )
    return np.array([cconc.concentration(m * cosmo.h, "200c", zz, model=model) for m, zz in zip(M, z)])


def _nfw_convert_one(M200c, c200, z, delta_to, cosmo):
    thr200 = delta_threshold("200c", z, cosmo)[0]
    r200 = (3 * M200c / (4 * np.pi * thr200)) ** (1 / 3)
    rs = r200 / c200
    thr = delta_threshold(delta_to, z, cosmo)[0]

    def g(x):
        return M200c * _m_nfw(x) / _m_nfw(c200) - thr * 4 * np.pi / 3 * (x * rs) ** 3

    x = brentq(g, 1e-3, 1e3)
    return M200c * _m_nfw(x) / _m_nfw(c200), x * rs


def convert_mass_definition(
    M: ArrayLike,
    z: ArrayLike,
    delta_from: str,
    delta_to: str,
    cosmo,
    *,
    cm_model: str = "duffy08",
    c: ArrayLike | None = None,
    return_radius_ratio: bool = False,
):
    """Convert halo masses between overdensity definitions assuming NFW.

    Parameters
    ----------
    M : masses in **physical Msun** for the given ``cosmo``.
    z : redshift(s).
    delta_from, delta_to : e.g. ``'500c'``, ``'200c'``, ``'200m'``, ``'vir'``.
    cosmo : cosmology used to compute the reference densities.
    cm_model : concentration-mass relation (see :func:`concentration`).
    c : optional concentration :math:`c_{200c}` per object (overrides cm_model),
        useful when the paper provides measured concentrations (e.g. Ettori+10).
    return_radius_ratio : also return :math:`r_{\\rm to}/r_{\\rm from}`.
    """
    cosmo = get_cosmology(cosmo)
    M = np.atleast_1d(np.asarray(M, dtype=float))
    z = np.broadcast_to(np.atleast_1d(np.asarray(z, dtype=float)), M.shape).copy()
    out = np.full_like(M, np.nan)
    rr = np.full_like(M, np.nan)
    cc = None if c is None else np.broadcast_to(np.atleast_1d(np.asarray(c, dtype=float)), M.shape)
    for i, (m, zz) in enumerate(zip(M, z)):
        if not np.isfinite(m) or m <= 0:
            continue

        # find M200c (and c200c) such that the 'from' mass matches m
        def mismatch(lnM200):
            M200 = np.exp(lnM200)
            ci = cc[i] if cc is not None else concentration(M200, zz, cosmo, cm_model)[0]
            mf, _ = _nfw_convert_one(M200, ci, zz, delta_from, cosmo)
            return np.log(mf) - np.log(m)

        lnM200 = brentq(mismatch, np.log(m) - 3, np.log(m) + 3)
        M200 = np.exp(lnM200)
        ci = cc[i] if cc is not None else concentration(M200, zz, cosmo, cm_model)[0]
        mt, rt = _nfw_convert_one(M200, ci, zz, delta_to, cosmo)
        _, rf = _nfw_convert_one(M200, ci, zz, delta_from, cosmo)
        out[i], rr[i] = mt, rt / rf
    return (out, rr) if return_radius_ratio else out


def nfw_mass_slope(
    M: ArrayLike, z: ArrayLike, delta: str, cosmo, *, cm_model: str = "duffy08", c: ArrayLike | None = None
) -> np.ndarray:
    r"""Local slope :math:`\alpha_M = d\ln M(<r)/d\ln r` of an NFW halo at :math:`r_\Delta`.

    :math:`\alpha_M = x^2/[(1+x)^2 m(x)]` with :math:`x = r_\Delta/r_s` and
    :math:`m(x)=\ln(1+x)-x/(1+x)`. The concentration comes from ``cm_model`` (or ``c``,
    :math:`c_{200c}` per object); :math:`M_{200c}` is found by fixed-point iteration.
    Vectorised. Typical values at :math:`r_{500c}`: 1.03, 0.88, 0.79 for
    :math:`c_{500}=2, 3, 4`.

    Parameters
    ----------
    M : masses :math:`M_\Delta` in physical Msun for ``cosmo``.
    z : redshift(s).
    delta : overdensity of ``M`` (``'500c'``, ``'200m'``, ``'vir'`` ...).
    cosmo : cosmology of the masses.
    """
    cosmo = get_cosmology(cosmo)
    M = np.atleast_1d(np.asarray(M, dtype=float))
    z = np.broadcast_to(np.atleast_1d(np.asarray(z, dtype=float)), M.shape)
    thr = delta_threshold(delta, z, cosmo) / delta_threshold("200c", z, cosmo)
    cfix = None if c is None else np.broadcast_to(np.atleast_1d(np.asarray(c, dtype=float)), M.shape)
    with np.errstate(invalid="ignore", divide="ignore"):
        M200 = np.where(M > 0, M, np.nan)
        for _ in range(1 if cfix is not None else 8):
            cc = cfix if cfix is not None else concentration(M200, z, cosmo, cm_model)
            target = thr * _m_nfw(cc) / cc**3  # m(x)/x^3 is decreasing in x
            lo, hi = np.full(M.shape, 1e-3), np.full(M.shape, 1e3)
            for _ in range(60):
                mid = np.sqrt(lo * hi)
                up = _m_nfw(mid) / mid**3 > target
                lo, hi = np.where(up, mid, lo), np.where(up, hi, mid)
            x = np.where(np.isfinite(target), np.sqrt(lo * hi), np.nan)
            M200 = M * _m_nfw(cc) / _m_nfw(x)
        return x**2 / ((1.0 + x) ** 2 * _m_nfw(x))


def radius_ratio(M_from, M_to, z, delta_from, delta_to, cosmo) -> np.ndarray:
    """:math:`r_{\\rm to}/r_{\\rm from}` given the masses in the two definitions."""
    thr_f = delta_threshold(delta_from, z, cosmo)
    thr_t = delta_threshold(delta_to, z, cosmo)
    return (np.asarray(M_to) / thr_t / (np.asarray(M_from) / thr_f)) ** (1 / 3)


# --------------------------------------------------------------------------
# 3. Fractions in a different aperture (model-dependent: explicit choices!)
# --------------------------------------------------------------------------


def _eval_slope(eta: SlopeLike, M):
    return eta(M) if callable(eta) else eta


def convert_gas_fraction_aperture(f, r_ratio, eta: SlopeLike, M=None):
    """Move :math:`f_{\\rm gas}(<r)` to a different radius assuming a local
    power law :math:`f_{\\rm gas}(<r)\\propto r^{\\eta}`.

    ``eta`` has **no default**: it is strongly mass dependent (≈0.2–0.4 for
    massive clusters between r500 and r200, X-COP; ≳0.7 for groups, see e.g.
    Popesso et al. 2024 whose r500 and r200 fits imply η≈0.7–1). Pass a float
    or a callable of the (from-aperture) mass.
    """
    return np.asarray(f) * np.asarray(r_ratio) ** _eval_slope(eta, M)


def fbcg_akino22(M500c_msun) -> np.ndarray:
    """Fraction of the stellar mass within r500c that sits in the BCG.

    Ratio of the Akino et al. (2022, Appendix E) BCG and total stellar mass
    regressions (h=0.7, M500c in Msun):
    ``exp(-1.07-0.68) * (M/1e14)**(0.39-0.76)``. Clipped to [0, 0.99].
    """
    M = np.asarray(M500c_msun, dtype=float)
    return np.clip(np.exp(-1.07 - 0.68) * (M / 1e14) ** (0.39 - 0.76), 0.0, 0.99)


def convert_stellar_fraction_aperture(f, M_from, M_to, f_bcg: SlopeLike):
    """Move :math:`f_\\star` between apertures with a BCG + satellites model.

    The BCG (incl. its ICL, if counted) is fully enclosed in both apertures;
    satellites trace the total mass profile. ``f_bcg`` is the fraction of the
    stellar mass inside the *from* aperture contributed by the BCG (float or
    callable of ``M_from``), e.g. :func:`fbcg_akino22`.
    """
    fb = _eval_slope(f_bcg, M_from)
    M_from, M_to = np.asarray(M_from), np.asarray(M_to)
    return np.asarray(f) * (fb * M_from / M_to + (1.0 - fb))


# --------------------------------------------------------------------------
# 4. IMF
# --------------------------------------------------------------------------

#: Multiplicative factors to convert stellar masses to a Chabrier (2003) IMF.
#: From Madau & Dickinson (2014): M(Chabrier)=0.63 M(Salpeter),
#: M(Kroupa)=0.67 M(Salpeter); 'diet Salpeter' = 0.7 Salpeter (Bell+03).
IMF_TO_CHABRIER = {
    "chabrier": 1.0,
    "salpeter": 0.63,
    "kroupa": 0.63 / 0.67,
    "diet_salpeter": 0.63 / 0.70,
}


def imf_factor(imf_from: str, imf_to: str = "chabrier") -> float:
    """Factor to multiply stellar masses/fractions computed with ``imf_from``."""
    f = IMF_TO_CHABRIER
    a, b = imf_from.lower().replace(" ", "_"), imf_to.lower().replace(" ", "_")
    if a not in f or b not in f:
        raise KeyError(f"Unknown IMF; known: {sorted(f)}")
    return f[a] / f[b]


def fraction_errors(M_part, M_part_err, M_tot, M_tot_err):
    """Fraction ``f = M_part / M_tot`` and its 1-sigma errors, by linear error propagation.

    Use it to (re)compute a gas or stellar fraction from tabulated masses, e.g. with your
    own total masses. ``M_part`` and ``M_tot`` are assumed independent.

    Parameters
    ----------
    M_part, M_tot : float or array
        Component mass (gas, stars, BCG, ...) and total mass, in the same units.
    M_part_err, M_tot_err : float, array, or tuple ``(lower, upper)``
        1-sigma errors as magnitudes (not bounds). A single value or array means a
        symmetric error; a ``tuple`` of two values or arrays means an asymmetric error.

    Returns
    -------
    f, f_lo, f_hi : arrays
        The fraction and its lower and upper 1-sigma errors (magnitudes). Because f falls
        as M_tot grows, ``f_lo`` combines the lower error of ``M_part`` with the *upper*
        error of ``M_tot``, and ``f_hi`` the other way round.

    Notes
    -----
    First-order propagation is only reliable for small relative errors: it becomes
    meaningless once sigma(M_tot)/M_tot approaches 1 (then the lower bound of f can be
    negative).

    Examples
    --------
    >>> f, lo, hi = fraction_errors(1.0e13, (0.1e13, 0.2e13), 1.0e14, 0.1e14)
    >>> round(float(f), 3), round(float(lo), 4), round(float(hi), 4)
    (0.1, 0.0141, 0.0224)
    """
    def _split(err):
        if isinstance(err, tuple):
            if len(err) != 2:
                raise ValueError("an asymmetric error must be a (lower, upper) tuple")
            lo, hi = err
        else:
            lo = hi = err
        return np.asarray(lo, dtype=float), np.asarray(hi, dtype=float)

    num = np.asarray(M_part, dtype=float)
    den = np.asarray(M_tot, dtype=float)
    num_lo, num_hi = _split(M_part_err)
    den_lo, den_hi = _split(M_tot_err)
    f = num / den
    f_lo = f * np.hypot(num_lo / num, den_hi / den)
    f_hi = f * np.hypot(num_hi / num, den_lo / den)
    return f, f_lo, f_hi
