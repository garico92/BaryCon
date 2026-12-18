Fitting
=======

:func:`barycon.fitting.fit` (also :meth:`Collection.fit <barycon.collection.Collection.fit>`) fits an
analytic f(M[, z]) to the *points* of one or more entries. Homogenise first.

Models
------

.. list-table::
   :header-rows: 1
   :widths: 22 45 33

   * - Model
     - Formula
     - Free parameters
   * - ``power_law``
     - :math:`f = A\,(M/M_{\rm piv})^{\beta}`, fixed pivot
     - ``A``, ``beta``
   * - ``saturating``
     - :math:`f = f_{\rm b}\,x^{\beta}/(1+x^{\beta})`, :math:`x=M/M_t`
     - ``M_t``, ``beta``
   * - ``double_power_law_z``
     - :math:`f = \tfrac{\epsilon}{2}(x^{\alpha}+x^{\beta})\,[E(z)/E(0.3)]^{\gamma}`
     - ``M_t``, ``alpha``, ``beta``, ``gamma``, ``eps``

Estimators
----------

* ``scatter=False`` (default): weighted least squares (``scipy.optimize.curve_fit``).
* ``scatter=True``: Gaussian likelihood with a free fractional intrinsic scatter,
  :math:`\sigma^2 = \sigma_f^2 + (\sigma_{\rm int} f_{\rm model})^2`, usually needed when combining samples.
* ``mass_errors=True``: adds :math:`(\partial f/\partial M)^2\sigma_M^2` (effective variance).

Safety checks: the fit refuses to mix apertures or shells and warns when the entries use different
mass proxies or cosmologies. Rows flagged as upper or lower limits (:ref:`limits-convention`) are
excluded and counted in ``res.notes``.

Example
-------

.. code-block:: python

   import barycon as bc
   gas = bc.load().filter(quantity="f_gas", delta="500c", region="sphere",
                          mass_proxy="hydrostatic").homogenize("Planck18")
   res = gas.fit("saturating", scatter=True)
   print(res.summary())
   ax = gas.plot("f_gas", universal=res.fb)
   res.plot(ax=ax)                     # solid over the data range, dotted when extrapolated
   res.params, res.errors, res.cov     # dicts and covariance

The result is a :class:`~barycon.fitting.FitResult`.
