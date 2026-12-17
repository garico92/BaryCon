API reference
=============

Everything you normally need is importable from the top-level package:

.. code-block:: python

   import barycon as bc
   bc.load, bc.Collection, bc.Dataset, bc.Relation, bc.fit, bc.BaryonFractions, ...

Top-level namespace
-------------------

.. currentmodule:: barycon

**Loading and containers**

.. autosummary::
   :nosignatures:

   load
   data_dir
   read_entry
   Collection
   Dataset
   Relation

**Conversions and cosmology**

.. autosummary::
   :nosignatures:

   get_cosmology
   cosmology_factors
   convert_mass_definition
   imf_factor
   fbcg_akino22
   fraction_errors

**Fitting, validation, dictionary interface**

.. autosummary::
   :nosignatures:

   fit
   FitResult
   validate_meta
   BaryonFractions

Versions: ``barycon.__version__`` (code) and ``barycon.__data_version__`` (bundled data release).

Modules
-------

.. list-table::
   :widths: 30 70

   * - :doc:`collection`
     - :class:`~barycon.collection.Collection`, :func:`~barycon.collection.load`: the searchable collection
   * - :doc:`dataset`
     - :class:`~barycon.dataset.Entry`, :class:`~barycon.dataset.Dataset`, :class:`~barycon.dataset.Relation`: one entry
   * - :doc:`conversions`
     - homogenisation: cosmology, overdensity, aperture, hydrostatic bias, IMF, fraction errors
   * - :doc:`cosmology`
     - flexible cosmology specifications
   * - :doc:`fitting`
     - analytic f(M[, z]) fits
   * - :doc:`plotting`
     - matplotlib helpers and the house style
   * - :doc:`schema`
     - metadata schema and validation
   * - :doc:`quicklook`
     - ``BaryonFractions``: every entry as dictionaries of arrays, keyed by entry id
   * - :doc:`cli`
     - the ``barycon`` command

.. toctree::
   :hidden:

   collection
   dataset
   conversions
   cosmology
   fitting
   plotting
   schema
   quicklook
   cli
