import ast
from typing import Final, final

from wemake_python_styleguide import types
from wemake_python_styleguide.logic import nodes
from wemake_python_styleguide.visitors import base, decorators

from django_styleguide.logic import models
from django_styleguide.violations.models import ModelLifecycleMethodViolation

_LIFECYCLE_METHODS: Final = frozenset((
    'save',
    'asave',
    'delete',
    'adelete',
    'from_db',
    'refresh_from_db',
    'arefresh_from_db',
    'clean',
    'clean_fields',
    'full_clean',
    'validate_unique',
    'validate_constraints',
))


@final
@decorators.alias(
    'visit_any_function',
    (
        'visit_FunctionDef',
        'visit_AsyncFunctionDef',
    ),
)
class ModelMethodsVisitor(base.BaseNodeVisitor):
    """Check methods defined on Django models."""

    def visit_any_function(self, node: types.AnyFunctionDef) -> None:
        """Checking class methods: async and regular."""
        context = nodes.get_context(node)
        if isinstance(context, ast.ClassDef) and models.has_model_base(context):
            self._check_lifecycle_method(node)
        self.generic_visit(node)

    def _check_lifecycle_method(self, node: types.AnyFunctionDef) -> None:
        if node.name in _LIFECYCLE_METHODS:
            self.add_violation(
                ModelLifecycleMethodViolation(
                    node,
                    text=node.name,
                ),
            )
