Integrations
============

Continuous integration
----------------------

Install the plugin in the same environment as Flake8. For example,
when the plugin is checked out alongside your application:

.. code-block:: console

   $ python -m pip install ../django-styleguide
   $ python -m flake8 --select=DSG myapp/

Flake8 returns a nonzero exit status when it finds violations.

pre-commit
----------

To use the installed plugin from your active environment, add a local
hook to the application's ``.pre-commit-config.yaml``:

.. code-block:: yaml

   repos:
     - repo: local
       hooks:
         - id: django-styleguide
           name: django-styleguide
           entry: python -m flake8 --select=DSG
           language: system
           types: [python]
