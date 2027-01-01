"""
Define public and shared constants for django-styleguide rules.

Add a value here when it should be public or when several modules
use it. Keep private constants used by only one module in that module.

Document every constant here with a docstring immediately after its
definition so Sphinx can include it in the API reference.

See also:
    https://www.sphinx-doc.org/en/master/usage/extensions/autodoc.html#doc-comments-and-docstrings
"""

from typing import Final

VIOLATION_PREFIX: Final = 'DSG'
"""Prefix for all django-styleguide violation codes."""

STDIN: Final = 'stdin'
"""Used as a default filename, when it is not passed by flake8."""

MODEL_LIFECYCLE_METHODS: Final = frozenset((
    'save',
    'asave',
    'delete',
    'adelete',
    'from_db',
    'refresh_from_db',
    'arefresh_from_db',
    'clean',
    'clean_fields',
    'full_clean',
    'validate_unique',
    'validate_constraints',
))
"""Django model lifecycle methods that must not be overridden."""

MODEL_META_ORDERING_OPTION: Final = 'ordering'
"""Name of the model ``Meta`` option that sets default ordering."""

MODEL_TUPLE_META_OPTIONS: Final = frozenset((
    'indexes',
    'constraints',
    MODEL_META_ORDERING_OPTION,
))
"""Model ``Meta`` options that require tuples instead of lists."""

MODEL_MANY_TO_MANY_FIELD: Final = 'ManyToManyField'
"""Name of Django's many-to-many relationship field."""

MODEL_RELATIONSHIP_FIELDS: Final = frozenset((
    'ForeignKey',
    'OneToOneField',
    MODEL_MANY_TO_MANY_FIELD,
))
"""Django fields that reference another model."""

MODEL_GENERIC_RELATIONSHIP_FIELDS: Final = frozenset((
    'GenericForeignKey',
    'GenericRelation',
))
"""Fields that declare generic relationships through Django's contenttypes."""
