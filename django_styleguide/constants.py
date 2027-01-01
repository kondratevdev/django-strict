"""
Define public and shared constants for django-styleguide rules.

Keep public constants and values shared across modules here. Document each
constant with a docstring immediately after its definition so Sphinx can
include it in the API reference.

Private constants used by a single module can stay in that module.
"""

from typing import Final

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

META_ORDERING_OPTION: Final = 'ordering'
"""Name of the model ``Meta`` option that sets default ordering."""

TUPLE_META_OPTIONS: Final = frozenset((
    'indexes',
    'constraints',
    META_ORDERING_OPTION,
))
"""Model ``Meta`` options that require tuples instead of lists."""

RELATIONSHIP_FIELDS: Final = frozenset((
    'ForeignKey',
    'OneToOneField',
    'ManyToManyField',
))
"""Django fields that reference another model."""

GENERIC_RELATIONSHIP_FIELDS: Final = frozenset((
    'GenericForeignKey',
    'GenericRelation',
))
"""Fields that declare generic relationships through Django's contenttypes."""
