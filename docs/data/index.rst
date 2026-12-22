The data
========

.. include:: ../generated/catalogue_stats.rst

Where the data live
-------------------

.. list-table::
   :header-rows: 1
   :widths: 38 62

   * - Path
     - Content
   * - ``src/barycon/data/observations/``
     - the curated entries: ``<id>.ecsv`` (tables) and ``<id>.yaml`` (fitted relations). This is
       what :func:`barycon.load` reads and what is installed with the package.
   * - ``src/barycon/data/pending/``
     - optional folder for entries in preparation; loaded only with ``load(include_pending=True)`` or
       ``barycon list --pending``.
   * - ``src/barycon/data/references.bib``
     - BibTeX of every publication; key = entry id without suffix (``Landry2013_2500c`` → ``Landry2013``).
   * - ``templates/``
     - ``points_template.ecsv`` and ``relation_template.yaml``, the starting point of a new entry.

Tables: the ECSV format
-----------------------

Tabulated entries (``data_type: points`` or ``binned``) use `ECSV
<https://docs.astropy.org/en/stable/io/ascii/ecsv.html>`__, astropy's self-describing text
format: a commented YAML header (column types and units, then the entry metadata under ``meta``),
followed by a plain space-separated table. It is human readable, diff-friendly and read with
``astropy.table.Table.read(path, format="ascii.ecsv")``.

.. code-block:: text
   :caption: Anatomy of an ECSV entry (``templates/points_template.ecsv``, shortened)

   # %ECSV 1.0
   # ---
   # datatype:                                            <- one line per column
   # - {name: name, datatype: string}
   # - {name: z, datatype: float64}
   # - {name: M_500c, unit: 1e+14 solMass, datatype: float64}
   # - {name: M_500c_lo, unit: 1e+14 solMass, datatype: float64}
   # - {name: M_500c_hi, unit: 1e+14 solMass, datatype: float64}
   # - {name: f_gas, datatype: float64}
   # - {name: f_gas_lo, datatype: float64}
   # - {name: f_gas_hi, datatype: float64}
   # meta: !!omap                                         <- the metadata block (see "Metadata schema")
   # - {id: Author2026}
   # - {reference: 'Author, A., Coauthor, B., et al. 2026, Journal, Vol, Page'}
   # ...
   # - aperture: {delta: 500c, r_inner: null, r_outer: 1.0, region: sphere}
   # - mass: {column: M_500c, definition: 500c, distance_exponent: 1.0, proxy: hydrostatic, ...}
   # - cosmology: {H0: 70.0, Ode0: 0.7, Om0: 0.3}
   # ...
   # schema: astropy-2.0
   name z M_500c M_500c_lo M_500c_hi f_gas f_gas_lo f_gas_hi    <- header row
   ClusterA 0.1 3.1 0.3 0.3 0.11 0.01 0.01                      <- data, one row per object/bin
   ClusterB 0.2 5.2 0.4 0.5 0.12 0.01 0.012

.. _column-conventions:

Column conventions
^^^^^^^^^^^^^^^^^^

.. list-table::
   :header-rows: 1
   :widths: 28 14 58

   * - Column
     - Required
     - Meaning
   * - ``M_<delta>`` (e.g. ``M_500c``)
     - **yes**
     - total mass, named in ``mass.column``; unit ``1e14 solMass`` (any mass unit is accepted and
       converted to :math:`M_\odot` on load)
   * - ``M_<delta>_lo``, ``M_<delta>_hi``
     - recommended
     - lower / upper 1σ errors on the mass, as **positive deltas** (not bounds)
   * - ``f_gas``, ``f_star``, ``f_bcg``, ``f_sat``, ``f_icl``, ``f_b``, ``f_cold``
     - **yes** (each name in ``quantities``)
     - the fractions, dimensionless, in (0, 1)
   * - ``<f>_lo``, ``<f>_hi``
     - recommended (needed to fit)
     - lower / upper 1σ errors on each fraction, positive deltas; for symmetric errors repeat the value
   * - ``z``
     - recommended
     - redshift of each row; must lie within ``redshift.min`` - ``redshift.max``. Without it,
       ``redshift.effective`` (or the middle of the range) is used
   * - ``name``
     - optional
     - object name (string)
   * - ``H0``, ``Om0`` (``Ode0``)
     - optional
     - per-row cosmology, for compilations whose rows come from papers with different cosmologies
       (Grandis2024). They take precedence over ``meta['cosmology']``: each row is converted from its
       own cosmology (:meth:`~barycon.dataset.Dataset.row_cosmologies`)
   * - ``mass_proxy``, ``mass_proxy_details``
     - optional
     - per-row mass proxy, for compilations of several surveys (``mass.proxy: mixed``); values are
       schema proxies (``hydrostatic``, ``weak_lensing``, ...); used for the plot markers
   * - ``slope_<f>``, ``slope_<f>_lo``, ``slope_<f>_hi``
     - optional
     - local logarithmic slope of the fraction at that point (e.g. a published fit evaluated at its
       pivot); drawn as a short segment, dropped by ``to_delta``
   * - ``<f>_limit`` (e.g. ``f_gas_limit``)
     - optional
     - string flag per row: ``upper``, ``lower``, or empty / ``none`` for a measurement; see
       :ref:`limits-convention`. Requires the ``limits`` metadata block
   * - anything else
     - optional
     - keep any useful column from the paper (``M_gas_500c``, ``M_star_500c``, ``R_500c_kpc``,
       ``T_spec``, ``c500``, ``sigma_v``, alternative estimates such as ``f_gas_method1``, 2σ errors ...)
       and explain non-obvious ones in ``description``

