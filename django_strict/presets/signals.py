from typing import Final

from wemake_python_styleguide.checker import VisitorClass

from django_strict.visitors.ast.signals import SignalsVisitor

PRESET: Final[tuple[VisitorClass, ...]] = (SignalsVisitor,)
"""Django signal visitors shared by Flake8 and external preset consumers."""
