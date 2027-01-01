from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from django_strict.violations.signals import SignalReceiverViolation
from django_strict.visitors.ast.signals import SignalsVisitor

if TYPE_CHECKING:
    from wemake_python_styleguide.options.validation import ValidatedOptions

    from tests.plugins.ast_tree import ParseTree
    from tests.test_visitors.conftest import AssertErrors, AssertLocation


signal_receiver = """
@other
@{0}(post_save, sender=Book)
async def handle(sender, **kwargs):
    pass
"""

multiple_receivers = """
@receiver(post_save)
@receiver(post_delete)
def handle(**kwargs): ...
"""


@pytest.mark.parametrize(
    'name',
    [
        'receiver',
        'dispatch.receiver',
        'django.dispatch.receiver',
        'django.dispatch.dispatcher.receiver',
    ],
)
def test_receiver(
    name: str,
    parse_ast_tree: ParseTree,
    default_options: ValidatedOptions,
    assert_errors: AssertErrors,
    assert_error_location: AssertLocation,
) -> None:
    """Report the receiver decorator itself."""
    tree = parse_ast_tree(signal_receiver.format(name))
    visitor = SignalsVisitor(default_options, tree=tree)
    visitor.run()

    assert_errors(visitor, [SignalReceiverViolation])
    assert_error_location(visitor, (3, 1))


@pytest.mark.parametrize(
    'code',
    [
        'from django.dispatch import receiver as on\n@on(event)\ndef f(): ...',
        '@other.receiver(event)\ndef handle(): ...',
        '@property\ndef title(): ...',
        'receiver(post_save)(handle)',
        'post_save.connect(handle)',
    ],
)
def test_unrelated_decorators(
    code: str,
    parse_ast_tree: ParseTree,
    default_options: ValidatedOptions,
    assert_errors: AssertErrors,
) -> None:
    """Ignore non-Django decorators and registration outside decorators."""
    visitor = SignalsVisitor(default_options, tree=parse_ast_tree(code))
    visitor.run()

    assert_errors(visitor, [])


def test_multiple_receivers(
    parse_ast_tree: ParseTree,
    default_options: ValidatedOptions,
    assert_errors: AssertErrors,
) -> None:
    """Report each registration on the same handler."""
    tree = parse_ast_tree(multiple_receivers)
    visitor = SignalsVisitor(default_options, tree=tree)
    visitor.run()

    assert_errors(visitor, [SignalReceiverViolation, SignalReceiverViolation])
