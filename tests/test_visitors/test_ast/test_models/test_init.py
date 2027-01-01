from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from django_styleguide.violations.models import ModelInitViolation
from django_styleguide.visitors.ast.models.methods import ModelMethodsVisitor

if TYPE_CHECKING:
    from wemake_python_styleguide.options.validation import ValidatedOptions

    from tests.plugins.ast_tree import ParseTree
    from tests.test_visitors.conftest import AssertErrors, AssertLocation


model_init = """
class Book({0}):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
"""


@pytest.mark.parametrize('base', ['models.Model', 'Model', 'AbstractUser'])
def test_model_init(
    assert_errors: AssertErrors,
    assert_error_location: AssertLocation,
    parse_ast_tree: ParseTree,
    default_options: ValidatedOptions,
    base: str,
) -> None:
    """Report the constructor even when it only delegates to the parent."""
    tree = parse_ast_tree(model_init.format(base))
    visitor = ModelMethodsVisitor(default_options, tree=tree)
    visitor.run()

    assert_errors(visitor, [ModelInitViolation])
    assert_error_location(visitor, (3, 4))


@pytest.mark.parametrize(
    'code',
    [
        model_init.format('object'),
        'class Book(Model):\n    def __init_subclass__(cls): pass',
        'class Book(Model):\n    def new(self):\n        def __init__(): pass',
    ],
)
def test_valid_model_init(
    assert_errors: AssertErrors,
    parse_ast_tree: ParseTree,
    default_options: ValidatedOptions,
    code: str,
) -> None:
    """Ignore unrelated constructors, nested functions and other methods."""
    tree = parse_ast_tree(code)
    visitor = ModelMethodsVisitor(default_options, tree=tree)
    visitor.run()

    assert_errors(visitor, [])
