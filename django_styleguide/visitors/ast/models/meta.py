import ast
from typing import Final, final

from typing_extensions import override
from wemake_python_styleguide.compat.functions import get_assign_targets
from wemake_python_styleguide.visitors import base

from django_styleguide.logic import decorators, models
from django_styleguide.violations.models import (
    FinalMetaViolation,
    MetaOrderingViolation,
    TupleMetaViolation,
    UnmanagedModelViolation,
)

_MANAGED_OPTION: Final = 'managed'
_ORDERING_OPTION: Final = 'ordering'
_TUPLE_META_OPTIONS: Final = frozenset((
    'indexes',
    'constraints',
    _ORDERING_OPTION,
))


@final
class ModelMetaVisitor(base.BaseNodeVisitor):
    """Check options declared in a Django model's Meta class."""

    @override
    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        """Check explicit Meta declarations on recognized models."""
        if models.has_model_base(node):
            meta = models.get_model_meta(node)
            if meta is not None:
                self._check_final(meta)
                self._check_meta_options(meta)
        self.generic_visit(node)

    def _check_meta_options(self, meta: ast.ClassDef) -> None:
        for statement in meta.body:
            if isinstance(statement, ast.Assign | ast.AnnAssign):
                self._check_ordering(statement)
                self._check_tuple_option(statement)
                self._check_managed(statement)

    def _check_final(self, meta: ast.ClassDef) -> None:
        if not decorators.is_final(meta):
            self.add_violation(FinalMetaViolation(meta))

    def _check_managed(self, node: ast.Assign | ast.AnnAssign) -> None:
        if (
            not isinstance(node.value, ast.Constant)
            or node.value.value is not False
        ):
            return

        for target in get_assign_targets(node):
            if isinstance(target, ast.Name) and target.id == _MANAGED_OPTION:
                self.add_violation(UnmanagedModelViolation(target))
                return

    def _check_ordering(self, node: ast.Assign | ast.AnnAssign) -> None:
        if node.value is None:
            return

        for target in get_assign_targets(node):
            if isinstance(target, ast.Name) and target.id == _ORDERING_OPTION:
                self.add_violation(MetaOrderingViolation(target))
                return

    def _check_tuple_option(self, node: ast.Assign | ast.AnnAssign) -> None:
        if not isinstance(node.value, ast.List):
            return

        for target in get_assign_targets(node):
            if (
                isinstance(target, ast.Name)
                and target.id in _TUPLE_META_OPTIONS
            ):
                self.add_violation(TupleMetaViolation(node.value))
                return
