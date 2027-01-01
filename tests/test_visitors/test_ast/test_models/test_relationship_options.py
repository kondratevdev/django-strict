from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from django_styleguide.violations.relationships import (
    DoNothingOnDeleteViolation,
    ImplicitThroughModelViolation,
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
        "ForeignKey('A', DO_NOTHING)",
        "models.OneToOneField('A', models.DO_NOTHING)",
        "models.ForeignKey(to='A', on_delete=django.db.models.DO_NOTHING)",
        "OneToOneField('A', on_delete=models.deletion.DO_NOTHING)",
    ],
)
def test_do_nothing(
    assert_errors: AssertErrors,
    parse_ast_tree: ParseTree,
    default_options: ValidatedOptions,
    field: str,
) -> None:
    """Report an explicit DO_NOTHING policy."""
    tree = parse_ast_tree(model_field.format(f'author = {field}'))
    visitor = ModelRelationshipsVisitor(default_options, tree=tree)
    visitor.run()

    assert_errors(visitor, [DoNothingOnDeleteViolation])


@pytest.mark.parametrize(
    'field',
    [
        "models.ManyToManyField('Tag')",
        "ManyToManyField(to='Tag', through=None)",
        "ManyToManyField('Tag', None, None, None, None, None)",
        "ManyToManyField('Tag', through=None, **options)",
    ],
)
def test_implicit_through_model(
    assert_errors: AssertErrors,
    parse_ast_tree: ParseTree,
    default_options: ValidatedOptions,
    field: str,
) -> None:
    """Report missing and explicitly empty intermediary models."""
    tree = parse_ast_tree(model_field.format(f'tags = {field}'))
    visitor = ModelRelationshipsVisitor(default_options, tree=tree)
    visitor.run()

    assert_errors(visitor, [ImplicitThroughModelViolation])


@pytest.mark.parametrize(
    'field',
    [
        "ForeignKey('A', on_delete=models.PROTECT)",
        "OneToOneField('A', other.DO_NOTHING)",
        "ForeignKey('A', *options)",
        "ManyToManyField('Tag', **options)",
        "ManyToManyField('Tag', None, None, None, None, 'BookTag')",
        "ManyToManyField('Tag', through='BookTag')",
    ],
)
def test_valid_relationship_options(
    assert_errors: AssertErrors,
    parse_ast_tree: ParseTree,
    default_options: ValidatedOptions,
    field: str,
) -> None:
    """Allow explicit intermediaries and skip unknown arguments."""
    tree = parse_ast_tree(model_field.format(f'target = {field}'))
    visitor = ModelRelationshipsVisitor(default_options, tree=tree)
    visitor.run()

    assert_errors(visitor, [])


@pytest.mark.parametrize(
    ('field', 'location'),
    [
        ("ForeignKey('A',\n        on_delete=models.DO_NOTHING)", (4, 18)),
        ("ManyToManyField('A')", (3, 13)),
        ("ManyToManyField('A',\n        through=None)", (4, 16)),
    ],
)
def test_relationship_option_location(
    assert_error_location: AssertLocation,
    parse_ast_tree: ParseTree,
    default_options: ValidatedOptions,
    field: str,
    location: tuple[int, int],
) -> None:
    """Point to the offending value or the call for a missing argument."""
    tree = parse_ast_tree(model_field.format(f'target = {field}'))
    visitor = ModelRelationshipsVisitor(default_options, tree=tree)
    visitor.run()

    assert_error_location(visitor, location)
