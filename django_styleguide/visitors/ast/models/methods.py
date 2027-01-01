import ast
from typing import final

from wemake_python_styleguide import types
from wemake_python_styleguide.logic import nodes
from wemake_python_styleguide.visitors import base, decorators

from django_styleguide import constants
from django_styleguide.logic import models
from django_styleguide.violations.models import (
    ModelInitViolation,
    ModelLifecycleMethodViolation,
)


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
            self._check_init(node)
        self.generic_visit(node)

    def _check_lifecycle_method(self, node: types.AnyFunctionDef) -> None:
        if node.name in constants.MODEL_LIFECYCLE_METHODS:
            self.add_violation(
                ModelLifecycleMethodViolation(
                    node,
                    text=node.name,
                ),
            )

    def _check_init(self, node: types.AnyFunctionDef) -> None:
        if node.name == '__init__':
            self.add_violation(ModelInitViolation(node))
