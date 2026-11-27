from __future__ import annotations

from typing import TYPE_CHECKING

from ..ast_nodes import Assign, LetStmt, Variable
from .registry import ReviserRegistry

if TYPE_CHECKING:
    from ..interpreter import Interpreter


def install(registry: ReviserRegistry) -> None:
    """Add variable lookup, assignment and declaration to the basic evaluator."""

    def eval_variable(node: Variable, interpreter: Interpreter) -> object:
        return interpreter.environment.get(node.name, node.token)

    def eval_assign(node: Assign, interpreter: Interpreter) -> object:
        value = node.value.eval(interpreter)
        interpreter.environment.assign(node.name, value, node.token)
        return value

    def execute_let(node: LetStmt, interpreter: Interpreter) -> None:
        interpreter.environment.define(
            node.name.lexeme, node.initializer.eval(interpreter)
        )

    registry.add_method(Variable, "eval", eval_variable)
    registry.add_method(Assign, "eval", eval_assign)
    registry.add_method(LetStmt, "execute", execute_let)