Missing values: write ``nan`` for a number (an empty field also works for strings). Rows whose
mass or fraction is not finite or whose mass is ≤ 0 are skipped by
:meth:`~barycon.dataset.Dataset.get`.

.. _limits-convention:

Upper and lower limits
^^^^^^^^^^^^^^^^^^^^^^

A row whose fraction is only a limit is stored in the same table as the measurements:

* the **value** of the limit goes in the quantity column (``f_gas``), as published;
* a string column ``<quantity>_limit`` says what it is: ``upper`` or ``lower``; empty (``""``) or
  ``none`` for an ordinary measurement;
* ``<quantity>_lo`` / ``_hi`` are ``nan`` for limit rows (a limit has no 1σ error);
* the metadata get a ``limits`` block with the one-sided ``confidence`` level (``0.95`` for a 95%
  limit, ``0.9973`` for 3σ) and an optional ``note`` on how the limits were derived. If the paper
  mixes confidence levels, split the entry or convert, and say so in ``caveats``.

.. code-block:: text

   # - {name: f_gas_limit, datatype: string}
   # ...
   # - limits: {confidence: 0.95, note: 'non-detections: 2 sigma above the background'}
   name z M_500c M_500c_lo M_500c_hi f_gas f_gas_lo f_gas_hi f_gas_limit
   G1 0.05 0.3 0.05 0.05 0.031 0.004 0.005 ""
   G2 0.06 0.2 0.04 0.04 0.020 nan nan upper

What the code does with them:

* :meth:`~barycon.dataset.Dataset.get` returns a ``limit`` array (``"upper"``, ``"lower"`` or ``""``);
* conversions (``to_cosmology``, ``to_delta``, ``apply_hse_bias`` ...) rescale limits exactly like
  measurements;
* plots draw them as open markers with an arrow (down for upper, up for lower limits);
* :func:`~barycon.fitting.fit` **excludes** them and says how many in ``FitResult.notes``
  (a censored likelihood is not implemented yet);
* ``barycon validate`` checks the flag values, that the flagged quantity is in ``quantities``, and
  that ``limits`` is present exactly when some row is flagged.

Limits on the *mass* are not supported: put such objects in ``caveats`` or leave them out.

.. _default-cuts:

Default cuts (catalogues)
^^^^^^^^^^^^^^^^^^^^^^^^^

A large catalogue is stored whole, with the columns needed to select it (for example the
contamination probability ``pcont`` and extent likelihood ``ext_like`` of eRASS1). The cut that the
paper itself recommends goes in a ``default_cut`` block of the metadata:

.. code-block:: yaml

   default_cut:
     expression: pcont < 0.5
     note: 'contamination probability below 50%, ~95% purity (Bulbul+24 Sect. 3.3); alternatives ...'

:func:`barycon.load` applies it and logs it in the entry's ``history``. To use another cut, load
every row and select:

.. code-block:: python

   import barycon as bc
   allrows = bc.load(apply_default_cuts=False)["Bulbul2024"]           # all 10440 systems
   pure = allrows.select("(pcont < 0.5) & (ext_like > 6)")             # population sample, Sect. 6
   cosmo = allrows.select("(ext_like > 6) & (z > 0.1) & (z < 0.8)")    # most of the cosmology cuts

The expression may use column names, numbers, comparisons, ``&``, ``|``, ``~`` and parentheses
(:meth:`~barycon.dataset.Dataset.select`); ``barycon validate`` checks that it parses and that its
columns exist. ``BaryonFractions(apply_default_cuts=False)`` does the same for the quick-look
interface.

Fitted relations: the YAML format
---------------------------------

Published fits (``data_type: relation``) are YAML files with two top-level keys: ``meta`` (the
same metadata block) and ``components``, a list of power laws
:math:`f = A\,(M/M_{\rm piv})^{B}`, one per quantity (and, if needed, per sample or redshift bin).

.. code-block:: yaml
   :caption: ``templates/relation_template.yaml`` (shortened)

   meta:
     id: Author2026_relation
     data_type: relation
     quantities: [f_gas]
     # ... same fields as for tables ...
   components:
   - quantity: f_gas
     label: gas
     norm: 0.09               # A
     norm_err_lo: 0.01
     norm_err_hi: 0.01
     slope: 0.25              # B
     slope_err_lo: 0.05
     slope_err_hi: 0.05
     pivot_mass: 3.0e14       # Msun, authors' cosmology
     mass_range: [5.0e13, 1.0e15]
     corr: 0.0                # correlation between ln A and B

The keys of a component are described in :ref:`component-keys`. Asymmetric errors are sampled
with a split normal by :meth:`~barycon.dataset.Relation.evaluate` (``n_samples > 0``).

Metadata
--------

Every entry carries the same metadata block. All fields, their allowed values and their meaning are
listed in :doc:`schema`. The catalogue of every entry, with its metadata, columns, caveats and a
figure, is in :doc:`catalogue`.
