Concepts and data model
=======================

Entries
-------

The unit of BaryCon is the **entry**: *one paper × one aperture*. A paper that gives gas
fractions within both r\ :sub:`500c` and r\ :sub:`2500c` becomes two entries
(``Vikhlinin2006`` and ``Vikhlinin2006_2500c``). Each entry is one file in
``src/barycon/data/observations/`` and is made of

* a **metadata block** (cosmology, aperture, mass proxy, IMF, redshift range, caveats, ...),
  validated against :data:`barycon.schema.SCHEMA` (see :doc:`/data/schema`);
* the **data**: a table (``.ecsv``) or a list of fitted power laws (``.yaml``).

.. list-table::
   :header-rows: 1
   :widths: 15 15 30 40

   * - ``data_type``
     - File
     - Python class
     - Content
   * - ``points``
     - ``.ecsv``
     - :class:`~barycon.dataset.Dataset`
     - one row per object (cluster or group)
   * - ``binned``
     - ``.ecsv``
     - :class:`~barycon.dataset.Dataset`
     - one row per mass bin or stack
   * - ``relation``
     - ``.yaml``
     - :class:`~barycon.dataset.Relation`
     - published fits :math:`f = A\,(M/M_{\rm piv})^{B}`, one *component* per quantity/sample

Both classes derive from :class:`~barycon.dataset.Entry`, which provides the metadata accessors
(``id``, ``cosmology``, ``aperture``, ``delta``, ``quantities``, ``mass_proxy``, ``z_eff``),
``info()``, ``cite()`` and the ``history`` list.

A :class:`~barycon.collection.Collection` is an ordered mapping ``id -> entry`` with filtering,
bulk conversions, plotting, fitting, export (``to_table``) and BibTeX. :func:`barycon.load` returns
the collection of every bundled entry.

Storage conventions
-------------------

* Values are stored **as published**: units, cosmology, aperture and IMF of the original paper.
* Masses are physical :math:`M_\odot` for the authors' cosmology (no hidden *h*). In ECSV files, mass
  columns carry the unit ``1e14 solMass``; they are converted to plain :math:`M_\odot` on load.
* Uncertainties are 1σ and stored as **positive deltas** in ``<col>_lo`` and ``<col>_hi``.
* Fractions are dimensionless numbers in (0, 1).

Transformations
---------------

Every transformation returns a **new** entry (or collection) and appends a line to ``history``:

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Method
     - What it does
   * - ``to_cosmology(target)``
     - re-scale masses and fractions at fixed observables (angular aperture, flux); exact for a
       change of *h*, approximate (local slopes) for Ω\ :sub:`m`
   * - ``to_delta(delta, eta_gas=, f_bcg=)``
     - NFW conversion of the mass definition; fractions need an explicit aperture model
       (``eta_gas`` for gas, ``f_bcg`` for stars) or ``masses_only=True``; shells are refused
   * - ``to_imf(imf)``
     - stellar masses between Chabrier, Salpeter, Kroupa, diet Salpeter
   * - ``apply_hse_bias(b)``
     - hydrostatic masses only: moves mass, radius and fractions for M\ :sub:`HSE` = (1 − b) M
   * - ``Collection.homogenize(cosmology, delta=None, imf="chabrier")``
     - cosmology → IMF → (optionally) overdensity

Relations are converted lazily: the transformation is stored and applied when the relation is
evaluated (:meth:`~barycon.dataset.Relation.evaluate`).

Status of an entry
------------------

Two values: ``complete`` once the metadata and the table have been checked against the paper and
nothing needed is missing (recorded in ``changelog``), and ``incomplete`` otherwise: a new entry,
or something missing or unclear, described in ``caveats``. In :meth:`Collection.plot <barycon.collection.Collection.plot>` the legend
label of such an entry ends with ``(?)`` (``mark_incomplete=False`` to turn it off); what is missing
is in ``entry.info()`` and on the entry's page in the :doc:`/data/catalogue`.
