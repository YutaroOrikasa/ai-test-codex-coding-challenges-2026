from __future__ import annotations

from typing import TYPE_CHECKING

from ..ast_nodes import Binary, ExpressionStmt, Literal, Unary
from ..errors import StoneRuntimeError
from .registry import ReviserRegistry

if TYPE_CHECKING:
    from ..interpreter import Interpreter


def install(registry: ReviserRegistry) -> None:
    """First feature layer: literals, unary/binary expressions and expression statements."""

    def eval_literal(node: Literal, interpreter: Interpreter) -> object:
        del interpreter
        return node.value

    def eval_unary(node: Unary, interpreter: Interpreter) -> object:
        value = node.right.eval(interpreter)
        if node.operator.kind == "MINUS":
            return -interpreter.require_number(value, node.operator)
        if node.operator.kind in ("BANG", "NOT"):
            return not interpreter.is_truthy(value)
        raise StoneRuntimeError(f"unsupported unary operator {node.operator.lexeme!r}", node.operator)

    def eval_binary(node: Binary, interpreter: Interpreter) -> object:
        left = node.left.eval(interpreter)
        right = node.right.eval(interpreter)
        return node.apply(interpreter, left, right)

    def apply_binary(
        node: Binary, interpreter: Interpreter, left: object, right: object
    ) -> object:
        return interpreter.apply_binary_base(left, right, node.operator)

    def execute_expression(node: ExpressionStmt, interpreter: Interpreter) -> None:
        node.expression.eval(interpreter)

    registry.add_method(Literal, "eval", eval_literal)
    registry.add_method(Unary, "eval", eval_unary)
    registry.add_method(Binary, "eval", eval_binary)
    registry.add_method(Binary, "apply", apply_binary)
    registry.add_method(ExpressionStmt, "execute", execute_expression)
