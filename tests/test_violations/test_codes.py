from django_styleguide.violations.base import BaseViolation


def test_all_unique_violation_codes(
    all_violations: list[type[BaseViolation]],
) -> None:
    """Ensures that all violations have unique violation codes."""
    codes = [int(violation.code) for violation in all_violations]
    assert len(set(codes)) == len(all_violations)
