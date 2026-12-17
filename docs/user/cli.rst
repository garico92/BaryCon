Command line
============

Installing the package provides the ``barycon`` command.

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Command
     - What it does
   * - ``barycon list [--quantity Q] [--delta D] [--pending]``
     - table of the entries (optionally filtered; ``--pending`` adds entries in ``data/pending/``)
   * - ``barycon info ID``
     - metadata, caveats and IMF of one entry
   * - ``barycon validate FILE [FILE ...]``
     - check data files against the schema and the consistency rules; exit code 1 on failure
   * - ``barycon bib``
     - BibTeX of every entry

Examples:

.. code-block:: console

   $ barycon list --quantity f_star
   $ barycon info Kravtsov2018
   $ barycon validate src/barycon/data/observations/Eckert2019.ecsv
   OK    src/barycon/data/observations/Eckert2019.ecsv  (Eckert2019)

What ``validate`` checks is listed in :ref:`validate-checks`.
