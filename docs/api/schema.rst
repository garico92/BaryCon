barycon.schema
==============

.. automodule:: barycon.schema
   :members: validate_meta, validate_component, check_entry
   :no-undoc-members:

.. autodata:: barycon.schema.QUANTITIES
.. autodata:: barycon.schema.MASS_PROXIES
.. autodata:: barycon.schema.SCHEMA
   :no-value:

   JSON schema (draft 2020-12) of the entry metadata. Each property carries a ``description`` and
   ``examples``; the reference table in :doc:`/data/schema` is generated from them.

.. autodata:: barycon.schema.COMPONENT_SCHEMA
   :no-value:

   JSON schema of one component of a fitted relation (see :ref:`component-keys`).
