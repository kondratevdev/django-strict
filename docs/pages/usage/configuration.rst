Configuration
=============

Flake8 discovers the plugin through its ``DSG`` entry point.
To keep existing checks and enable both style guides, add the following
options to your project's ``setup.cfg``:

.. code-block:: ini

   [flake8]
   extend-select = DSG,WPS
   extend-exclude = */migrations/*

To check only relationships and internal errors, run:

.. code-block:: console

   $ python -m flake8 --select=DSG2,DSG000 .

Use a specific code to suppress an intentional exception on one line:

.. code-block:: python

   class Meta:
       ordering = ('title',)  # noqa: DSG104

Keep :violation:`DSG000` enabled so that visitor failures remain visible.
