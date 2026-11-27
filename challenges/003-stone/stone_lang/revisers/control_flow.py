from __future__ import annotations

from typing import TYPE_CHECKING

from ..ast_nodes import BlockStmt, IfStmt, Logical, WhileStmt
from .registry import ReviserRegistry

if TYPE_CHECKING:
    from ..interpreter import Interpreter


def install(registry: ReviserRegistry) -> None:
    """Add short-circuit logic, lexical blocks, branches and loops."""

    def eval_logical(node: Logical, interpreter: Interpreter) -> object:
        left = node.left.eval(interpreter)
        if node.operator.kind == "OR":
            return left if interpreter.is_truthy(left) else node.right.eval(interpreter)
        return node.right.eval(interpreter) if interpreter.is_truthy(left) else left

    def execute_block(node: BlockStmt, interpreter: Interpreter) -> None:
        from ..interpreter import Environment

        interpreter.execute_block(node.statements, Environment(interpreter.environment))

    def execute_if(node: IfStmt, interpreter: Interpreter) -> None:
        if interpreter.is_truthy(node.condition.eval(interpreter)):
            node.then_branch.execute(interpreter)
        elif node.else_branch is not None:
            node.else_branch.execute(interpreter)

    def execute_while(node: WhileStmt, interpreter: Interpreter) -> None:
        while interpreter.is_truthy(node.condition.eval(interpreter)):
            node.body.execute(interpreter)

    registry.add_method(Logical, "eval", eval_logical)
    registry.add_method(BlockStmt, "execute", execute_block)
    registry.add_method(IfStmt, "execute", execute_if)
    registry.add_method(WhileStmt, "execute", execute_while)
