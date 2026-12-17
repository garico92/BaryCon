Citing and licence
==================

If you use BaryCon, please cite

1. the **BaryCon release** you used (version and data version are in ``barycon.__version__`` and
   ``barycon.__data_version__``; metadata in ``CITATION.cff``), **and**
2. **the original papers** of every entry you used. They are one call away:

.. code-block:: python

   import barycon as bc
   col = bc.load().filter(quantity="f_gas", delta="500c")
   print(col.bibtex())          # BibTeX of exactly these entries

From the command line: ``barycon bib`` prints the BibTeX of every entry.

Licence
-------

* Code: MIT.
* Compiled data and metadata: CC-BY-4.0. The measurements belong to their authors.

BaryCon is inspired by `CoReCon <https://github.com/EGaraldi/corecon>`__ (Garaldi 2023, JOSS 8, 5407).
