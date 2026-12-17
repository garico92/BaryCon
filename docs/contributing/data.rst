Contribute data
===============

New measurements, corrections and checks of existing entries are all welcome. The most valuable
contribution is **your own published measurement, entered by you**: nobody knows its conventions
better, and an entry checked by an author of the paper becomes ``status: verified``.

This page explains, step by step, how to add a measurement, and lists every field and every option.

The five rules
--------------

.. admonition:: Read this first
   :class: important

   1. **Store values as published.** Do not rescale to another cosmology, *h*, IMF, aperture or
      hydrostatic bias: record the authors' choices in the metadata instead. BaryCon converts at run
      time, explicitly.
   2. **One paper × one aperture = one entry = one file**, named ``<id>.ecsv`` or ``<id>.yaml``.
   3. **Masses in physical** :math:`M_\odot`, **errors as positive 1σ deltas** in ``<col>_lo`` and ``<col>_hi``.
   4. **Write down every assumption.** If something is unclear in the paper, say so in ``caveats``
      and set ``status: needs_check``: an honest question mark is better than a silent guess.
   5. **Credit the authors**: add the BibTeX of the paper.

Choose how to contribute
------------------------

.. grid:: 1 1 3 3
   :gutter: 2

   .. grid-item-card:: A. No code: issue form

      Open *Issues → New issue → "New dataset"* on
      `GitHub <https://github.com/garico92/BaryCon/issues/new/choose>`__, paste the table (any format,
      or a link) and answer the questions. A maintainer builds the entry and asks you to review it.

   .. grid-item-card:: B. Pull request

      Build the entry yourself, validate it, and open a pull request. Fastest route to a merged
      entry; the rest of this page describes it in detail.

   .. grid-item-card:: C. E-mail

      Send the same information as the issue form (see :ref:`route-a`) to the maintainers
      (G. Aricò, M. Douspis; addresses in ``pyproject.toml``).

.. _route-a:

What the issue form asks (routes A and C)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

* reference (authors, year, journal) and arXiv / DOI;
* quantities: ``f_gas``, ``f_star``, ``f_bcg``, ``f_icl``, ``f_b``, other;
* type of data: individual objects, binned / stacked, or fitted relation (A, slope, pivot);
* aperture / overdensity (e.g. within r500c; shell 0.8-1.2 r2500c; r200m);
* how the total mass was obtained: X-ray hydrostatic, weak lensing, X-ray scaling relation,
  SZ scaling relation, optical richness/luminosity, dynamics, other;
* cosmology assumed in the paper (e.g. H0 = 70, Ωm = 0.3, flat ΛCDM);
* stellar IMF and whether BCG / ICL are included (stellar data only);
* redshift range;
* the data (pasted table or link: VizieR, journal table, GitHub), **with units and error convention**
  (1σ? 90%? bounds?);
* caveats; whether you are an author; whether numbers were read off a figure.

Before you start: what kind of entry?
-------------------------------------

.. list-table::
   :header-rows: 1
   :widths: 38 18 18 26

   * - What the paper gives
     - ``data_type``
     - File / template
     - Example entries
   * - one value per cluster or group
     - ``points``
     - ``.ecsv`` / ``points_template.ecsv``
     - :ref:`Arnaud2007 <entry-Arnaud2007>`, :ref:`Wicker2023 <entry-Wicker2023>`
   * - one value per mass bin or stack
     - ``binned``
     - ``.ecsv`` / ``points_template.ecsv``
     - :ref:`Giodini2009 <entry-Giodini2009>`, :ref:`Reyes2012 <entry-Reyes2012>`
   * - a fitted relation f = A (M/M\ :sub:`piv`)\ :sup:`B`
     - ``relation``
     - ``.yaml`` / ``relation_template.yaml``
     - :ref:`Popesso2024 <entry-Popesso2024>`, :ref:`Akino2022_relation <entry-Akino2022_relation>`
   * - both a table and fits
     - two entries
     - one of each
     - ``Akino2022_clusters`` + ``Akino2022_relation``
   * - the same quantity in two apertures
     - two entries
     - one file per aperture
     - ``Vikhlinin2006`` + ``Vikhlinin2006_2500c``
   * - fractions in a radial shell
     - ``points``
     - ``.ecsv``, ``region: shell``
     - :ref:`Mantz2022 <entry-Mantz2022>`

