import ast
from collections.abc import Iterator
from typing import Final

from wemake_python_styleguide.logic.source import node_to_string

from django_styleguide import constants

_THROUGH_POSITION: Final = 5
_DB_CONSTRAINT_POSITION: Final = 7


def get_relationship_field(call: ast.Call) -> str | None:
    """Return the field name for a recognized Django relationship."""
    prefix, _, name = node_to_string(call.func).rpartition('.')
    if (
        prefix in {'', 'models', 'django.db.models'}
        and name in constants.RELATIONSHIP_FIELDS
    ):
        return name
    if (
        prefix
        in {
            '',
            'fields',
            'contenttypes.fields',
            'django.contrib.contenttypes.fields',
        }
        and name in constants.GENERIC_RELATIONSHIP_FIELDS
    ):
        return name
    return None


def get_model_references(
    call: ast.Call,
    field: str,
) -> Iterator[tuple[str, ast.expr]]:
    """Yield explicit model arguments, stopping at positional unpacking."""
    positions = {0: 'to'}
    if field == 'ManyToManyField':
        positions[_THROUGH_POSITION] = 'through'

    for index, argument in enumerate(call.args):
        if isinstance(argument, ast.Starred):
            break
        name = positions.get(index)
        if name is not None:
            yield name, argument

    yield from (
        (keyword.arg, keyword.value)
        for keyword in call.keywords
        if keyword.arg is not None and keyword.arg in positions.values()
    )


def is_string_reference(name: str, node: ast.expr) -> bool:
    """Allow strings, the configured user model and an omitted intermediary."""
    if isinstance(node, ast.Constant):
        return isinstance(node.value, str) or (
            name == 'through' and node.value is None
        )
    return node_to_string(node) in {
        'settings.AUTH_USER_MODEL',
        'django.conf.settings.AUTH_USER_MODEL',
    }


def _get_argument(
    call: ast.Call,
    name: str,
    position: int | None,
) -> ast.expr | None:
    for keyword in call.keywords:
        if keyword.arg == name:
            return keyword.value

    if position is None or len(call.args) <= position:
        return None

    arguments = call.args[: position + 1]
    if any(isinstance(arg, ast.Starred) for arg in arguments):
        return None
    return call.args[position]


def get_db_constraint(call: ast.Call, field: str) -> ast.expr | None:
    """Find an explicit database constraint argument on a relationship."""
    # OneToOneField only accepts db_constraint via keyword arguments.
    position = None if field == 'OneToOneField' else _DB_CONSTRAINT_POSITION
    return _get_argument(call, 'db_constraint', position)


def get_do_nothing(call: ast.Call) -> ast.expr | None:
    """Locate a DO_NOTHING deletion policy on a relationship."""
    policy = _get_argument(call, 'on_delete', 1)
    if policy is None:
        return None

    if node_to_string(policy) in {
        'DO_NOTHING',
        'deletion.DO_NOTHING',
        'models.DO_NOTHING',
        'models.deletion.DO_NOTHING',
        'django.db.models.DO_NOTHING',
        'django.db.models.deletion.DO_NOTHING',
    }:
        return policy
    return None


def get_implicit_through(call: ast.Call) -> ast.expr | None:
    """Locate an explicit None or the field call when through is absent."""
    through = _get_argument(call, 'through', _THROUGH_POSITION)
    if isinstance(through, ast.Constant) and through.value is None:
        return through
    if through is not None:
        return None

    # Unpacked arguments may provide the intermediary model.
    if any(isinstance(arg, ast.Starred) for arg in call.args):
        return None
    if any(keyword.arg is None for keyword in call.keywords):
        return None
    return call
