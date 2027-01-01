from typing import Final

from wemake_python_styleguide.checker import VisitorClass

from django_styleguide.visitors.ast.models import meta, methods

PRESET: Final[tuple[VisitorClass, ...]] = (
    methods.ModelMethodsVisitor,
    meta.ModelMetaVisitor,
)
"""Django model visitors shared by Flake8 and external preset consumers."""
