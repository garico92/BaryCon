Quick start
===========

BaryCon has two interfaces on top of the same data:

* the **metadata interface** (``barycon.load``): entries with full metadata, explicit and logged
  conversions; recommended for new work.
* the **dictionary interface** (``BaryonFractions``): every entry as plain arrays, keyed by entry
  id, already converted to one cosmology; handy for quick looks.

Every example on this page is run when the documentation is built: what you see under each block
is the actual output of the current version of the package.

Metadata interface
------------------

Load, explore and select
^^^^^^^^^^^^^^^^^^^^^^^^

.. barycon-run::

   import barycon as bc

   col = bc.load()                                  # every bundled entry -> Collection
   print(col)
   col.summary()["id", "type", "quantities", "aperture", "mass_proxy", "H0", "N", "status"].pprint(
       max_lines=-1, max_width=-1)                  # one row per entry

.. barycon-run::

   print(col["Vikhlinin2006"].info())               # full metadata, with caveats

.. barycon-run::

   gas = col.filter(quantity="f_gas", delta="500c", region="sphere")
   hse = gas.filter(mass_proxy="hydrostatic", zmax=0.3)
   two = col.filter(ids=["Wicker2023", "Arnaud2007"], quantity="f_gas")
   print(len(gas), "entries with f_gas in r500c;", len(hse), "hydrostatic at z < 0.3:", hse.ids)
   print(two)

:meth:`~barycon.collection.Collection.filter` selects on quantity, aperture (``delta``, ``region``),
``mass_proxy``, ``kind``, ``data_type``, redshift overlap (``zmin``, ``zmax``), ``status`` and ``ids``.
Quantities flagged as *derived* (e.g. Giodini+09 gas fractions) are excluded unless
``exclude_derived=False``.

Homogenise explicitly
^^^^^^^^^^^^^^^^^^^^^

.. barycon-run::

   gas = gas.homogenize(cosmology="Planck18")       # cosmology -> IMF (Chabrier)
   print(gas["Vikhlinin2006"].history)              # every conversion is logged

.. barycon-run::

   # overdensity: model dependent, so you must say what you assume
   g200 = gas.filter(data_type="points", ids=["Vikhlinin2006", "Arnaud2007"]).to_delta("200c", eta_gas=0.3)
   print(g200["Arnaud2007"].history[-1])

   # hydrostatic bias M_HSE = (1 - b) M_true (only hydrostatic entries are changed)
   hse_b = bc.Collection(e.apply_hse_bias(0.2) for e in gas.filter(mass_proxy="hydrostatic"))
   print(hse_b["Arnaud2007"].history[-1])

   # stellar IMF
   stars = col.filter(quantity="f_star").to_imf("chabrier")
   print(stars["Giodini2009"].history)

See :doc:`/homologation` for the physics and the size of each effect.

Plot
^^^^

.. barycon-run::

   ax = gas.plot("f_gas", universal=0.157)          # f_gas vs M500c [Msun/h], two legends

.. barycon-run::

   ax = gas.plot("f_gas", x="z")                    # f_gas vs redshift

.. barycon-run::
   :width: 55%

   ax = col["Akino2022_relation"].to_cosmology().plot("f_star")   # a published fit, median + 68% band
   ax.set_xscale("log")

Colour identifies the publication (the same in every figure), marker the mass-proxy family; a
``(?)`` after a name marks an entry with ``status: needs_check``. Masses on the x axis are in
:math:`M_\odot/h` of the *current* cosmology (``h_units=True``); call ``to_cosmology`` first.

Get the numbers
^^^^^^^^^^^^^^^

.. barycon-run::

   d = gas["Wicker2023"].get("f_gas", h_units=True)  # dict: M, M_lo, M_hi, f, f_lo, f_hi, z (+ limit, ...)
   print(sorted(d), "\n", d["M"][:3], d["f"][:3])

   tab = gas.to_table("f_gas", h_units=True)         # long astropy Table of all points (+ id, delta, mass_proxy)
   print(len(tab), "rows"); tab[:3].pprint(max_width=-1)

   f16, f50, f84 = col["Popesso2024"].evaluate([1e14, 1e15], "f_gas", n_samples=2000)
   print("Popesso+24 f_gas at 1e14 and 1e15 Msun:", f50.round(3), "68%:", f16.round(3), f84.round(3))

Fit and cite
^^^^^^^^^^^^

.. barycon-run::

   res = hse_b.fit("saturating", scatter=True)      # power_law | saturating | double_power_law_z
   print(res.summary())
   ax = hse_b.plot("f_gas", universal=res.fb)
   res.plot(ax=ax)

.. barycon-run::

   print(two.bibtex())                              # cite what you use

Dictionary interface
--------------------

.. barycon-run::

   from barycon import BaryonFractions
   bf = BaryonFractions()                           # Planck18, Chabrier IMF; or BaryonFractions(hubble=0.7)

   d = bf.gas_data["Wicker2023"]                    # M, M_p/m/err, f_gas, f_gas_p/m/err, delta, redshift, reference
   print(sorted(d))
   band = bf.gas_fits["Akino2022_relation"]         # M, f_gas (median), f_gas_m, f_gas_p (16-84% band)
   print(sorted(band))
   print(bf.entry("Wicker2023").history)            # the underlying BaryCon entry

.. barycon-run::

   fig, ax = bf.plot_gas_fractions_M()              # every entry in r500c; delta="200c" for r200c
   res = bf.fit(["Wicker2023", "Arnaud2007"], model="saturating", scatter=True)
   print(res.summary())
   res.plot(ax=ax)

The four dictionaries (``gas_data``, ``stellar_data`` for tabulated entries, ``gas_fits``,
``stellar_fits`` for published relations) are keyed by entry id. Masses are in :math:`M_\odot/h` of
the target cosmology, within each entry's own aperture (``d["delta"]``): nothing is moved to a
common overdensity. ``*_p``/``*_m`` are positive 1σ deltas in data dictionaries and the 16th/84th
percentiles in fit dictionaries.
