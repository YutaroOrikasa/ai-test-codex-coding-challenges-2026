from __future__ import annotations

from typing import TYPE_CHECKING

from ..ast_nodes import Call, FunctionStmt, ReturnStmt
from ..errors import StoneRuntimeError
from .registry import ReviserRegistry

if TYPE_CHECKING:
    from ..interpreter import Interpreter


def install(registry: ReviserRegistry) -> None:
    """Add function declarations, calls, closures and return statements."""

    def eval_call(node: Call, interpreter: Interpreter) -> object:
        callee = node.callee.eval(interpreter)
        arguments = [argument.eval(interpreter) for argument in node.arguments]
        from ..interpreter import NativeFunction, StoneFunction

        if not isinstance(callee, (StoneFunction, NativeFunction)):
            raise StoneRuntimeError("can only call functions", node.closing_paren)
        if len(arguments) != callee.arity():
            raise StoneRuntimeError(
                f"expected {callee.arity()} arguments but got {len(arguments)}",
                node.closing_paren,
            )
        return callee.call(interpreter, arguments)

    def execute_function(node: FunctionStmt, interpreter: Interpreter) -> None:
        from ..interpreter import StoneFunction

        node._arity = len(node.parameters)
        interpreter.environment.define(
            node.name.lexeme, StoneFunction(node, interpreter.environment)
        )

    def execute_return(node: ReturnStmt, interpreter: Interpreter) -> None:
        from ..interpreter import ReturnSignal

        value = None if node.value is None else node.value.eval(interpreter)
        raise ReturnSignal(value, node.keyword)

    registry.add_field(FunctionStmt, "_arity", None)
    registry.add_method(Call, "eval", eval_call)
    registry.add_method(FunctionStmt, "execute", execute_function)
    registry.add_method(ReturnStmt, "execute", execute_return)
