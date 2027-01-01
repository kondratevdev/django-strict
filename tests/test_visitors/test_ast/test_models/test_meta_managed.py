from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from django_styleguide.violations.models import UnmanagedModelViolation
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
        'managed = False',
        'managed: bool = False',
        'managed = other = False',
    ],
)
def test_unmanaged_model(
    assert_errors: AssertErrors,
    assert_error_location: AssertLocation,
    parse_ast_tree: ParseTree,
    default_options: ValidatedOptions,
    attribute: str,
) -> None:
    """Report the managed option when it explicitly disables management."""
    tree = parse_ast_tree(model_meta.format(attribute))
    visitor = ModelMetaVisitor(default_options, tree=tree)
    visitor.run()

    assert_errors(visitor, [UnmanagedModelViolation])
    assert_error_location(visitor, (5, 8))


@pytest.mark.parametrize(
    'code',
    [
        model_meta.format('managed = True'),
        model_meta.format('managed: bool'),
        model_meta.format('managed = MANAGED'),
        model_meta.format('managed = 0'),
        model_meta.format('abstract = False'),
        model_meta.format('config.managed = False'),
        'class Book(Model): managed = False',
        'class Book:\n    class Meta: managed = False',
    ],
)
def test_no_unmanaged_model(
    assert_errors: AssertErrors,
    parse_ast_tree: ParseTree,
    default_options: ValidatedOptions,
    code: str,
) -> None:
    """Ignore other values and unrelated assignments."""
    tree = parse_ast_tree(code)
    visitor = ModelMetaVisitor(default_options, tree=tree)
    visitor.run()

    assert_errors(visitor, [])
