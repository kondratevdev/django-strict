import ast
from typing import final

from typing_extensions import override
from wemake_python_styleguide.visitors import base

from django_styleguide import constants
from django_styleguide.logic import models, relationships
from django_styleguide.violations.relationships import (
    DisabledDBConstraintViolation,
    DoNothingOnDeleteViolation,
    GenericRelationViolation,
    ImplicitThroughModelViolation,
    StringModelReferenceViolation,
)


@final
class ModelRelationshipsVisitor(base.BaseNodeVisitor):
    """Check relationship fields declared on Django models."""

    @override
    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        """Check field assignments in the model body."""
        if models.has_model_base(node):
            for statement in node.body:
                if isinstance(statement, ast.Assign | ast.AnnAssign):
                    self._check_field(statement.value)
        self.generic_visit(node)

    def _check_field(self, node: ast.expr | None) -> None:
        if not isinstance(node, ast.Call):
            return

        field = relationships.get_relationship_field(node)
        if field is None:
            return

        if field in constants.MODEL_GENERIC_RELATIONSHIP_FIELDS:
            self.add_violation(GenericRelationViolation(node, text=field))
            # Generic relations use different constructor arguments, so the
            # remaining checks would misinterpret their positional arguments.
            return

        self._check_model_references(node, field)
        self._check_db_constraint(node, field)
        self._check_on_delete(node, field)
        self._check_through(node, field)

    def _check_model_references(self, node: ast.Call, field: str) -> None:
        references = relationships.get_model_references(node, field)
        for name, reference in references:
            if not relationships.is_string_reference(name, reference):
                self.add_violation(StringModelReferenceViolation(reference))

    def _check_db_constraint(self, node: ast.Call, field: str) -> None:
        constraint = relationships.get_db_constraint(node, field)
        if isinstance(constraint, ast.Constant) and constraint.value is False:
            self.add_violation(DisabledDBConstraintViolation(constraint))

    def _check_on_delete(self, node: ast.Call, field: str) -> None:
        policy = relationships.get_do_nothing(node, field)
        if policy is not None:
            self.add_violation(DoNothingOnDeleteViolation(policy))

    def _check_through(self, node: ast.Call, field: str) -> None:
        implicit = relationships.get_implicit_through(node, field)
        if implicit is not None:
            self.add_violation(ImplicitThroughModelViolation(implicit))
