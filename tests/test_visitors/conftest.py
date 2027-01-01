import tokenize
from collections.abc import Callable, Sequence
from typing import TypeAlias

import pytest
from wemake_python_styleguide.logic.source import node_to_string
from wemake_python_styleguide.violations.base import (
    ASTViolation,
    BaseViolation,
    TokenizeViolation,
)
from wemake_python_styleguide.visitors.base import (
    BaseNodeVisitor,
    BaseTokenVisitor,
    BaseVisitor,
)

_IgnoredTypes: TypeAlias = (
    type[BaseViolation] | tuple[type[BaseViolation], ...] | None
)
AssertErrors: TypeAlias = Callable[..., None]
AssertLocation: TypeAlias = Callable[[BaseVisitor, tuple[int, int]], None]


def _produce_error_message(visitor: BaseVisitor) -> str:  # pragma: no cover
    if isinstance(visitor, BaseNodeVisitor):
        return f'\n{node_to_string(visitor.tree)}'
    if isinstance(visitor, BaseTokenVisitor):
        return f'\n {tokenize.untokenize(visitor.file_tokens)}'
    return ''


@pytest.fixture(scope='session')
def assert_errors() -> AssertErrors:
    """Helper function to assert visitor violations."""

    def factory(
        visitor: BaseVisitor,
        expected_errors: Sequence[type[BaseViolation]],
        *,
        ignored_types: _IgnoredTypes = None,
    ) -> None:
        if ignored_types:
            real_errors = [
                error
                for error in visitor.violations
                if not isinstance(error, ignored_types)
            ]
        else:
            real_errors = visitor.violations

        assert len(real_errors) == len(expected_errors), _produce_error_message(
            visitor,
        )

        for index, error in enumerate(real_errors):
            assert expected_errors[index].disabled_since is None
            assert error.code == expected_errors[index].code
            if isinstance(error, ASTViolation | TokenizeViolation):
                # NOTE: Keep the WPS runtime check despite non-null annotations.
                node = error._node  # noqa: SLF001
                assert node is not None  # type: ignore[comparison-overlap]
                assert error._location() != (0, 0)  # noqa: SLF001

    return factory


@pytest.fixture(scope='session')
def assert_error_location() -> AssertLocation:
    """Helper function to assert visitor violation location is expected."""

    def factory(
        visitor: BaseVisitor,
        expected: tuple[int, int],
    ) -> None:
        assert len(visitor.violations) == 1
        violation = visitor.violations[0]
        assert violation._location() == expected  # noqa: SLF001

    return factory
