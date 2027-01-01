Setup
=====

Use a virtual environment with Python 3.11 or newer.
From the repository root, run:

.. code-block:: console

   $ python -m pip install .
   $ python -m flake8 --version

Check that the plugin list includes both ``django-styleguide`` and
``wemake-python-styleguide``. Run Flake8 in your Django project directory:

.. code-block:: console

   $ python -m flake8 --select=DSG .

See :doc:`configuration` to enable both families of rules.
