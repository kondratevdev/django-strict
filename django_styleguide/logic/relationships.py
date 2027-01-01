import ast
from collections.abc import Iterator
from typing import Final

from wemake_python_styleguide.logic.source import node_to_string

from django_styleguide import constants

_MODEL_FIELD_PREFIXES: Final = frozenset((
    '',
    'models',
    'django.db.models',
))
_GENERIC_FIELD_PREFIXES: Final = frozenset((
    '',
    'fields',
    'contenttypes.fields',
    'django.contrib.contenttypes.fields',
))
_AUTH_USER_MODEL_NAMES: Final = frozenset((
    'settings.AUTH_USER_MODEL',
    'django.conf.settings.AUTH_USER_MODEL',
))
_DO_NOTHING_NAMES: Final = frozenset((
    'DO_NOTHING',
    'deletion.DO_NOTHING',
    'models.DO_NOTHING',
    'models.deletion.DO_NOTHING',
    'django.db.models.DO_NOTHING',
    'django.db.models.deletion.DO_NOTHING',
))
_THROUGH_ARGUMENT: Final = 'through'
_THROUGH_POSITION: Final = 5
_DB_CONSTRAINT_POSITION: Final = 7


def get_relationship_field(call: ast.Call) -> str | None:
    """Return the field name for a recognized Django relationship."""
    prefix, _, name = node_to_string(call.func).rpartition('.')
    if (
        prefix in _MODEL_FIELD_PREFIXES
        and name in constants.MODEL_RELATIONSHIP_FIELDS
    ):
        return name

    if (
        prefix in _GENERIC_FIELD_PREFIXES
        and name in constants.MODEL_GENERIC_RELATIONSHIP_FIELDS
    ):
        return name

    return None


def get_model_references(
    call: ast.Call,
    field: str,
) -> Iterator[tuple[str, ast.expr]]:
    """Yield explicit model arguments, stopping at positional unpacking."""
    positions = {0: 'to'}
    if field == constants.MODEL_MANY_TO_MANY_FIELD:
        positions[_THROUGH_POSITION] = _THROUGH_ARGUMENT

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
            name == _THROUGH_ARGUMENT and node.value is None
        )
    return node_to_string(node) in _AUTH_USER_MODEL_NAMES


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


def get_do_nothing(call: ast.Call, field: str) -> ast.expr | None:
    """Locate a DO_NOTHING deletion policy on a relationship."""
    if field == constants.MODEL_MANY_TO_MANY_FIELD:
        return None

    policy = _get_argument(call, 'on_delete', 1)
    if policy is None:
        return None

    if node_to_string(policy) in _DO_NOTHING_NAMES:
        return policy
    return None


def get_implicit_through(call: ast.Call, field: str) -> ast.expr | None:
    """Locate an explicit None or the field call when through is absent."""
    if field != constants.MODEL_MANY_TO_MANY_FIELD:
        return None

    through = _get_argument(call, _THROUGH_ARGUMENT, _THROUGH_POSITION)
    if isinstance(through, ast.Constant) and through.value is None:
        return through
    if through is not None:
        return None

    # Unpacked arguments may provide the intermediary model.
    has_star_args = any(isinstance(arg, ast.Starred) for arg in call.args)
    if has_star_args or any(keyword.arg is None for keyword in call.keywords):
        return None
    return call
