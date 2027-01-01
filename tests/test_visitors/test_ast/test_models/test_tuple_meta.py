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
        'indexes = []',
        'ordering = ["title"]',
        'constraints: ClassVar = []',
        'other = indexes = []',
        'indexes = constraints = []',
    ],
)
def test_wrong_meta_options(
    assert_errors: AssertErrors,
    parse_ast_tree: ParseTree,
    default_options: ValidatedOptions,
    attribute: str,
) -> None:
    """Report each list literal once, even with chained assignments."""
    tree = parse_ast_tree(model_meta.format(attribute))
    visitor = ModelMetaVisitor(default_options, tree=tree)
    visitor.run()

    assert_errors(
        visitor,
        [TupleMetaViolation],
        ignored_types=MetaOrderingViolation,
    )


@pytest.mark.parametrize(
    'code',
    [
        model_meta.format('indexes = (models.Index(fields=["title"]),)'),
        model_meta.format('constraints: ClassVar = ()'),
        model_meta.format('ordering = ("title",)'),
        model_meta.format('permissions = []'),
        model_meta.format('config.indexes = []'),
        model_meta.format('def helper(self): indexes = []'),
        'class Book(models.Model): indexes = []',
        'class Book:\n    class Meta: indexes = []',
        'class Book(Model):\n    class Aux:\n        class Meta: indexes = []',
    ],
)
def test_correct_meta_options(
    assert_errors: AssertErrors,
    parse_ast_tree: ParseTree,
    default_options: ValidatedOptions,
    code: str,
) -> None:
    """Ignore tuples and lists outside the model's own Meta options."""
    tree = parse_ast_tree(code)
    visitor = ModelMetaVisitor(default_options, tree=tree)
    visitor.run()

    assert_errors(visitor, [], ignored_types=MetaOrderingViolation)


def test_meta_option_location(
    assert_error_location: AssertLocation,
    parse_ast_tree: ParseTree,
    default_options: ValidatedOptions,
) -> None:
    """Point to the opening bracket of the list."""
    tree = parse_ast_tree(model_meta.format('indexes = []'))
    visitor = ModelMetaVisitor(default_options, tree=tree)
    visitor.run()

    assert_error_location(visitor, (5, 18))
