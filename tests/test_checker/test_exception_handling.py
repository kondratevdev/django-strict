import ast
from contextlib import suppress

import pytest
from typing_extensions import override
from wemake_python_styleguide.checker import Checker as WPSChecker
from wemake_python_styleguide.options.validation import ValidatedOptions
from wemake_python_styleguide.visitors.base import BaseNodeVisitor

from django_styleguide.checker import Checker
from django_styleguide.violations.system import InternalErrorViolation


class _BrokenVisitor(BaseNodeVisitor):
    @override
    def visit(self, _tree: ast.AST) -> None:
        raise ValueError('Message from visitor')


def test_exception_handling(
    default_options: ValidatedOptions,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Ensures that checker works with module names."""
    WPSChecker.parse_options(default_options)
    checker = Checker(tree=ast.parse(''), file_tokens=[], filename='test.py')
    checker._visitors = [_BrokenVisitor]  # type: ignore[misc]  # noqa: SLF001

    with suppress(StopIteration):
        violation = next(checker.run())
        assert violation[2][7:] == InternalErrorViolation.error_template

    captured = capsys.readouterr()
    assert 'ValueError: Message from visitor' in captured.out
