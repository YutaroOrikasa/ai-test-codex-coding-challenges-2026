from __future__ import annotations

from . import control_flow, core, functions, strings, variables
from .registry import ReviserRegistry

_registry = ReviserRegistry()


def install_all() -> None:
    # This is the explicit analogue of GluonJ's requires/precedence chain.
    _registry.apply("core", (), core.install)
    _registry.apply("variables", ("core",), variables.install)
    _registry.apply("control_flow", ("variables",), control_flow.install)
    _registry.apply("strings", ("core",), strings.install)
    _registry.apply("functions", ("control_flow", "strings"), functions.install)


__all__ = ["install_all"]
