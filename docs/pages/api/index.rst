Developer's guide
=================

Flake8 passes the parsed module and tokens to the checker.
The checker applies WPS transformations once, then runs the visitors
registered in the model and signal presets.

.. mermaid::

   flowchart LR
       A[Flake8] --> B[Checker]
       B --> C[WPS AST transformations]
       C --> D[Django visitors]
       D --> E[DSG violations]
       E --> A

.. toctree::
   :maxdepth: 1

   tutorial
   checker
   constants
