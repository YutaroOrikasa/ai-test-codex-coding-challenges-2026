from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from .ast_nodes import (
    Assign,
    Binary,
    BlockStmt,
    Call,
    Expr,
    ExpressionStmt,
    FunctionStmt,
    IfStmt,
    LetStmt,
    Literal,
    Logical,
    ReturnStmt,
    Stmt,
    Unary,
    Variable,
    WhileStmt,
)
from .errors import StoneRuntimeError, Token


class Environment:
    def __init__(self, enclosing: Environment | None = None) -> None:
        self.values: dict[str, object] = {}
        self.enclosing = enclosing

    def define(self, name: str, value: object) -> None:
        self.values[name] = value

    def get(self, name: str, token: Token) -> object:
        if name in self.values:
            return self.values[name]
        if self.enclosing is not None:
            return self.enclosing.get(name, token)
        raise StoneRuntimeError(f"undefined variable '{name}'", token)

    def assign(self, name: str, value: object, token: Token) -> None:
        if name in self.values:
            self.values[name] = value
            return
        if self.enclosing is not None:
            self.enclosing.assign(name, value, token)
            return
        raise StoneRuntimeError(f"undefined variable '{name}'", token)


@dataclass
class StoneFunction:
    declaration: FunctionStmt
    closure: Environment

    def call(self, interpreter: Interpreter, arguments: list[object]) -> object:
        environment = Environment(self.closure)
        for parameter, argument in zip(self.declaration.parameters, arguments):
            environment.define(parameter.lexeme, argument)
        try:
            interpreter._execute_block(self.declaration.body.statements, environment)
        except _ReturnSignal as returned:
            return returned.value
        return None

    def arity(self) -> int:
        return len(self.declaration.parameters)


@dataclass
class NativeFunction:
    name: str
    argument_count: int
    implementation: Callable[[list[object]], object]

    def call(self, interpreter: Interpreter, arguments: list[object]) -> object:
        del interpreter
        return self.implementation(arguments)

    def arity(self) -> int:
        return self.argument_count


@dataclass
class _ReturnSignal(Exception):
    value: object
    keyword: Token


class Interpreter:
    def __init__(self, output: Callable[[str], None] = print) -> None:
        self.globals = Environment()
        self.environment = self.globals
        self.globals.define("print", NativeFunction("print", 1, self._print))
        self.output = output

    def interpret(self, statements: list[Stmt]) -> None:
        try:
            for statement in statements:
                self._execute(statement)
        except _ReturnSignal as returned:
            raise StoneRuntimeError(
                "cannot return from top-level code", returned.keyword
            ) from None

    def _execute(self, statement: Stmt) -> None:
        if isinstance(statement, ExpressionStmt):
            self._evaluate(statement.expression)
        elif isinstance(statement, LetStmt):
            value = self._evaluate(statement.initializer)
            self.environment.define(statement.name.lexeme, value)
        elif isinstance(statement, BlockStmt):
            self._execute_block(statement.statements, Environment(self.environment))
        elif isinstance(statement, IfStmt):
            if self._is_truthy(self._evaluate(statement.condition)):
                self._execute(statement.then_branch)
            elif statement.else_branch is not None:
                self._execute(statement.else_branch)
        elif isinstance(statement, WhileStmt):
            while self._is_truthy(self._evaluate(statement.condition)):
                self._execute(statement.body)
        elif isinstance(statement, FunctionStmt):
            self.environment.define(
                statement.name.lexeme, StoneFunction(statement, self.environment)
            )
        elif isinstance(statement, ReturnStmt):
            value = None if statement.value is None else self._evaluate(statement.value)
            raise _ReturnSignal(value, statement.keyword)
        else:
            raise AssertionError(f"unhandled statement: {type(statement).__name__}")

    def _execute_block(self, statements: list[Stmt], environment: Environment) -> None:
        previous = self.environment
        try:
            self.environment = environment
            for statement in statements:
                self._execute(statement)
        finally:
            self.environment = previous

    def _evaluate(self, expression: Expr) -> object:
        if isinstance(expression, Literal):
            return expression.value
        if isinstance(expression, Variable):
            return self.environment.get(expression.name, expression.token)
        if isinstance(expression, Assign):
            value = self._evaluate(expression.value)
            self.environment.assign(expression.name, value, expression.token)
            return value
        if isinstance(expression, Unary):
            right = self._evaluate(expression.right)
            if expression.operator.kind == "MINUS":
                return -self._require_number(right, expression.operator)
            if expression.operator.kind in ("BANG", "NOT"):
                return not self._is_truthy(right)
        if isinstance(expression, Logical):
            left = self._evaluate(expression.left)
            if expression.operator.kind == "OR":
                return left if self._is_truthy(left) else self._evaluate(expression.right)
            return self._evaluate(expression.right) if self._is_truthy(left) else left
        if isinstance(expression, Binary):
            left = self._evaluate(expression.left)
            right = self._evaluate(expression.right)
            return self._evaluate_binary(expression.operator, left, right)
        if isinstance(expression, Call):
            callee = self._evaluate(expression.callee)
            arguments = [self._evaluate(argument) for argument in expression.arguments]
            if not isinstance(callee, (StoneFunction, NativeFunction)):
                raise StoneRuntimeError("can only call functions", expression.closing_paren)
            if len(arguments) != callee.arity():
                raise StoneRuntimeError(
                    f"expected {callee.arity()} arguments but got {len(arguments)}",
                    expression.closing_paren,
                )
            return callee.call(self, arguments)
        raise AssertionError(f"unhandled expression: {type(expression).__name__}")

    def _evaluate_binary(self, operator: Token, left: object, right: object) -> object:
        kind = operator.kind
        if kind == "PLUS" and isinstance(left, str) and isinstance(right, str):
            return left + right
        if kind in ("PLUS", "MINUS", "STAR", "SLASH", "PERCENT"):
            left_number = self._require_number(left, operator)
            right_number = self._require_number(right, operator)
            if kind == "PLUS":
                return left_number + right_number
            if kind == "MINUS":
                return left_number - right_number
            if kind == "STAR":
                return left_number * right_number
            if right_number == 0:
                raise StoneRuntimeError("division by zero", operator)
            if kind == "SLASH":
                return left_number / right_number
            return left_number % right_number
        if kind in ("GREATER", "GREATER_EQUAL", "LESS", "LESS_EQUAL"):
            left_number = self._require_number(left, operator)
            right_number = self._require_number(right, operator)
            if kind == "GREATER":
                return left_number > right_number
            if kind == "GREATER_EQUAL":
                return left_number >= right_number
            if kind == "LESS":
                return left_number < right_number
            return left_number <= right_number
        if kind == "EQUAL_EQUAL":
            return type(left) is type(right) and left == right
        if kind == "BANG_EQUAL":
            return not (type(left) is type(right) and left == right)
        raise StoneRuntimeError(f"unsupported operator '{operator.lexeme}'", operator)

    @staticmethod
    def _require_number(value: object, token: Token) -> int | float:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise StoneRuntimeError("operand must be a number", token)
        return value

    @staticmethod
    def _is_truthy(value: object) -> bool:
        if value is None or value is False:
            return False
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return value != 0
        if isinstance(value, str):
            return value != ""
        return True

    def _print(self, arguments: list[object]) -> object:
        self.output(self._stringify(arguments[0]))
        return None

    @staticmethod
    def _stringify(value: object) -> str:
        if value is True:
            return "true"
        if value is False:
            return "false"
        if value is None:
            return "null"
        if isinstance(value, float) and value.is_integer():
            return str(int(value))
        return str(value)
