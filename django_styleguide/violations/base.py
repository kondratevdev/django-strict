from typing import Any

from typing_extensions import override
from wemake_python_styleguide.violations import base


class BaseViolation(base.BaseViolation):
    """
    Abstract base class for all style violations.

    It basically just defines how to create any error and how to format
    this error later on.

    Each subclass must define ``error_template`` and ``code`` fields.
    """

    @override
    def __init_subclass__(cls, **kwargs: Any) -> None:
        """Keep the code in the WPS-generated docstring and message in sync."""
        super().__init_subclass__(**kwargs)
        # NOTE: Intermediate violation classes have no rule code yet.
        if getattr(cls, 'code', None) is None:
            return

        original = cls.full_code
        # WPS hardcodes its prefix in the final _full_code() method.
        # TODO: Remove both replacements when WPS supports custom prefixes.
        cls.full_code = original.replace('WPS', 'DSG', 1)
        # WPS also embeds the original code in the generated docstring.
        assert cls.__doc__ is not None  # noqa: S101
        cls.__doc__ = cls.__doc__.replace(original, cls.full_code, 1)


class ASTViolation(BaseViolation, base.ASTViolation):
    """Violation for ``ast`` based style visitors."""


class MaybeASTViolation(BaseViolation, base.MaybeASTViolation):
    """
    Violation for ``ast`` and modules visitors.

    Is used for violations that share the same rule for nodes and module names.
    Is wildly used for naming rules.
    """


class TokenizeViolation(BaseViolation, base.TokenizeViolation):
    """Violation for ``tokenize`` based visitors."""


class SimpleViolation(BaseViolation, base.SimpleViolation):
    """Violation for cases where there's no associated nodes."""
