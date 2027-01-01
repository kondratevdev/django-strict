from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from django_styleguide.violations.relationships import (
    DisabledDBConstraintViolation,
    GenericRelationViolation,
    ImplicitThroughModelViolation,
    StringModelReferenceViolation,
)
from django_styleguide.visitors.ast.models.relationships import (
    ModelRelationshipsVisitor,
)

if TYPE_CHECKING:
    from wemake_python_styleguide.options.validation import ValidatedOptions

    from tests.plugins.ast_tree import ParseTree
    from tests.test_visitors.conftest import AssertErrors, AssertLocation


model_field = """
class Book(models.Model):
    {0}
"""


@pytest.mark.parametrize(
    'field',
    [
        'author = models.ForeignKey(Author, models.CASCADE)',
        'author: Field = OneToOneField(to=users.User, on_delete=CASCADE)',
        "tags = django.db.models.ManyToManyField(Tag, through='BookTag')",
        "tags = ManyToManyField('Tag', through=BookTag)",
        "tags = ManyToManyField('Tag', None, None, None, None, BookTag)",
        'author = ForeignKey(get_user_model(), CASCADE)',
        'author = ForeignKey(to=None, on_delete=CASCADE)',
    ],
)
def test_model_reference(
    assert_errors: AssertErrors,
    parse_ast_tree: ParseTree,
    default_options: ValidatedOptions,
    field: str,
) -> None:
    """Report direct model references in relationship declarations."""
    tree = parse_ast_tree(model_field.format(field))
    visitor = ModelRelationshipsVisitor(default_options, tree=tree)
    visitor.run()

    assert_errors(visitor, [StringModelReferenceViolation])


def test_reference_location(
    assert_error_location: AssertLocation,
    parse_ast_tree: ParseTree,
    default_options: ValidatedOptions,
) -> None:
    """Report the reference on its own line."""
    tree = parse_ast_tree(
        model_field.format(
            'tags = ManyToManyField(\n'
            '        Tag,\n'
            '        through="BookTag",\n'
            '    )',
        ),
    )
    visitor = ModelRelationshipsVisitor(default_options, tree=tree)
    visitor.run()

    assert_error_location(visitor, (4, 8))


@pytest.mark.parametrize(
    'code',
    [
        model_field.format("author = models.ForeignKey('users.User', CASCADE)"),
        model_field.format(
            "parent = OneToOneField(to='self', on_delete=CASCADE)"
        ),
        model_field.format("tags = ManyToManyField('Tag', through='BookTag')"),
        model_field.format(
            'author = ForeignKey(settings.AUTH_USER_MODEL, CASCADE)'
        ),
        model_field.format('author = ForeignKey(*args, **kwargs)'),
        model_field.format('author = other.ForeignKey(Author)'),
        model_field.format('title = models.CharField(max_length=100)'),
        model_field.format('author: Author'),
        model_field.format('def build(self): return ForeignKey(Author)'),
        'class Book:\n    author = ForeignKey(Author)',
    ],
)
def test_valid_model_reference(
    assert_errors: AssertErrors,
    parse_ast_tree: ParseTree,
    default_options: ValidatedOptions,
    code: str,
) -> None:
    """Accept string references and ignore unrelated calls."""
    tree = parse_ast_tree(code)
    visitor = ModelRelationshipsVisitor(default_options, tree=tree)
    visitor.run()

    assert_errors(visitor, [])


@pytest.mark.parametrize(
    'field',
    [
        'GenericForeignKey()',
        "GenericForeignKey('kind', 'target_id')",
        'GenericRelation(Comment)',
        "fields.GenericRelation('Comment')",
        'django.contrib.contenttypes.fields.GenericForeignKey()',
    ],
)
def test_generic_relation(
    assert_errors: AssertErrors,
    assert_error_location: AssertLocation,
    parse_ast_tree: ParseTree,
    default_options: ValidatedOptions,
    field: str,
) -> None:
    """Report the generic field constructor regardless of its arguments."""
    tree = parse_ast_tree(model_field.format(f'target = {field}'))
    visitor = ModelRelationshipsVisitor(default_options, tree=tree)
    visitor.run()

    assert_errors(visitor, [GenericRelationViolation])
    assert_error_location(visitor, (3, 13))


@pytest.mark.parametrize(
    'code',
    [
        model_field.format('target = other.GenericForeignKey()'),
        model_field.format('target = GenericRelationManager()'),
        model_field.format("target = models.ForeignKey('Book', CASCADE)"),
        'class Book:\n    target = GenericRelation(Comment)',
    ],
)
def test_valid_relationship(
    assert_errors: AssertErrors,
    parse_ast_tree: ParseTree,
    default_options: ValidatedOptions,
    code: str,
) -> None:
    """Ignore unrelated classes, constructors and ordinary foreign keys."""
    tree = parse_ast_tree(code)
    visitor = ModelRelationshipsVisitor(default_options, tree=tree)
    visitor.run()

    assert_errors(visitor, [])


@pytest.mark.parametrize(
    'field',
    [
        "models.ForeignKey('Author', CASCADE, db_constraint=False)",
        "OneToOneField(to='Author', on_delete=CASCADE, db_constraint=False)",
        "models.ManyToManyField('Author', db_constraint=False)",
        "ForeignKey('A', CASCADE, None, None, None, False, None, False)",
        "ManyToManyField('A', None, None, None, None, None, None, False)",
    ],
)
def test_disabled_db_constraint(
    assert_errors: AssertErrors,
    parse_ast_tree: ParseTree,
    default_options: ValidatedOptions,
    field: str,
) -> None:
    """Report an explicitly disabled foreign key constraint."""
    tree = parse_ast_tree(model_field.format(f'author = {field}'))
    visitor = ModelRelationshipsVisitor(default_options, tree=tree)
    visitor.run()

    assert_errors(
        visitor,
        [DisabledDBConstraintViolation],
        ignored_types=ImplicitThroughModelViolation,
    )


@pytest.mark.parametrize(
    'field',
    [
        "ForeignKey('A', CASCADE, db_constraint=True)",
        "ForeignKey('A', CASCADE, db_constraint=flag)",
        "ForeignKey('A', CASCADE, parent_link=False)",
        "ManyToManyField('A', symmetrical=False, through='Link')",
        "ManyToManyField('A', *options, None, None, None, None, None, False)",
        "other.ForeignKey('A', db_constraint=False)",
    ],
)
def test_valid_db_constraint(
    assert_errors: AssertErrors,
    parse_ast_tree: ParseTree,
    default_options: ValidatedOptions,
    field: str,
) -> None:
    """Ignore other options and values unknown at lint time."""
    tree = parse_ast_tree(model_field.format(f'author = {field}'))
    visitor = ModelRelationshipsVisitor(default_options, tree=tree)
    visitor.run()

    assert_errors(visitor, [])
