from typing import final

from django_styleguide.violations.base import SimpleViolation


@final
class InternalErrorViolation(SimpleViolation):
    """Happens when we get unhandled exception during the linting process."""

    # NOTE: Keep internal failures visible with --select=DSG.
    code = 0
    error_template = 'Internal error in django-styleguide, see traceback'
