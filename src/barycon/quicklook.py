"""Quick-look dictionary interface: every entry as plain arrays in one cosmology.

>>> from barycon import BaryonFractions
>>> bf = BaryonFractions()                            # Planck18, Chabrier IMF
>>> d = bf.gas_data["Wicker2023"]                     # M [Msun/h], f_gas, errors, delta, redshift, ...
>>> band = bf.gas_fits["Popesso2024"]                 # median and 16-84% band of a published fit
>>> res = bf.fit(["Wicker2023", "Arnaud2007"], model="saturating")
>>> fig, ax = bf.plot_gas_fractions_M()

Keys are entry ids (as in ``barycon list``). The dictionaries are built from
:func:`barycon.load` converted with :meth:`~barycon.Collection.to_cosmology` and
:meth:`~barycon.Collection.to_imf`; :meth:`BaryonFractions.entry` returns the underlying
entry, with its metadata and history.
"""
from __future__ import annotations

import numpy as np
from astropy.cosmology import FlatLambdaCDM, Planck18

from . import fitting as _fitting
from .collection import Collection, load
from .dataset import Dataset

__all__ = ["BaryonFractions"]

QUANTITIES = ("f_gas", "f_star")


def _ref(e):
    return f"arXiv:{e.meta.get('arxiv') or ''}|doi:{e.meta.get('doi') or ''}"


