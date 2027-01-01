from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from django_styleguide.violations.models import ModelLifecycleMethodViolation
from django_styleguide.visitors.ast.models.methods import ModelMethodsVisitor

if TYPE_CHECKING:
    from wemake_python_styleguide.options.validation import ValidatedOptions

    from tests.plugins.ast_tree import ParseTree
    from tests.test_visitors.conftest import AssertErrors


model_method = """
class Book(models.Model):
    {0}
"""


@pytest.mark.parametrize(
    'method',
    [
        'def save(self): super().save()',
        'async def asave(self): pass',
        'def delete(self): pass',
        'async def adelete(self): pass',
        '@classmethod\n    def from_db(cls, db, fields, values): pass',
        'def refresh_from_db(self): pass',
        'async def arefresh_from_db(self): pass',
        'def clean(self): pass',
        'def clean_fields(self): pass',
        'def full_clean(self): pass',
        'def validate_unique(self): pass',
        'def validate_constraints(self): pass',
    ],
)
def test_lifecycle_methods(
    assert_errors: AssertErrors,
    parse_ast_tree: ParseTree,
    default_options: ValidatedOptions,
    method: str,
) -> None:
    """Report each Django lifecycle override on the model."""
    tree = parse_ast_tree(model_method.format(method))
    visitor = ModelMethodsVisitor(default_options, tree=tree)
    visitor.run()

    assert_errors(visitor, [ModelLifecycleMethodViolation])