Step-by-step: a pull request
----------------------------

Step 1. Set up
^^^^^^^^^^^^^^

Fork `garico92/BaryCon <https://github.com/garico92/BaryCon>`__ on GitHub, then:

.. code-block:: bash

   git clone https://github.com/<your-user>/BaryCon
   cd BaryCon
   git checkout -b add-Eckert2019          # one branch per entry
   pip install -e ".[test]"                # editable install + pytest
   barycon list                            # the entries already in the collection

Step 2. Choose the id
^^^^^^^^^^^^^^^^^^^^^

The id is ``<FirstAuthor><Year>[<letter>][_<suffix>]`` and **the file name must be the id**.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Part
     - Rule
   * - ``FirstAuthor``
     - surname of the first author, ASCII letters only (``Aricò`` → ``Arico``, ``Le Brun`` →
       ``LeBrun``, ``Pérez-Ruiz`` → ``PerezRuiz``)
   * - ``Year``
     - 4 digits, year of publication (or of the arXiv version if not yet published)
   * - optional letter
     - to tell apart two papers by the same first author in the same year: ``Eckert2019b``
   * - optional ``_suffix``
     - same paper, different entry: aperture (``_2500c``, ``_200c``), type (``_relation``,
       ``_clusters``). Letters, digits and ``_`` only
   * - BibTeX key
     - the id **up to the first underscore**: ``Landry2013_2500c`` → ``Landry2013``. So a
       disambiguating letter goes before the underscore (``Eckert2019b_200c``)

The id must match ``^[A-Za-z]+[0-9]{4}[A-Za-z0-9_]*$`` and must not be used by another entry
(``barycon validate`` checks both).

Step 3. Copy a template
^^^^^^^^^^^^^^^^^^^^^^^

.. tab-set::

   .. tab-item:: Table (points / binned)

      .. code-block:: bash

         cp templates/points_template.ecsv src/barycon/data/observations/Eckert2019.ecsv

   .. tab-item:: Fitted relation

      .. code-block:: bash

         cp templates/relation_template.yaml src/barycon/data/observations/Eckert2019_relation.yaml

Not ready for the main collection yet? Put the file in ``src/barycon/data/pending/`` (create the
folder): it is loaded only by ``bc.load(include_pending=True)`` and
``barycon list --pending``.

Step 4. Fill in the data
^^^^^^^^^^^^^^^^^^^^^^^^

Two ways, same result. For more than a handful of rows, or if you are not at ease with YAML, use
Python (b): it writes the header, the units and the quoting for you.

(a) By hand, in the text file
"""""""""""""""""""""""""""""

* The ``datatype`` block lists **every column, in the same order as the header row**, with its
  type (``string``, ``float64``, ``int64``) and, for masses, ``unit: 1e+14 solMass``.
* The data rows are space separated; quote strings containing spaces (``"Abell 1795"``); write
  ``nan`` for a missing number.
* Column names and units: see :ref:`column-conventions`. Required: the mass column named in
  ``mass.column`` and one column per quantity in ``quantities``.

(b) With Python
"""""""""""""""""""""""""""""

