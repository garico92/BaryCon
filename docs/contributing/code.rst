Contribute code
===============

Bug fixes, new conversions, models and plots are welcome.

.. code-block:: bash

   pip install -e ".[dev]"
   pytest                       # tests
   barycon validate src/barycon/data/observations/* templates/*
   flake8 src tests tools examples docs/conf.py docs/_ext   # settings in .flake8
   black --line-length 110 <files you changed>
   python -m build              # sdist + wheel

Every pull request runs the first three (``.github/workflows/ci.yml``) and a strict build of these
docs (``docs.yml``); all must pass before review.

Rules for new code:

* any conversion must (i) return a **new** object, (ii) append a line to ``.history`` and (iii) have
  **no hidden default** for a model-dependent astrophysical parameter;
* add tests for new functionality and docstrings in the numpydoc style (``Parameters``,
  ``Returns``, ``Examples``); they appear automatically in the :doc:`/api/index`;
* update the README / these docs and the ``CHANGELOG``.

Documentation
-------------

The documentation is built with Sphinx from ``docs/``:

.. code-block:: bash

   pip install -e ".[docs]"
   cd docs && make html         # open _build/html/index.html

* ``docs/*.rst``, ``docs/user``, ``docs/data``, ``docs/contributing``: hand-written pages;
* ``docs/api``: one page per module, filled by ``autodoc`` from the docstrings;
* ``docs/_ext/barycon_docgen.py``: generates ``docs/generated/`` (catalogue, one page per entry,
  schema tables, overview figures) at every build.
* The field documentation lives **in the schema** (``src/barycon/schema.py``): when you add a field,
  give it a ``description`` and ``examples``. ``tests/test_schema_limits.py`` fails on an
  undocumented field or an example that does not validate.

Published documentation
-----------------------

``.github/workflows/docs.yml`` builds the documentation on every pull request (warnings are
errors) and, on every push to ``main``, publishes it to GitHub Pages at
https://garico92.github.io/BaryCon/. 

Releases are published to PyPI by ``.github/workflows/release.yml``.
Be kind and constructive; we follow the `Contributor Covenant
<https://www.contributor-covenant.org/version/2/1/code_of_conduct/>`__.
