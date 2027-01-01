import pathlib
from collections import namedtuple
from collections.abc import Callable
from typing import Any

import pytest
from wemake_python_styleguide.options.config import Configuration

pytest_plugins = [
    'tests.plugins.violations',
    'tests.plugins.compile_code',
    'tests.plugins.ast_tree',
]


@pytest.fixture(scope='session')
def absolute_path() -> Callable[..., pathlib.Path]:
    """Fixture to create full path relative to `conftest.py` inside tests."""

    def factory(*files: str) -> pathlib.Path:
        dirname = pathlib.Path(__file__).parent
        return dirname.joinpath(*files)

    return factory


@pytest.fixture(scope='session')
def options() -> Callable[..., Any]:
    """Returns the options builder."""
    default_values = {
        option.long_option_name[2:].replace('-', '_'): option.default
        for option in Configuration._options  # noqa: SLF001
    }

    Options = namedtuple('options', default_values.keys())  # type: ignore[misc]

    def factory(**kwargs: Any) -> Any:
        final_options = default_values.copy()
        final_options.update(kwargs)
        return Options(**final_options)

    return factory


@pytest.fixture(scope='session')
def default_options(options: Callable[..., Any]) -> Any:
    """Returns the default options."""
    return options()
