import ast
from typing import Final

from wemake_python_styleguide.logic.source import node_to_string

_RECEIVER_NAMES: Final = frozenset((
    'receiver',
    'dispatch.receiver',
    'django.dispatch.receiver',
    'django.dispatch.dispatcher.receiver',
))


def is_receiver(node: ast.expr) -> bool:
    """Check for a call to a known Django receiver decorator."""
    return (
        isinstance(node, ast.Call)
        and node_to_string(node.func) in _RECEIVER_NAMES
    )
