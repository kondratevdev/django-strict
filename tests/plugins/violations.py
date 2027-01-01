import inspect
from operator import attrgetter, itemgetter
from types import ModuleType
from typing import Final

import pytest

from django_strict.violations import models, relationships, signals, system
from django_strict.violations.base import (
    ASTViolation,
    BaseViolation,
    MaybeASTViolation,
    SimpleViolation,
    TokenizeViolation,
)

VIOLATIONS_MODULES = (
    system,
    models,
    relationships,
    signals,
)

ModuleViolations = dict[ModuleType, list[type[BaseViolation]]]
ViolationCodes = dict[ModuleType, dict[int, type[BaseViolation]]]

_SESSION_SCOPE: Final = 'session'


def _is_violation_class(cls: object) -> bool:  # noqa: WPS117
    base_classes = {
        ASTViolation,
        BaseViolation,
        SimpleViolation,
        TokenizeViolation,
        MaybeASTViolation,
    }
    if not inspect.isclass(cls):
        return False

    return issubclass(cls, BaseViolation) and cls not in base_classes


def _load_all_violation_classes() -> ModuleViolations:
    classes = {}
    for module in VIOLATIONS_MODULES:
        classes_names_list = inspect.getmembers(module, _is_violation_class)
        only_classes = map(itemgetter(1), classes_names_list)
        classes.update(
            {
                module: sorted(only_classes, key=attrgetter('code')),
            },
        )
    return classes


@pytest.fixture(scope=_SESSION_SCOPE)
def all_violations() -> list[type[BaseViolation]]:
    """Loads all violations from the package and creates a flat list."""
    classes = _load_all_violation_classes()
    all_errors_container = []
    for module_classes in classes.values():
        all_errors_container.extend(module_classes)
    return all_errors_container


@pytest.fixture(scope=_SESSION_SCOPE)
def all_module_violations() -> ModuleViolations:
    """Loads all violations from the package."""
    return _load_all_violation_classes()


@pytest.fixture(scope=_SESSION_SCOPE)
def all_violation_codes(
    all_module_violations: ModuleViolations,
) -> ViolationCodes:
    """Loads all codes and their violation classes from the package."""
    return {
        module: {
            violation.code: violation
            for violation in all_module_violations[module]
        }
        for module in all_module_violations
    }
