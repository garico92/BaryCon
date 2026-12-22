Installation
============

BaryCon needs Python ≥ 3.11 and depends only on ``numpy``, ``scipy``, ``astropy``, ``matplotlib``,
``pyyaml`` and ``jsonschema``. The data files are installed inside the package.

.. code-block:: bash

   pip install barycon                                   # from PyPI
   pip install git+https://github.com/garico92/BaryCon   # latest main

From a clone (needed to contribute data or code):

.. code-block:: bash

   git clone https://github.com/garico92/BaryCon
   cd BaryCon
   pip install -e .              # editable install
   pip install -e ".[test]"      # + pytest (what you need to add data)
   pip install -e ".[colossus]"  # optional: colossus concentration-mass relations

Check the installation:

.. code-block:: python

   import barycon
   print(barycon.__version__, barycon.__data_version__)   # code and data versions
   barycon.load().summary().pprint(max_lines=-1)
