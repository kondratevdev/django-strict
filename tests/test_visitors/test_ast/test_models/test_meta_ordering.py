from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from django_styleguide.violations.models import (
    MetaOrderingViolation,
    TupleMetaViolation,
)
from django_styleguide.visitors.ast.models.meta import ModelMetaVisitor

if TYPE_CHECKING:
    from wemake_python_styleguide.options.validation import ValidatedOptions

    from tests.plugins.ast_tree import ParseTree
    from tests.test_visitors.conftest import AssertErrors, AssertLocation


model_meta = """
class Book(models.Model):
    @final
    class Meta:
        {0}
"""


@pytest.mark.parametrize(
    'attribute',
    [
        'ordering = ("title",)',
        'ordering: ClassVar = DEFAULT_ORDERING',
    ],
)
def test_meta_ordering(
    assert_errors: AssertErrors,
    assert_error_location: AssertLocation,
    parse_ast_tree: ParseTree,
    default_options: ValidatedOptions,
    attribute: str,
) -> None:
    """Report the ordering name once, regardless of the assigned value."""
    tree = parse_ast_tree(model_meta.format(attribute))
    visitor = ModelMetaVisitor(default_options, tree=tree)
    visitor.run()

    assert_errors(visitor, [MetaOrderingViolation])
    assert_error_location(visitor, (5, 8))


@pytest.mark.parametrize(
    'code',
    [
        model_meta.format('ordering: ClassVar'),
        model_meta.format('config.ordering = ["title"]'),
        model_meta.format('def helper(self): ordering = ["title"]'),
        'class Book(Model): ordering = ["title"]',
        'class Book:\n    class Meta: ordering = ["title"]',
    ],
)
def test_no_meta_ordering(
    assert_errors: AssertErrors,
    parse_ast_tree: ParseTree,
    default_options: ValidatedOptions,
    code: str,
) -> None:
    """Ignore assignments that do not set ordering on a model Meta class."""
    tree = parse_ast_tree(code)
    visitor = ModelMetaVisitor(default_options, tree=tree)
    visitor.run()

    assert_errors(visitor, [])


@pytest.mark.parametrize(
    'attribute',
    ['ordering = ["title"]', 'ordering = other = ["title"]'],
)
def test_ordering_list(
    assert_errors: AssertErrors,
    parse_ast_tree: ParseTree,
    default_options: ValidatedOptions,
    attribute: str,
) -> None:
    """Report both rules so Flake8 can filter them independently."""
    tree = parse_ast_tree(model_meta.format(attribute))
    visitor = ModelMetaVisitor(default_options, tree=tree)
    visitor.run()

    assert_errors(visitor, [MetaOrderingViolation, TupleMetaViolation])
