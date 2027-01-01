import ast
import tokenize
import traceback
from collections.abc import Iterator, Sequence
from typing import ClassVar, final

from wemake_python_styleguide.checker import Checker as WPSChecker
from wemake_python_styleguide.checker import VisitorClass
from wemake_python_styleguide.transformations.ast_tree import transform
from wemake_python_styleguide.types import CheckResult

from django_strict import constants
from django_strict import version as pkg_version
from django_strict.presets import models, signals
from django_strict.violations import system


@final
class Checker:
    """Run Django visitors for a single Python module."""

    name: ClassVar[str] = pkg_version.pkg_name
    """Package name used by the checker."""

    version: ClassVar[str] = pkg_version.pkg_version
    """Package version from the installed distribution."""

    _visitors: ClassVar[Sequence[VisitorClass]] = (
        *models.PRESET,
        *signals.PRESET,
    )

    def __init__(
        self,
        tree: ast.AST,
        file_tokens: Sequence[tokenize.TokenInfo],
        filename: str = constants.STDIN,
    ) -> None:
        """
        Creates new checker instance.

        These parameter names should not be changed.
        ``flake8`` has special API that passes concrete parameters to
        the plugins that ask for them.

        ``flake8`` also decides how to execute this plugin
        based on its parameters. This one is executed once per module.

        Arguments:
            tree: ``ast`` tree parsed by ``flake8``.
            file_tokens: ``tokenize.tokenize`` parsed file tokens.
            filename: module file name, might be empty if piping is used.

        """
        self.tree = transform(tree)
        self.file_tokens = file_tokens
        self.filename = filename
        # NOTE: WPS visitors require options even for rules without settings.
        # Drop this dependency when WPS visitors accept custom options.
        self.options = WPSChecker.options

    # NOTE: WPS marks Checker as final, so we mirror its run loop here
    # to run our own presets and report visitor failures as DSG000.
    def run(self) -> Iterator[CheckResult]:
        """
        Runs the checker.

        This method is used by ``flake8`` API.
        It is executed after all configuration is parsed.

        Yields:
            Violations that were found by the passed visitors.

        """
        for visitor_class in self._visitors:
            visitor = visitor_class.from_checker(self)

            try:
                visitor.run()
            except Exception:
                print(traceback.format_exc())  # noqa: WPS421
                visitor.add_violation(system.InternalErrorViolation())

            yield from (
                (*error.node_items(), type(self))
                for error in visitor.violations
            )
