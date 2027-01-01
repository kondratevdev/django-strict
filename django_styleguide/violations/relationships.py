"""
These checks cover relationship fields declared in a model body.

Examples show field declarations unless the rule needs a complete model.
They assume the usual Django imports for ``models``, ``settings`` and
``GenericForeignKey``. The checker reads names from the source without
importing the application or resolving custom aliases.

.. currentmodule:: django_styleguide.violations.relationships

"""

from typing import final

from django_styleguide.violations.base import ASTViolation


@final
class StringModelReferenceViolation(ASTViolation):
    """
    Require string references to related and intermediary models.

    This checks the target and the intermediary model, including positional
    arguments. A bare name such as ``Author`` refers to a Python object.
    A quoted name lets Django resolve the model later.

    Reasoning:
        Importing a model to declare a relationship can create circular
        imports between applications.

    Solution:
        Use a model name such as ``'Author'`` or ``'books.Author'`` for
        ``to`` and ``through``. Use ``'self'`` for recursive relationships
        and ``settings.AUTH_USER_MODEL`` for the configured user model.

    Example::

        # Correct:
        author = models.ForeignKey(
            'books.Author',
            on_delete=models.PROTECT,
        )
        editor = models.ForeignKey(
            settings.AUTH_USER_MODEL,
            on_delete=models.PROTECT,
        )

        # Wrong:
        author = models.ForeignKey(Author, on_delete=models.PROTECT)

    See also:
        `Django lazy relationships
        <https://docs.djangoproject.com/en/stable/ref/models/fields/#lazy-relationships>`__

    .. versionadded:: 0.1.0

    """

    code = 201
    error_template = 'Use a string reference to the related model'


@final
class GenericRelationViolation(ASTViolation):
    """
    Forbid generic relationships declared with Django's contenttypes fields.

    Both ``GenericForeignKey`` and its reverse side, ``GenericRelation``,
    trigger this rule.

    Reasoning:
        A generic foreign key can point to rows in different tables.
        The database cannot enforce a foreign key constraint on the target
        object, so deleting it can leave a dangling reference.

    Solution:
        Use explicit foreign keys or separate intermediary models for
        each target model.

    Example::

        # Correct: a comment belongs to an article.
        article = models.ForeignKey('Article', on_delete=models.CASCADE)

        # Wrong: the target table depends on the content type.
        content_type = models.ForeignKey(
            'contenttypes.ContentType',
            on_delete=models.CASCADE,
        )
        object_id = models.PositiveIntegerField()
        target = GenericForeignKey('content_type', 'object_id')

    See also:
        `Django generic relations and deletion behavior
        <https://docs.djangoproject.com/en/stable/ref/contrib/contenttypes/#generic-relations>`__

    .. versionadded:: 0.1.0

    """

    code = 202
    error_template = 'Found generic relationship: {0}'


@final
class DisabledDBConstraintViolation(ASTViolation):
    """
    Forbid disabling database constraints on relationship fields.

    The check looks for an explicit ``False``. Django allows this for
    special cases such as sharding.

    Reasoning:
        Without a foreign key constraint, the database accepts references
        to rows that do not exist. Accessing a related object can then fail.

    Solution:
        Remove ``db_constraint=False`` to keep the default constraint.

    Example::

        # Correct:
        author = models.ForeignKey('Author', on_delete=models.PROTECT)

        # Wrong:
        author = models.ForeignKey(
            'Author',
            on_delete=models.PROTECT,
            db_constraint=False,
        )

    See also:
        `Django guidance on db_constraint
        <https://docs.djangoproject.com/en/stable/ref/models/fields/#django.db.models.ForeignKey.db_constraint>`__

    .. versionadded:: 0.1.0

    """

    code = 203
    error_template = 'Found disabled database constraint on a relationship'


@final
class DoNothingOnDeleteViolation(ASTViolation):
    """
    Forbid using ``DO_NOTHING`` as a deletion policy.

    This applies to ``ForeignKey`` and ``OneToOneField``. The check recognizes
    both positional and keyword arguments. A ``ManyToManyField`` has no
    ``on_delete`` argument.

    Reasoning:
        Django leaves referencing rows untouched. Deleting the referenced
        object can then fail with an integrity error.

    Solution:
        Choose a policy that describes what should happen to related rows,
        such as ``PROTECT``, ``CASCADE``, or ``SET_NULL`` for nullable fields.

    Example::

        # Correct: keep the author while books reference it.
        author = models.ForeignKey('Author', on_delete=models.PROTECT)

        # Wrong:
        author = models.ForeignKey('Author', on_delete=models.DO_NOTHING)

    See also:
        `Django deletion policies and integrity errors
        <https://docs.djangoproject.com/en/stable/ref/models/fields/#django.db.models.DO_NOTHING>`__

    .. versionadded:: 0.1.0

    """

    code = 205
    error_template = 'Found DO_NOTHING as a deletion policy'


@final
class ImplicitThroughModelViolation(ASTViolation):
    """
    Require an explicit intermediary model for many-to-many relationships.

    Django creates a join table by default. This rule flags both omitted
    ``through`` and explicit ``through=None``. When unpacked arguments might
    supply the missing value, the checker skips that call.

    Reasoning:
        Django generates an intermediary table when no model is specified.
        Adding fields or custom constraints to it later requires a migration
        that preserves the existing relationships.

    Solution:
        Define an intermediary model and pass its name as ``through``.
        A class reference would trigger :violation:`DSG201`.
        If each pair must occur only once, add a unique constraint
        on the two foreign keys.

    Example::

        # Correct:
        class Team(models.Model):
            members = models.ManyToManyField('Person', through='Membership')


        class Membership(models.Model):
            team = models.ForeignKey('Team', on_delete=models.CASCADE)
            person = models.ForeignKey('Person', on_delete=models.CASCADE)
            joined_at = models.DateField()


        # Wrong:
        class Team(models.Model):
            members = models.ManyToManyField('Person')

    See also:
        `Django intermediary models
        <https://docs.djangoproject.com/en/stable/topics/db/models/#extra-fields-on-many-to-many-relationships>`__

    .. versionadded:: 0.1.0

    """

    code = 206
    error_template = 'Specify an explicit through model for ManyToManyField'
