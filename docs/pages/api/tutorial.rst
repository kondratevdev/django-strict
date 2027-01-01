Creating a new rule
===================

Start with a minimal Django model that should trigger the rule and
a similar model that should pass. Add both cases under
``tests/test_visitors/test_ast``. For an existing example, follow
:violation:`DSG101` from the models module to the methods visitor.

#. Choose an unused code in the appropriate
   :doc:`category <../usage/violations/index>`.
#. Define a final subclass of ``ASTViolation`` in the category module.
   Set ``code`` and ``error_template``. Start the docstring with a
   one-line summary, then explain the reasoning and solution.
   Include a ``versionadded`` directive.
#. Report the violation from the visitor with ``self.add_violation``.
   Register a new visitor in the corresponding ``django_strict.presets`` module.
#. Run the checks and review the generated summary and rule description.

.. code-block:: console

   $ poetry install --with docs
   $ make test
   $ make docs

The ``plugincodes`` directive discovers classes defined in its module
and sorts them by code. For a new category, create a page under
``docs/pages/usage/violations`` and link it from the category index.
