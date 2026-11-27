from __future__ import annotations

from typing import TYPE_CHECKING

from ..ast_nodes import Binary
from .registry import ReviserRegistry

if TYPE_CHECKING:
    from ..interpreter import Interpreter


def install(registry: ReviserRegistry) -> None:
    """Refine '+' with string concatenation, then delegate other cases."""

    def apply_string_addition(
        node: Binary,
        super_method,
        interpreter: Interpreter,
        left: object,
        right: object,
    ) -> object:
        if node.operator.kind == "PLUS" and isinstance(left, str) and isinstance(right, str):
            return left + right
        return super_method(interpreter, left, right)

    registry.revise_method(Binary, "apply", apply_string_addition)
