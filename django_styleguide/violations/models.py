from typing import final

from django_styleguide.violations.base import ASTViolation


@final
class ModelLifecycleMethodViolation(ASTViolation):
    """
    Forbid overriding model lifecycle methods.

    Reasoning:
        Custom behavior during loading, validation, or persistence makes
        model operations harder to reason about at the call site.

    Solution:
        Move business logic to explicit services or validators.

    .. versionadded:: 0.1.0

    """

    code = 101
    error_template = 'Found overridden model lifecycle method: {0}'


@final
class ModelInitViolation(ASTViolation):
    """
    Forbid overriding ``__init__`` on Django models.

    Reasoning:
        Django calls the model constructor when loading rows from the
        database. Changing its signature can break queries, and any extra
        work runs once per instance.

    Solution:
        Use field defaults for initial values or a manager method for
        custom creation logic.

    .. versionadded:: 0.1.0

    """

    code = 102
    error_template = 'Found overridden model __init__ method'


@final
class TupleMetaViolation(ASTViolation):
    """
    Forbid list literals for model indexes, constraints, and ordering.

    Reasoning:
        A tuple prevents accidental changes to the collection in place.

    Solution:
        Use a tuple for the collection. For a single item, include a trailing
        comma, for example ``indexes = (models.Index(fields=['title']),)``.

    .. versionadded:: 0.1.0

    """

    code = 106
    error_template = 'Use tuples for Meta indexes, constraints, and ordering'


@final
class MetaOrderingViolation(ASTViolation):
    """
    Forbid default ordering in model Meta classes.

    Reasoning:
        Default ordering can add sorting work to queries that do not need it.

    Solution:
        Call ``order_by()`` on the querysets that require a specific order.

    .. versionadded:: 0.1.0

    """

    code = 107
    error_template = 'Found default model ordering, use explicit order_by()'


@final
class UnmanagedModelViolation(ASTViolation):
    """
    Forbid explicitly disabling table management in model Meta classes.

    Reasoning:
        Django skips table creation and deletion for unmanaged models.

    Solution:
        Remove ``managed = False`` or add ``# noqa: DSG108`` on the assignment
        when the table is intentionally managed outside Django.

    .. versionadded:: 0.1.0

    """

    code = 108
    error_template = 'Found unmanaged model with Meta.managed = False'


@final
class FinalMetaViolation(ASTViolation):
    """
    Require an explicit final decorator on model Meta classes.

    Reasoning:
        Marking Meta as final lets type checkers flag unintended inheritance
        of model options.

    Solution:
        Decorate the Meta class with ``@typing.final``.

    .. versionadded:: 0.1.0

    """

    code = 105
    error_template = 'Found model Meta class without @final'
