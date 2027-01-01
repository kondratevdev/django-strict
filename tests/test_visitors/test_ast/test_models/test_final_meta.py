from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from django_styleguide.violations.models import FinalMetaViolation
from django_styleguide.visitors.ast.models.meta import ModelMetaVisitor

if TYPE_CHECKING:
    from wemake_python_styleguide.options.validation import ValidatedOptions

    from tests.plugins.ast_tree import ParseTree
    from tests.test_visitors.conftest import AssertErrors, AssertLocation


model_meta = """
class Book(models.Model):
    {0}
    class Meta:
        pass
"""


@pytest.mark.parametrize('decorator', ['', '@other.final', '@final()'])
def test_missing_final(
    assert_errors: AssertErrors,
    assert_error_location: AssertLocation,
    parse_ast_tree: ParseTree,
    default_options: ValidatedOptions,
    decorator: str,
) -> None:
    """Report the Meta class when the final decorator is missing."""
    tree = parse_ast_tree(model_meta.format(decorator))
    visitor = ModelMetaVisitor(default_options, tree=tree)
    visitor.run()

    assert_errors(visitor, [FinalMetaViolation])
    assert_error_location(visitor, (4, 4))


@pytest.mark.parametrize(
    'code',
    [
        model_meta.format('@final'),
        model_meta.format('@typing.final'),
        model_meta.format('@typing_extensions.final'),
        model_meta.format('@other\n    @final'),
        'class Book(Model): pass',
        'class Book:\n    class Meta: pass',
    ],
)
def test_valid_final_meta(
    assert_errors: AssertErrors,
    parse_ast_tree: ParseTree,
    default_options: ValidatedOptions,
    code: str,
) -> None:
    """Accept final Meta classes and ignore unrelated classes."""
    tree = parse_ast_tree(code)
    visitor = ModelMetaVisitor(default_options, tree=tree)
    visitor.run()

    assert_errors(visitor, [])
