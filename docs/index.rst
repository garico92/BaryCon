BaryCon: baryon constraints in groups and clusters
==================================================

.. rst-class:: lead

   An open, community-maintained collection of **gas, stellar and baryon fractions** in
   galaxy groups and clusters, with explicit and traceable homogenisation, plotting and fitting.

Baryon fractions of groups and clusters are the main external data used to calibrate baryonic
feedback in hydrodynamical simulations, emulators and weak-lensing analyses. Published
measurements use different cosmologies, overdensities (r\ :sub:`2500c`, r\ :sub:`500c`,
r\ :sub:`200c`, shells), total-mass estimators (hydrostatic, lensing, scaling relations, dynamics)
and stellar IMFs. BaryCon stores each measurement **as published**, together with every assumption
needed to interpret it, and lets you homogenise, plot and fit them **explicitly**.

.. include:: generated/catalogue_stats.rst

.. figure:: generated/overview_f_gas.png
   :width: 85%
   :align: center

   Every gas fraction within r\ :sub:`500c` (spheres), homogenised to Planck18 with
   ``col.filter(quantity="f_gas", delta="500c", region="sphere").homogenize("Planck18")``.
   Colour = publication, marker = how the total mass was obtained.

.. grid:: 1 2 2 2
   :gutter: 3

   .. grid-item-card:: :octicon:`rocket` Getting started
      :link: user/quickstart
      :link-type: doc

      Install, load the collection, homogenise, plot and fit in a few lines.

   .. grid-item-card:: :octicon:`database` The data
      :link: data/index
      :link-type: doc

      File formats, conventions, the metadata schema and one page per entry.

   .. grid-item-card:: :octicon:`code` API reference
      :link: api/index
      :link-type: doc

      Every class and function of the ``barycon`` package.

   .. grid-item-card:: :octicon:`git-pull-request` Add your data
      :link: contributing/data
      :link-type: doc

      Step-by-step guide to contribute a measurement, with every field explained.

Design principles
-----------------

* **As published.** Values are stored in the units, cosmology and aperture of the original paper.
* **Explicit metadata.** Every entry records cosmology, aperture, mass proxy, IMF, redshift range,
  selection, caveats and overlaps with other entries, validated against a JSON schema.
* **No silent homogenisation.** Every conversion returns a *new* object and appends a line to its
  ``history``; model-dependent conversions (overdensity, hydrostatic bias) have no hidden default
  for their astrophysical parameter.
* **Credit.** ``Collection.bibtex()`` returns the references of exactly the entries you used.

.. toctree::
   :maxdepth: 2
   :caption: User guide
   :hidden:

   user/installation
   user/quickstart
   user/concepts
   homologation
   notes/cosmology_rescaling
   user/fitting
   user/cli

.. toctree::
   :maxdepth: 2
   :caption: Data
   :hidden:

   data/index
   data/schema
   data/catalogue

.. toctree::
   :maxdepth: 2
   :caption: Contributing
   :hidden:

   contributing/data
   contributing/code

.. toctree::
   :maxdepth: 2
   :caption: Reference
   :hidden:

   api/index
   changelog
   citing