.. code-block:: python
   :caption: build_Eckert2019.py (values are illustrative)

   import numpy as np
   from astropy.table import Table
   import barycon as bc

   # 1) the table, exactly as published (masses in physical Msun for the paper's cosmology)
   t = Table()
   t["name"] = ["A1795", "A2029", "A2142"]
   t["z"] = [0.062, 0.077, 0.090]
   t["M_500c"] = np.array([5.5, 8.0, 9.2]) * 1e14
   t["M_500c_lo"] = np.array([0.4, 0.6, 0.7]) * 1e14       # positive 1-sigma deltas
   t["M_500c_hi"] = np.array([0.5, 0.6, 0.8]) * 1e14
   t["f_gas"] = [0.121, 0.135, 0.140]
   t["f_gas_lo"] = [0.008, 0.010, 0.011]
   t["f_gas_hi"] = [0.008, 0.011, 0.012]

   # 2) the metadata: every field is explained in Step 5
   meta = {
       "id": "Eckert2019",
       "reference": "Eckert, D., Ghirardini, V., Ettori, S., et al. 2019, A&A 621, A40",
       "bibcode": "2019A&A...621A..40E",
       "doi": "10.1051/0004-6361/201833324",
       "arxiv": "1805.00034",
       "url": "https://arxiv.org/abs/1805.00034",
       "description": "X-COP: 12 massive Planck-selected clusters; hydrostatic masses "
                      "from joint X-ray/SZ profiles.",
       "kind": "observation",
       "data_type": "points",
       "quantities": ["f_gas"],
       "derived_quantities": [],
       "aperture": {"delta": "500c", "region": "sphere", "r_inner": None, "r_outer": 1.0},
       "mass": {"column": "M_500c", "definition": "500c", "proxy": "hydrostatic",
                "proxy_details": "XMM-Newton + Planck SZ, non-parametric HSE",
                "unit": "Msun", "distance_exponent": 1.0},
       "cosmology": {"H0": 70.0, "Om0": 0.3, "Ode0": 0.7},
       "stellar": {"imf": None, "includes_bcg": None, "includes_icl": None},
       "redshift": {"min": 0.04, "max": 0.1, "effective": None},
       "selection": "Planck SZ S/N > 12, 0.04 < z < 0.1",
       "extracted": False,
       "table_source": "Table 1 (journal version)",
       "caveats": [],
       "status": "needs_check",
       "contributors": ["Your Name"],
       "added": "2026-12-17",
       "changelog": [],
       "overlaps_with": [],
   }

   bc.validate_meta(meta)                       # schema check: raises on the first problem
   bc.Dataset(t, meta).write("src/barycon/data/observations/Eckert2019.ecsv")
   # M_* columns are written in units of 1e14 Msun, the metadata in the ECSV header

Keep the script out of the repository (or paste it in the pull request): it documents how the
table was built.

Converting what the paper gives
"""""""""""""""""""""""""""""""

Only **unit and error-format** conversions are allowed; they use the paper's own assumptions.

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - The paper gives
     - Store
   * - symmetric errors ±σ
     - ``_lo = _hi = σ``
   * - asymmetric errors +σ\ :sub:`u` −σ\ :sub:`l`
     - ``_lo = σl``, ``_hi = σu`` (positive numbers)
   * - bounds [x\ :sub:`low`, x\ :sub:`high`]
     - ``_lo = x - x_low``, ``_hi = x_high - x``
   * - errors in dex (σ on log\ :sub:`10` x)
     - ``_lo = x (1 - 10**-σ)``, ``_hi = x (10**σ - 1)``
   * - 90% (or other) confidence errors
     - convert to 1σ (Gaussian: divide 90% errors by 1.645), say so in ``caveats``; optionally keep the
       originals in extra columns (e.g. ``f_gas_90_lo``), as Reyes2012 keeps its 2σ errors
   * - masses in 10\ :sup:`14` h\ :sup:`-1` :math:`M_\odot`
     - divide by the paper's *h* to get physical :math:`M_\odot` (this is a unit change, not a cosmology change)
   * - masses in h\ :sub:`70`\ :sup:`-1` :math:`M_\odot`
     - already physical for H0 = 70: store as is, with ``cosmology.H0: 70``
   * - log\ :sub:`10` M
     - store ``M = 10**logM`` (keep ``log_M`` as an extra column if useful)
   * - component masses but no fractions
     - compute the fractions with :func:`barycon.fraction_errors` (below) and keep the masses as extra
       columns (``M_gas_500c``, ``M_star_500c``)
   * - no error on a value
     - ``nan`` in ``_lo`` / ``_hi`` (the point is plotted but not fitted)
   * - upper or lower limits on a fraction
     - the limit value in ``f_gas``, ``"upper"``/``"lower"`` in ``f_gas_limit``, ``nan`` errors, and a
       ``limits: {confidence: ...}`` block: see :ref:`limits-convention`

Fractions from tabulated masses, with linear error propagation (asymmetric errors as ``(lo, hi)`` tuples):

.. code-block:: python

   from barycon import fraction_errors
   f, f_lo, f_hi = fraction_errors(M_gas, (M_gas_lo, M_gas_hi), M_500, (M_500_lo, M_500_hi))
   t["f_gas"], t["f_gas_lo"], t["f_gas_hi"] = f, f_lo, f_hi