class BaryonFractions:
    """Dictionaries of arrays keyed by entry id.

    ``gas_data`` / ``stellar_data`` hold the tabulated entries with ``f_gas`` / ``f_star``;
    ``gas_fits`` / ``stellar_fits`` hold the published relations.

    Parameters
    ----------
    path : path, optional
        Alternative data folder (as in :func:`barycon.load`).
    cosmology : astropy cosmology, optional
        Target cosmology (default Planck18).
    hubble : float, optional
        Use Planck18 with this h instead (ignored if ``cosmology`` is given).
    f_universal : float, optional
        Universal baryon fraction drawn in the gas plots and used by the ``saturating`` fit.
        Default Ob0/Om0 of the target cosmology.
    imf : str or None
        Convert stellar masses to this IMF (default ``"chabrier"``; ``None`` keeps them as published).

    Notes
    -----
    Masses are in Msun/h of the target cosmology, within the entry's own aperture (``delta``):
    entries are not moved to a common overdensity. A data dictionary holds ``M``, ``M_p``,
    ``M_m``, ``M_err`` and ``<q>``, ``<q>_p``, ``<q>_m``, ``<q>_err`` (``q`` is ``f_gas`` or
    ``f_star``; ``_p``/``_m`` are positive 1-sigma deltas, ``_err`` their mean), ``delta``
    (e.g. ``"500c"``), ``region`` (``"sphere"`` or ``"shell"``), ``redshift`` and ``name`` when
    the table has them, ``reference``, ``status`` and ``derived`` (the fraction was computed,
    not published). A fit dictionary holds ``M``, ``<q>`` (median), ``<q>_m``/``<q>_p``
    (16th/84th percentiles), ``delta``, ``region`` and ``reference``.
    """

    def __init__(self, path=None, cosmology=None, hubble=None, f_universal=None, imf="chabrier",
                 apply_default_cuts=True):
        if cosmology is None:
            cosmology = Planck18 if hubble is None else FlatLambdaCDM(
                H0=100 * float(hubble), Om0=Planck18.Om0, Ob0=Planck18.Ob0, Tcmb0=Planck18.Tcmb0)
        self.cosmology = cosmology
        self.hubble = float(cosmology.h)
        self.f_universal = float(cosmology.Ob0 / cosmology.Om0) if f_universal is None else float(f_universal)
        col = load(path, apply_default_cuts=apply_default_cuts).to_cosmology(cosmology)
        if imf:
            col = col.to_imf(imf)
        self.collection = col
        self.gas_data, self.stellar_data, self.gas_fits, self.stellar_fits = {}, {}, {}, {}
        for e in col:
            for q, data, fits in (("f_gas", self.gas_data, self.gas_fits),
                                  ("f_star", self.stellar_data, self.stellar_fits)):
                if q not in e.quantities:
                    continue
                if isinstance(e, Dataset):
                    data[e.id] = self._data_dict(e, q)
                else:
                    fits[e.id] = self._fit_dict(e, q)

    def __repr__(self):
        return (f"BaryonFractions(h={self.hubble:.4f}: {len(self.gas_data)} gas and "
                f"{len(self.stellar_data)} stellar datasets, {len(self.gas_fits)} gas and "
                f"{len(self.stellar_fits)} stellar fits)")

    # ------------------------------------------------------------- builders
    def entry(self, eid):
        """The underlying BaryCon entry (metadata, history, conversions)."""
        return self.collection[eid]

    @staticmethod
    def _data_dict(e, q):
        d = e.get(q, h_units=True)
        out = {"M": d["M"], "M_p": d["M_hi"], "M_m": d["M_lo"], "M_err": 0.5 * (d["M_hi"] + d["M_lo"]),
               q: d["f"], f"{q}_p": d["f_hi"], f"{q}_m": d["f_lo"], f"{q}_err": 0.5 * (d["f_hi"] + d["f_lo"]),
               "delta": e.delta, "region": e.aperture["region"]}
        if "z" in e.table.colnames:
            out["redshift"] = d["z"]
        if "name" in e.table.colnames:
            good = np.isfinite(np.asarray(e.table[e.meta["mass"]["column"]], float)) & \
                   np.isfinite(np.asarray(e.table[q], float))
            out["name"] = [str(n) for n in np.asarray(e.table["name"])[good]]
        out["reference"] = _ref(e)
        out["status"] = e.meta["status"]
        out["derived"] = q in e.meta.get("derived_quantities", [])
        return out

    @staticmethod
    def _fit_dict(e, q):
        lo, hi = e.mass_range(q, 0, h_units=True)
        M = np.geomspace(lo, hi, 50)
        p16, p50, p84 = e.evaluate(M, q, 0, n_samples=2000, h_units=True)
        return {"M": M, q: p50, f"{q}_m": p16, f"{q}_p": p84, "delta": e.delta,
                "region": e.aperture["region"], "reference": _ref(e)}

    # ------------------------------------------------------------ selection
    @staticmethod
    def _select(ids, available, delta):
        """``'all'`` (every entry in a sphere of overdensity ``delta``), one id, a list, or None."""
        if ids is None:
            return []
        if isinstance(ids, str):
            if ids == "all":
                return [k for k, d in available.items() if d["delta"] == delta and d["region"] == "sphere"]
            ids = [ids]
        unknown = sorted(set(ids) - set(available))
        if unknown:
            raise ValueError(f"Unknown id(s) {unknown}; available: {sorted(available)}")
        return list(ids)

    def _dicts(self, quantity):
        if quantity not in QUANTITIES:
            raise ValueError(f"quantity must be one of {QUANTITIES}")
        if quantity == "f_gas":
            return self.gas_data, self.gas_fits
        return self.stellar_data, self.stellar_fits

    # -------------------------------------------------------------- fitting
    def fit(self, ids, model="power_law", quantity="f_gas", **kw):
        """Fit the points of one or more entries with :func:`barycon.fit`.

        ``ids``: one id or a list of ids of :attr:`gas_data` (or :attr:`stellar_data` with
        ``quantity="f_star"``), all with the same aperture. ``model``: ``"power_law"``,
        ``"saturating"`` or ``"double_power_law_z"``. Other keywords go to :func:`barycon.fit`
        (``scatter=True``, ``mass_errors=True``, ``pivot=...``, ``p0=...``). Returns a
        :class:`~barycon.FitResult` (``.params``, ``.errors``, ``.popt``, ``.cov``,
        ``.summary()``, ``.plot(ax=...)``).
        """
        data, _ = self._dicts(quantity)
        if isinstance(ids, str) and ids == "all":
            raise ValueError("pass the ids to fit explicitly (one aperture at a time)")
        ids = self._select(ids, data, None)
        kw.setdefault("fb", self.f_universal)
        return _fitting.fit(Collection(self.collection[i] for i in ids), model=model, quantity=quantity, **kw)

    # ------------------------------------------------------------- plotting
    def plot(self, quantity="f_gas", sources="all", fit_sources="all", x="M", delta="500c", ax=None,
             figsize=(10, 8), save_path=None, **kw):
        """Plot entries against mass (``x="M"``, Msun/h) or redshift (``x="z"``).

        ``sources`` / ``fit_sources``: ``"all"`` (every entry in a sphere of overdensity
        ``delta``), one id, a list of ids, or ``None``. Fits are drawn only against mass.
        Pass ``ax`` to draw on existing axes. Other keywords go to
        :meth:`barycon.Collection.plot`. Returns ``(fig, ax)``.
        """
        import matplotlib.pyplot as plt
        data, fits = self._dicts(quantity)
        ids = self._select(sources, data, delta)
        if x == "M":
            ids += self._select(fit_sources, fits, delta)
        if ax is None:
            _, ax = plt.subplots(figsize=figsize, constrained_layout=True)
        kw.setdefault("universal", self.f_universal if quantity == "f_gas" else None)
        Collection(self.collection[i] for i in ids).plot(quantity, ax=ax, x=x, **kw)
        if save_path:
            ax.get_figure().savefig(save_path, dpi=300, bbox_inches="tight")
        return ax.get_figure(), ax

    def plot_gas_fractions_M(self, sources="all", fit_sources="all", delta="500c", **kw):
        """Gas fractions against mass [Msun/h]: points and published fits (see :meth:`plot`)."""
        fig, ax = self.plot("f_gas", sources, fit_sources, "M", delta, **kw)
        ax.set_ylim(0, 0.25)
        return fig, ax

    def plot_gas_fractions_z(self, sources="all", delta="500c", **kw):
        """Gas fractions against redshift (entries with a ``z`` column; see :meth:`plot`)."""
        fig, ax = self.plot("f_gas", sources, None, "z", delta, **kw)
        ax.set_ylim(0, 0.25)
        return fig, ax

    def plot_stellar_fractions(self, sources="all", fit_sources="all", delta="500c", **kw):
        """Stellar fractions against mass [Msun/h]: points and published fits (see :meth:`plot`)."""
        return self.plot("f_star", sources, fit_sources, "M", delta, **kw)
