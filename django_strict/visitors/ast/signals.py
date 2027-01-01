import ast
from typing import final

from wemake_python_styleguide import types
from wemake_python_styleguide.visitors import base, decorators

from django_strict.logic import signals
from django_strict.violations.signals import SignalReceiverViolation


@final
@decorators.alias(
    'visit_decorated',
    ('visit_FunctionDef', 'visit_AsyncFunctionDef', 'visit_ClassDef'),
)
class SignalsVisitor(base.BaseNodeVisitor):
    """Check Django signal registrations."""

    def visit_decorated(
        self, node: types.AnyFunctionDef | ast.ClassDef
    ) -> None:
        """Check signal receiver decorators."""
        for decorator in node.decorator_list:
            if signals.is_receiver(decorator):
                self.add_violation(SignalReceiverViolation(decorator))

        self.generic_visit(node)
