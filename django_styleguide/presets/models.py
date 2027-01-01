from typing import Final

from wemake_python_styleguide.checker import VisitorClass

from django_styleguide.visitors.ast.models import meta, methods, relationships

PRESET: Final[tuple[VisitorClass, ...]] = (
    methods.ModelMethodsVisitor,
    meta.ModelMetaVisitor,
    relationships.ModelRelationshipsVisitor,
)
"""Django model visitors shared by Flake8 and external preset consumers."""
