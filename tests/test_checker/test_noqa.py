"""
Integration tests definition.

These are integration tests for several things:

1. that violation is active and enabled
2. that violation is raised for the bad code
3. that line number where violation is raised is correct
4. that `noqa` works

"""

import re
import subprocess
from collections import Counter
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Final

import pytest
from wemake_python_styleguide.compat.constants import make_immutable

from django_strict.violations.base import BaseViolation

ERROR_PATTERN = re.compile(r'(DSG\d{3})')
IGNORED_VIOLATIONS: Final[tuple[str, ...]] = ()
SHOULD_BE_RAISED = make_immutable(
    {
        'DSG000': 0,  # Internal checker error.
        'DSG101': 1,
        'DSG102': 1,
        'DSG103': 1,
        'DSG104': 1,
        'DSG105': 1,
        'DSG106': 1,
        'DSG201': 2,
        'DSG202': 2,
        'DSG203': 1,
        'DSG205': 1,
        'DSG206': 1,
        'DSG301': 1,
    },
)


def _assert_errors_count_in_output(
    output: str,
    errors: Mapping[str, int],
    all_violations: list[type[BaseViolation]],
    *,
    check_all_violations: bool = True,
) -> None:
    found_errors = Counter(
        (match.group(0) for match in ERROR_PATTERN.finditer(output)),
    )

    if check_all_violations:  # pragma: no cover
        for violation in all_violations:
            key = f'DSG{str(violation.code).zfill(3)}'  # noqa: WPS237
            assert key in errors, 'Unlisted #noqa violation'

    for found_error, found_count in found_errors.items():
        assert found_error in errors, 'Violation without a #noqa count'
        assert found_count == errors.get(found_error), found_error

    assert set(found_errors.keys()) == set(
        filter(lambda key: errors[key] != 0, errors),  # expected
    )


def test_codes(all_violations: list[type[BaseViolation]]) -> None:
    """Ensures that all violations are listed."""
    assert len(SHOULD_BE_RAISED) == len(all_violations)


ALWAYS: Final = True  # just for beautiful condition def


@pytest.mark.parametrize(
    ('filename', 'violations', 'run_condition'),
    [
        ('noqa.py', SHOULD_BE_RAISED, ALWAYS),
    ],
)
def test_noqa_fixture_disabled(
    absolute_path: Callable[..., Path],
    all_violations: list[type[BaseViolation]],
    filename: str,
    violations: Mapping[str, int],
    run_condition: bool,  # noqa: FBT001
) -> None:
    """End-to-End test to check that all violations are present."""
    if not run_condition:  # pragma: no cover
        return
    process = subprocess.Popen(
        [
            'flake8',
            '--ignore',
            ','.join(IGNORED_VIOLATIONS),
            '--disable-noqa',
            '--isolated',
            '--select',
            'DSG',
            absolute_path('fixtures', 'noqa', filename),
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        universal_newlines=True,
        encoding='utf8',
    )
    stdout, stderr = process.communicate()

    assert stdout
    assert not stderr.count('DSG')
    _assert_errors_count_in_output(
        stdout,
        violations,
        all_violations,
        check_all_violations=filename == 'noqa.py',
    )


@pytest.mark.parametrize(
    ('filename', 'run_condition'),
    [('noqa.py', ALWAYS)],
)
def test_noqa_fixture(
    absolute_path: Callable[..., Path],
    filename: str,
    run_condition: bool,  # noqa: FBT001
) -> None:
    """End-to-End test to check that `noqa` works."""
    if not run_condition:  # pragma: no cover
        return
    process = subprocess.Popen(
        [
            'flake8',
            '--ignore',
            ','.join(IGNORED_VIOLATIONS),
            '--isolated',
            '--select',
            'DSG, E999',
            absolute_path('fixtures', 'noqa', filename),
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        universal_newlines=True,
        encoding='utf8',
    )
    stdout, stderr = process.communicate()

    assert not stdout
    assert not stderr.count('DSG')


@pytest.mark.parametrize(
    ('filename', 'ignored_violations', 'run_condition'),
    [
        ('noqa.py', IGNORED_VIOLATIONS, ALWAYS),
    ],
)
def test_noqa_fixture_without_ignore(
    absolute_path: Callable[..., Path],
    filename: str,
    ignored_violations: tuple[str, ...],
    run_condition: bool,  # noqa: FBT001
) -> None:
    """End-to-End test to check that `noqa` works without ignores."""
    if not run_condition:  # pragma: no cover
        return
    process = subprocess.Popen(
        [
            'flake8',
            '--isolated',
            '--select',
            'DSG, E999',
            absolute_path('fixtures', 'noqa', filename),
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        universal_newlines=True,
        encoding='utf8',
    )
    stdout, _ = process.communicate()

    for violation in ignored_violations:
        assert stdout.count(violation) > 0
