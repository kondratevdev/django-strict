from typing import final

from django_styleguide.violations.base import ASTViolation


@final
class StringModelReferenceViolation(ASTViolation):
    """
    Require string references to related and intermediary models.

    Reasoning:
        Importing a model to declare a relationship can create circular
        imports between applications.

    Solution:
        Use a model name such as ``'Author'`` or ``'books.Author'`` for
        ``to`` and ``through``. Use ``'self'`` for recursive relationships
        and ``settings.AUTH_USER_MODEL`` for the configured user model.

    .. versionadded:: 0.1.0

    """

    code = 201
    error_template = 'Use a string reference to the related model'


@final
class GenericRelationViolation(ASTViolation):
    """
    Forbid generic relationships declared with Django's contenttypes fields.

    Reasoning:
        A generic foreign key can point to rows in different tables.
        The database cannot enforce a foreign key constraint on the target
        object, so deleting it can leave a dangling reference.

    Solution:
        Use explicit foreign keys or separate intermediary models for
        each target model.

    .. versionadded:: 0.1.0

    """

    code = 202
    error_template = 'Found generic relationship: {0}'


@final
class DisabledDBConstraintViolation(ASTViolation):
    """
    Forbid disabling database constraints on relationship fields.

    Reasoning:
        Without a foreign key constraint, the database accepts references
        to rows that do not exist. Accessing a related object can then fail.

    Solution:
        Remove ``db_constraint=False`` to keep the default constraint.

    .. versionadded:: 0.1.0

    """

    code = 203
    error_template = 'Found disabled database constraint on a relationship'


@final
class DoNothingOnDeleteViolation(ASTViolation):
    """
    Forbid using ``DO_NOTHING`` as a deletion policy.

    Reasoning:
        Django leaves referencing rows untouched. Deleting the referenced
        object can then fail with an integrity error.

    Solution:
        Choose a policy that describes what should happen to related rows,
        such as ``PROTECT``, ``CASCADE``, or ``SET_NULL`` for nullable fields.

    .. versionadded:: 0.1.0

    """

    code = 205
    error_template = 'Found DO_NOTHING as a deletion policy'


@final
class ImplicitThroughModelViolation(ASTViolation):
    """
    Require an explicit intermediary model for many-to-many relationships.

    Reasoning:
        Django generates an intermediary table when no model is specified.
        Adding fields or custom constraints to it later requires a migration
        that preserves the existing relationships.

    Solution:
        Define an intermediary model and pass its name as ``through``.

    .. versionadded:: 0.1.0

    """

    code = 206
    error_template = 'Specify an explicit through model for ManyToManyField'
