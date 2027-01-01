import ast
from typing import Final

from wemake_python_styleguide.logic.source import node_to_string

_MODEL_NAMES: Final = (
    'Model',
    'models.Model',
    'django.db.models.Model',
    'django.db.models.base.Model',
)

# NOTE: Keep auth bases separate so rules can target user models specifically.
_AUTH_MODEL_NAMES: Final = (
    'AbstractUser',
    'models.AbstractUser',
    'django.contrib.auth.models.AbstractUser',
    'AbstractBaseUser',
    'models.AbstractBaseUser',
    'django.contrib.auth.models.AbstractBaseUser',
    'django.contrib.auth.base_user.AbstractBaseUser',
)

# TODO: Let users extend or replace the default model base names via Flake8
# CLI options or configuration to support project-specific model bases.
_MODEL_BASE_NAMES: Final = (
    *_MODEL_NAMES,
    *_AUTH_MODEL_NAMES,
)


def has_model_base(defn: ast.ClassDef) -> bool:
    """Tells whether a class has a known Django model as a direct base."""
    return any(node_to_string(base) in _MODEL_BASE_NAMES for base in defn.bases)


def get_model_meta(defn: ast.ClassDef) -> ast.ClassDef | None:
    """Find the model's own Meta declaration."""
    # NOTE: Only direct children configure this model, so avoid ast.walk().
    for child in defn.body:
        if isinstance(child, ast.ClassDef) and child.name == 'Meta':
            return child
    return None
