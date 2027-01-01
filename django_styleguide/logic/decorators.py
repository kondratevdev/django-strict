import ast
from typing import Final

from wemake_python_styleguide.logic.source import node_to_string

_FINAL_DECORATORS: Final = frozenset((
    'final',
    'typing.final',
    'typing_extensions.final',
))


def is_final(node: ast.ClassDef) -> bool:
    """Check whether the class is decorated with ``typing.final``."""
    return any(
        node_to_string(decorator) in _FINAL_DECORATORS
        for decorator in node.decorator_list
    )
