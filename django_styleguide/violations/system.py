"""
System checks report failures inside the linter.

.. currentmodule:: django_styleguide.violations.system

"""

from typing import final

from django_styleguide.violations.base import SimpleViolation


@final
class InternalErrorViolation(SimpleViolation):
    """
    Report an unexpected exception while running a visitor.

    The checker prints a traceback and continues with the next visitor.
    The failing visitor may have skipped part of the file, so a clean
    result from the remaining checks is incomplete.

    Solution:
        Rerun Flake8 on the affected file with ``--jobs=1`` to isolate the
        traceback. Include the traceback, a minimal reproducer and the
        output of ``python -m flake8 --version`` in a bug report.
        Remove sensitive information before sharing the report.

    .. versionadded:: 0.1.0

    """

    # NOTE: Keep internal failures visible with --select=DSG.
    code = 0
    error_template = 'Internal error in django-styleguide, see traceback'
