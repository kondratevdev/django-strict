Developer's guide
=================

Flake8 passes the parsed module and tokens to the checker.
The checker applies WPS transformations once, then runs the visitors
registered in ``django_styleguide.presets.models.PRESET``.

.. mermaid::

   flowchart LR
       A[Flake8] --> B[Checker]
       B --> C[WPS AST transformations]
       C --> D[Model visitors]
       D --> E[DSG violations]
       E --> A

.. toctree::
   :maxdepth: 1

   tutorial
   checker
   constants
