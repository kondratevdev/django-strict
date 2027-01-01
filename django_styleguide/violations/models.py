"""
These checks cover methods and options declared on Django models.

The checker recognizes direct model bases by name. It inspects the
model's own inner ``Meta`` class without resolving inherited options.
Examples assume imports of ``models`` from ``django.db``, ``final`` from
``typing`` and ``slugify`` from ``django.utils.text``.

.. currentmodule:: django_styleguide.violations.models

"""

from typing import final

from django_styleguide.violations.base import ASTViolation


@final
class ModelLifecycleMethodViolation(ASTViolation):
    """
    Forbid overriding model lifecycle methods.

    This covers loading, validation and persistence, including async methods.
    See :py:data:`~django_styleguide.constants.MODEL_LIFECYCLE_METHODS`
    for the complete list. Constructors have a separate rule,
    :violation:`DSG102`.

    Reasoning:
        Keep models thin. A model describes the data and its relationships.
        Business logic belongs in a separate service layer. Generating a
        slug in ``save()`` hides when it changes and can overwrite an existing
        slug on an unrelated update. Bulk inserts skip ``save()`` entirely.

    Solution:
        Let the service decide when to generate the slug. Prepare it
        before saving and pass the finished value to the model.

    Example::

        # Correct: models.py
        class Article(models.Model):
            title = models.CharField(max_length=100)
            slug = models.SlugField()


        # services.py
        def create_article(title):
            slug = slugify(title)
            return Article.objects.create(title=title, slug=slug)


        # Wrong:
        class Article(models.Model):
            title = models.CharField(max_length=100)
            slug = models.SlugField()

            def save(self, *args, **kwargs):
                self.slug = slugify(self.title)
                super().save(*args, **kwargs)

    See also:
        `Django bulk_create() caveats
        <https://docs.djangoproject.com/en/stable/ref/models/querysets/#bulk-create>`__

    .. versionadded:: 0.1.0

    """

    code = 101
    error_template = 'Found overridden model lifecycle method: {0}'


@final
class ModelInitViolation(ASTViolation):
    """
    Forbid overriding ``__init__`` on Django models.

    The check applies even when the constructor calls ``super().__init__()``.

    Reasoning:
        Django constructs instances when reading rows as well as when
        creating objects. A required keyword argument can break ordinary
        queries, and a query inside the constructor runs for every row.

    Solution:
        Use a field default for an initial value. Put custom creation
        arguments on a factory or manager method instead.

    Example::

        # Correct:
        class Ticket(models.Model):
            status = models.CharField(max_length=20, default='open')


        # Wrong:
        class Ticket(models.Model):
            status = models.CharField(max_length=20)

            def __init__(self, *, status, **kwargs):
                super().__init__(status=status, **kwargs)

    See also:
        `Django guidance on customizing model constructors
        <https://docs.djangoproject.com/en/stable/ref/models/instances/#creating-objects>`__

    .. versionadded:: 0.1.0

    """

    code = 102
    error_template = 'Found overridden model __init__ method'


@final
class TupleMetaViolation(ASTViolation):
    """
    Forbid list literals for model indexes, constraints, and ordering.

    The check covers the outer list literal assigned to an option in
    :py:data:`~django_styleguide.constants.MODEL_TUPLE_META_OPTIONS`.
    It leaves the inner ``fields`` argument of an index alone.

    Reasoning:
        Django accepts lists, but tuples prevent accidental in-place changes
        to model options.

    Solution:
        Use a trailing comma for a one-item tuple. For ``ordering``, changing
        the container still leaves :violation:`DSG104` to address.

    Example::

        # Correct:
        indexes = (models.Index(fields=['title']),)

        # Wrong:
        indexes = [models.Index(fields=['title'])]

    See also:
        `Django Meta.indexes
        <https://docs.djangoproject.com/en/stable/ref/models/options/#indexes>`__

    .. versionadded:: 0.1.0

    """

    code = 103
    error_template = 'Use tuples for Meta indexes, constraints, and ordering'


@final
class MetaOrderingViolation(ASTViolation):
    """
    Forbid default ordering in model Meta classes.

    Any assignment to ``Meta.ordering`` with a value triggers this check,
    including an empty tuple.

    Reasoning:
        A default sort affects queries whose callers never asked for it.
        Ordering by a foreign key can also bring in the related model's
        default ordering.

    Solution:
        Remove the model option and call ``order_by()`` where order matters.
        Add a unique tie breaker for stable pagination.

    Example::

        # Correct:
        recent = Article.objects.order_by('-published_at', 'pk')


        # Wrong:
        class Article(models.Model):
            published_at = models.DateTimeField()

            @final
            class Meta:
                ordering = ('-published_at',)

    See also:
        `Django ordering costs
        <https://docs.djangoproject.com/en/stable/ref/models/options/#ordering>`__

    .. versionadded:: 0.1.0

    """

    code = 104
    error_template = 'Found default model ordering, use explicit order_by()'


@final
class UnmanagedModelViolation(ASTViolation):
    """
    Forbid explicitly disabling table management in model Meta classes.

    This check matches the literal ``False`` assigned to ``Meta.managed``.

    Reasoning:
        Django skips schema management for unmanaged models. A table present
        in production may be missing from a fresh test database.

    Solution:
        Omit the option for tables owned by Django. For an external table
        or view, keep the setting, document who creates it and suppress
        this rule locally. Arrange for the object to exist in tests.

    Example::

        # Correct: the reporting team creates this view.
        managed = False  # noqa: DSG105

        # Wrong: an application table should be created by migrations.
        managed = False

    See also:
        `Django unmanaged models and test setup
        <https://docs.djangoproject.com/en/stable/ref/models/options/#managed>`__

    .. versionadded:: 0.1.0

    """

    code = 105
    error_template = 'Found unmanaged model with Meta.managed = False'


@final
class FinalMetaViolation(ASTViolation):
    """
    Require an explicit final decorator on model Meta classes.

    Only an explicit ``Meta`` class needs a decorator. The checker recognizes
    ``@final``, ``@typing.final`` and ``@typing_extensions.final``.

    Reasoning:
        Inheriting a nested options class can carry over settings that the
        new model never declares. Marking ``Meta`` as ``@final`` lets type
        checkers flag unintended inheritance. Django does not require it.

    Solution:
        Decorate the nested class. The decorator has no runtime enforcement
        and does not prevent subclassing the model itself.

    Example::

        # Correct:
        class Book(models.Model):
            @final
            class Meta:
                db_table = 'books'


        # Wrong:
        class Book(models.Model):
            class Meta:
                db_table = 'books'

    See also:
        `Python typing.final
        <https://docs.python.org/3/library/typing.html#typing.final>`__

    .. versionadded:: 0.1.0

    """

    code = 106
    error_template = 'Found model Meta class without @final'
