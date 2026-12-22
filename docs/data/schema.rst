Metadata schema
===============

Every entry carries a metadata block (the ``meta`` of the ECSV header or of the YAML file). It is
validated against the JSON schema :data:`barycon.schema.SCHEMA` (``barycon validate``, CI) and by
the extra consistency checks of :func:`barycon.schema.check_entry`. **Unknown keys are rejected**
(``additionalProperties: false``), so a typo is caught immediately.

The schema is the **single source** of this documentation: each field carries a ``description``
and ``examples`` in ``src/barycon/schema.py``, and this table is generated from them at every
build (examples are written as they appear in YAML). Nested fields are indented.

.. include:: ../generated/schema_fields.rst

.. _component-keys:

Components of a relation
------------------------

Each element of ``components`` in a ``.yaml`` entry, validated against
:data:`barycon.schema.COMPONENT_SCHEMA` when the relation is loaded:

.. include:: ../generated/component_fields.rst

.. _validate-checks:

What ``barycon validate`` checks
--------------------------------

Schema (:data:`~barycon.schema.SCHEMA`):

* every required field present, no unknown field, types and allowed values as in the table above;
* ``id`` matches ``^[A-Za-z]+[0-9]{4}[A-Za-z0-9_]*$``; ``aperture.delta`` and ``mass.definition``
  match ``^(\d+[cm]|vir)$``; ``H0`` in 40-100; ``Om0`` in 0.05-1.

Consistency (:func:`~barycon.schema.check_entry`):

* the file name (without extension) equals the ``id`` (templates excepted);
* no other installed entry uses the same ``id``;
* ``doi``, if given, starts with ``10.``;
* ``mass.column`` and every name in ``quantities`` are columns of the table;
* the ``z`` column lies within ``redshift.min`` - ``redshift.max``;
* ``cosmology.name``, if given, is an astropy realisation whose H0 and Om0 agree with the stored values;
* ``<quantity>_limit`` columns hold only ``upper`` / ``lower`` / empty / ``none``, flag a declared
  quantity, and come with a ``limits`` block (and vice versa);
* relations: every component passes :data:`~barycon.schema.COMPONENT_SCHEMA` (no unknown key,
  ``norm`` and ``pivot_mass`` > 0, errors ≥ 0, ``|corr|`` ≤ 1), ``mass_range`` is increasing, and
  every quantity has a component.

``Dataset.write`` and ``Relation.write`` validate before writing, so an invalid file is never produced.

The test-suite (``pytest``) adds: fractions in (0, 1), median mass between 10\ :sup:`9` and
10\ :sup:`16` :math:`M_\odot` (catches unit mistakes), a BibTeX entry for every publication, no
duplicate BibTeX keys, components of a relation only for declared quantities.
