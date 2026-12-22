barycon.fitting
===============

.. automodule:: barycon.fitting
   :members: fit, FitResult
   :no-undoc-members:

.. autodata:: barycon.fitting.MODELS
   :no-value:

   Registry of the models: name -> dict with ``func`` (callable ``f(M, z, p, *, pivot, fb, cosmo)``),
   ``names`` (parameter names), ``needs_z``, ``lower`` and ``upper`` (bounds).

.. autodata:: barycon.fitting.Z_REF