Step 5. Fill in the metadata
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The metadata are grouped in nine blocks. Each field is listed below with what to write; the
complete reference (types, allowed values) is at the end of this step and in :doc:`/data/schema`.

**5.1 Identification**

``id``
   see Step 2.
``reference``
   ``'Surname, I., Surname, I., et al. YEAR, Journal Vol, Page'``.
``bibcode``, ``doi``, ``arxiv``
   ``null`` when unknown. The DOI starts with ``10.`` (no ``https://doi.org/``, no bibcode).
   **Quote the arXiv id** (``'1805.00034'``), otherwise YAML reads a number.
``url``
   the arXiv abstract or journal page.
``description``
   one paragraph: sample and selection, instrument, how the total and the baryonic masses were
   measured, anything non-standard in the definitions.

**5.2 What is measured**

``kind``
   ``observation``. (``simulation`` and ``emulator`` are reserved for model predictions: open an issue first.)
``data_type``
   ``points``, ``binned`` or ``relation`` (see the table above).
``quantities``
   the columns (or components) provided, among ``f_gas`` (hot gas), ``f_star`` (total stellar),
   ``f_bcg`` (BCG), ``f_sat`` (satellites), ``f_icl`` (intracluster light), ``f_b`` (total
   baryons), ``f_cold`` (cold gas).
``derived_quantities``
   the subset that is not directly measured, e.g. gas fractions inferred from scaling relations
   (Giodini2009). Derived quantities are excluded by ``Collection.filter`` by default.

**5.3 Aperture**: where the fractions are measured

``delta``
   ``500c``, ``2500c``, ``200c``, ``200m``, ``vir`` ... (``c`` = critical, ``m`` = mean matter density).
``region``
   ``sphere`` (f within r), ``shell`` (between two radii, never converted), ``cylinder`` (projected).
``r_inner``, ``r_outer``
   in units of r\ :sub:`delta`: sphere ``null`` / ``1.0``; shell 0.8-1.2 r\ :sub:`2500c` → ``0.8`` / ``1.2``.

**5.4 Total mass**

``column``
   the table column with the total mass (e.g. ``M_500c``).
``definition``
   its overdensity, normally equal to ``aperture.delta``.
``proxy``
   how the total mass was obtained:

   .. list-table::
      :header-rows: 1
      :widths: 30 70

      * - ``proxy``
        - Use when the total mass comes from ...
      * - ``hydrostatic``
        - X-ray (or X-ray + SZ) hydrostatic equilibrium, object by object
      * - ``weak_lensing``
        - weak-lensing shear of the object (individual or stacked)
      * - ``xray_scaling_relation``
        - an X-ray observable (L\ :sub:`X`, T\ :sub:`X`, Y\ :sub:`X`, M\ :sub:`gas`) through a scaling relation
      * - ``sz_scaling_relation``
        - an SZ observable (Y\ :sub:`SZ`, SPT ξ) through a scaling relation
      * - ``optical_scaling_relation``
        - richness or optical luminosity through a scaling relation
      * - ``dynamical``
        - galaxy velocity dispersion, caustics, Jeans analysis
      * - ``abundance_matching``
        - abundance matching
      * - ``simulation``
        - a simulation (true halo mass)
      * - ``mixed``
        - different methods for different rows: add per-row ``mass_proxy`` / ``mass_proxy_details`` columns

   A scaling relation calibrated on lensing is still a scaling relation: say ``WL-calibrated`` in
   ``proxy_details`` (the plots then use the lensing marker).
``proxy_details``
   instrument, method, calibration; whether a hydrostatic bias was already applied.
``unit``
   always ``Msun``.
``distance_exponent``
   p\ :sub:`M` in M(<θ) ∝ d\ :sub:`A`\ :sup:`p`\ :sub:`M` at fixed observables (see :doc:`/homologation`).
   ``1.0`` (default) for X-ray hydrostatic masses with spectroscopic temperatures, weak lensing,
   dynamical masses, and scaling relations calibrated on such masses. ``0.5`` for hydrostatic
   masses built from SZ pressure and X-ray density (X-COP-like). ``kβ`` for a relation
   M ∝ (O d\ :sub:`A`\ :sup:`k`)\ :sup:`β` whose normalisation is external (e.g. from simulations).
``E_exponent`` (optional)
   γ of an explicit E(z)\ :sup:`γ` factor in a mass–observable relation (default ``0``).
``calibration_redshift`` (optional)
   redshift of the sample that calibrated the relation, when the calibration masses scale linearly
   with distance: the normalisation then moves with the cosmology.

**Gas** (optional block, for gas entries)

``distance_exponent``
   p\ :sub:`gas` in M\ :sub:`gas`\ (<θ) ∝ d\ :sub:`A`\ :sup:`p`: ``2.5`` (default) for X-ray
   emission-measure gas masses, ``2.0`` when the gas density is SZ pressure over X-ray temperature.

**5.5 Cosmology** assumed by the authors

``H0``, ``Om0``, ``Ode0``
   as in the paper. ``Ode0: null`` (or 1 − Om0) means flat ΛCDM.
``note``
   how you inferred it if the paper is not explicit (and then ``status: needs_check``). Several
   cosmologies (a compilation)? Use the most common one and explain in ``note`` and ``caveats``.

**5.6 Stellar** (stellar entries; ``null`` values for gas-only entries)

``imf``
   ``chabrier``, ``salpeter``, ``kroupa``, ``diet_salpeter`` or ``null`` if unknown.
``includes_bcg``, ``includes_icl``
   ``true``/``false``/``null``. These matter: ICL can change f\ :sub:`star` by up to 50% in groups.

**5.7 Redshift**

``min``, ``max``
   range of the sample; must contain every value of the ``z`` column.
``effective``
   redshift used for rows without ``z`` and for relations; ``null`` → middle of the range.

**5.8 Provenance and quality**

``selection``
   how the sample was selected (flux limit, SZ selection, relaxed systems ...).
``extracted``
   ``true`` if numbers were read off a figure (then say how, e.g. WebPlotDigitizer, in ``caveats``).
``table_source``
   ``'Table 2 (journal version)'``, ``'Eqs. 4-5'``, ``'Fig. 7'``.
``caveats``
   list of strings: everything a careful user must know.
``status``
   ``needs_check`` for a new entry. It becomes ``verified`` at review, once a maintainer (or you,
   if you are an author of the paper) has checked the metadata and the table against the paper.
``contributors``
   your name(s).
``added``
   today, ``'YYYY-MM-DD'`` (quoted).
``changelog``
   ``[]`` for a new entry; one line per later change.
``overlaps_with``
   ids of entries sharing clusters or measurements (avoid double counting in joint fits).

**5.9 Limits** (only if some rows are upper or lower limits)

``limits.confidence``
   one-sided confidence of the limits: ``0.95``, ``0.9973`` ...
``limits.note``
   how the limits were derived.

Do **not** write ``cosmology.name`` yourself unless the paper used an astropy realisation exactly
(e.g. ``Planck18``): the validator then checks that its H0 and Om0 match your numbers.

.. dropdown:: Complete field reference (generated from the schema)
   :open:

   .. include:: ../generated/schema_fields_nolabel.rst

.. admonition:: YAML pitfalls in the ECSV header (when editing by hand)
   :class: warning

   The header uses YAML *flow mappings* such as ``- mass: {column: M_500c, proxy: hydrostatic}``.

   * **Quote any string containing a comma**, colon, ``#``, braces or brackets:
     ``proxy_details: 'WL, not bias corrected'``. Unquoted, the comma splits the mapping and creates
     a stray key; the validator then reports ``Additional properties are not allowed``.
   * Quote arXiv ids and dates: ``arxiv: '1805.00034'``, ``added: '2026-12-17'``.
   * Write ``null``, ``true``, ``false`` (not ``None``, ``True``).
   * Keep each continuation line of a long value indented and starting with ``#``.

   The Python route of Step 4 (b) avoids all of these.

Step 6 (relations only). Fill in the components
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Each component is one power law f = A (M/M\ :sub:`piv`)\ :sup:`B` for one quantity:

.. include:: ../generated/component_fields.rst

Re-expressing published fits:

* **No pivot** (f = A M\ :sup:`B`, M in :math:`M_\odot`): choose a pivot inside the mass range and
  store ``norm = A * pivot_mass**B``; propagate the error on A at that pivot and explain it in
  ``caveats`` (see Popesso2024).
* **Log form** log\ :sub:`10` f = a + b log\ :sub:`10`\ (M/M\ :sub:`p`): ``norm = 10**a``,
  ``norm_err ≈ norm * ln(10) * σ_a``, ``slope = b``.
* **Pivot in** :math:`h^{-1}M_\odot`: ``pivot_mass = M_p / h`` (paper's h).
* **Several samples or redshift bins**: one component each, with a ``label``. Components of the
  same quantity are addressed by their order: ``rel.evaluate(M, "f_gas", component=1)``.
* **Covariance** between A and B: give ``corr`` (correlation of ln A and B) if the paper provides it.

Step 7. Add the BibTeX
^^^^^^^^^^^^^^^^^^^^^^

Append the paper to ``src/barycon/data/references.bib`` with the key = id up to the first underscore:

.. code-block:: bibtex

   @ARTICLE{Eckert2019,
     author  = {{Eckert}, D. and {Ghirardini}, V. and {Ettori}, S. and others},
     title   = {{Non-thermal pressure support in X-COP galaxy clusters}},
     journal = {A\&A}, year = 2019, volume = 621, pages = {A40},
     doi     = {10.1051/0004-6361/201833324}, eprint = {1805.00034}
   }

Skip this step if the paper is already there (second aperture of the same paper). Maintainers can
regenerate the whole file from ADS with ``tools/fetch_bibtex.py`` (needs ``ADS_API_TOKEN``).

Step 8. Validate
^^^^^^^^^^^^^^^^

.. code-block:: console

   $ barycon validate src/barycon/data/observations/Eckert2019.ecsv
   OK    src/barycon/data/observations/Eckert2019.ecsv  (Eckert2019)

``validate`` lists every problem at once. Common messages and fixes:

.. list-table::
   :header-rows: 1
   :widths: 48 52

   * - Message
     - Fix
   * - ``file name 'Eckert_2019' must equal the id 'Eckert2019'``
     - rename the file (or fix ``id``)
   * - ``id 'Eckert2019' is already used by another entry``
     - add a letter or a suffix (Step 2)
   * - ``arxiv: 1805.00034 is not of type 'string', 'null'``
     - quote it: ``'1805.00034'``
   * - ``mass: Additional properties are not allowed ('not bias corrected' was unexpected)``
     - an unquoted comma in a flow mapping: quote the string
   * - ``doi '2019A&A...621A..40E' does not look like a DOI (it should start with '10.')``
     - that is a bibcode: move it to ``bibcode``
   * - ``mass.column 'M_500' is not a column (columns: [...])``
     - make ``mass.column`` match the column name exactly
   * - ``quantity 'f_gas' is not a column``
     - every entry of ``quantities`` needs a column of that name
   * - ``z column spans 0.062-0.09, outside redshift.min/max 0.07-0.1``
     - fix ``redshift.min`` / ``redshift.max``
   * - ``aperture.delta: '500' does not match '^(\\d+[cm]|vir)$'``
     - write ``500c`` (or ``500m``)
   * - ``stellar.imf: 'Chabrier' is not one of ['chabrier', 'salpeter', ...]``
     - allowed values are lower case
   * - ``meta: 'reference' is a required property``
     - add the missing field (all required fields are in the reference table)
   * - ``limits are flagged in the table: add `limits: {confidence: ...}` to the metadata``
     - add the ``limits`` block (see :ref:`limits-convention`)
   * - ``column 'f_gas_limit' has values ['UL']; use 'upper', 'lower' or '' (a measurement)``
     - use the allowed flags
   * - ``components[0].pivot: Additional properties are not allowed ...``
     - a typo in a component key (here ``pivot`` for ``pivot_mass``)

The full list of checks is in :ref:`validate-checks`.

Step 9. Look at it
^^^^^^^^^^^^^^^^^^

.. code-block:: python

   import barycon as bc
   e = bc.read_entry("src/barycon/data/observations/Eckert2019.ecsv")
   print(e.info())                                         # does the summary match the paper?

   col = bc.load()                                         # with an editable install, your file is in
   sel = col.filter(quantity="f_gas", delta="500c", region="sphere").homogenize("Planck18")
   ax = sel.plot("f_gas", universal=0.157)                 # does it sit where you expect?

Optionally build the documentation (``cd docs && make html``): your entry gets its own page in
the catalogue, with a figure and the columns table.

Step 10. Run the tests
^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: bash

   pytest -q

They check, for every entry, the schema, unique ids, file name = id, fractions in (0, 1), masses
in :math:`M_\odot` (median between 10\ :sup:`9` and 10\ :sup:`16`), a BibTeX entry and no duplicate keys.

Step 11. Open the pull request
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: bash

   git add src/barycon/data/observations/Eckert2019.ecsv src/barycon/data/references.bib
   git commit -m "Add Eckert2019: X-COP gas fractions within r500c"
   git push -u origin add-Eckert2019

Open the pull request on GitHub; the template asks you to tick:

* file name = id, values **as published**;
* ``barycon validate`` and ``pytest`` pass;
* cosmology, aperture (delta + region), mass proxy, redshift range filled in;
* IMF / ICL recorded (stellar entries);
* ``derived_quantities``, ``overlaps_with``, ``caveats`` considered;
* BibTeX added;
* whether you are an author of the measurement.

CI then validates every data file and runs the tests on Python 3.11-3.13. A maintainer reviews the
entry against the paper and may ask questions in the pull request.

Status after review
^^^^^^^^^^^^^^^^^^^

* ``verified``: the metadata and the table values have been checked against the paper by a
  maintainer or by an author of the paper (who checked it, and against which sections and tables,
  is written in ``changelog``);
* ``needs_check``: not checked yet, or a known open question, described in ``caveats`` and tracked
  in an issue (label ``verify-metadata``). Such entries are marked ``(?)`` in plot legends.

Recipes for special cases
-------------------------

**Second aperture of the same paper.**
   A second file with a suffix (``Vikhlinin2006_2500c``), its own ``aperture`` and ``mass.column``
   (``M_2500c``), the same reference; list each in the other's ``overlaps_with``. No new BibTeX.

**Shell measurements.**
   ``region: shell``, ``r_inner``/``r_outer`` in units of r\ :sub:`delta`. Shells are never converted
   to another aperture and cannot be fitted with f(<r) models (see Mantz2022).

**Binned or stacked data.**
   ``data_type: binned``; one row per bin, mass = the bin's representative mass (say which: mean,
   median, weighted) in ``description``.

**Compilations with different mass proxies per row.**
   ``mass.proxy: mixed``, plus string columns ``mass_proxy`` (schema values) and
   ``mass_proxy_details`` (see Grandis2024). List the original entries in ``overlaps_with``.

**A fit evaluated at its pivot, with its local slope.**
   Store the point and add ``slope_<f>``, ``slope_<f>_lo``, ``slope_<f>_hi`` columns: plots draw the
   slope as a short segment (Grandis2024). If you have the full fit, prefer a ``relation`` entry.

**Quantities inferred from scaling relations.**
   Keep them, list them in ``derived_quantities`` and explain in ``caveats`` (Giodini2009 gas fractions).

**Numbers read off a figure.**
   ``extracted: true``, say how (tool, which figure) in ``caveats`` and ``table_source``; prefer
   asking the authors for the numbers.

**Upper or lower limits.**
   Keep them in the same table with a ``<quantity>_limit`` flag column and a ``limits`` block
   (:ref:`limits-convention`). They are plotted with arrows and excluded from fits.

**Masses but no fractions.**
   Compute them with :func:`barycon.fraction_errors`, keep the component masses as extra columns,
   and write in ``caveats`` that the fractions were computed (see Akino2022_clusters, whose
   fractions the tests recompute from the stored masses).

**Overlapping samples.**
   Fill ``overlaps_with`` in **both** entries (edit the existing one too, adding a ``changelog`` line).

**Correcting an existing entry.**
   Edit the file, keep the id, add a dated line to ``changelog`` explaining the change and its
   source, adjust ``caveats`` / ``status``, and explain in the pull request. Do not set
   ``verified`` yourself unless you are an author of the paper.

**Simulations and emulators.**
   ``kind: simulation`` / ``emulator`` exist in the schema but conventions are not fixed yet: open
   an issue first.

