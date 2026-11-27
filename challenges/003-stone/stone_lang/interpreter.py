from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from .ast_nodes import FunctionStmt, Stmt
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
class ReturnSignal(Exception):
    value: object
    keyword: Token


@dataclass
class StoneFunction:
    declaration: FunctionStmt
    closure: Environment

    def call(self, interpreter: Interpreter, arguments: list[object]) -> object:
        environment = Environment(self.closure)
        for parameter, argument in zip(self.declaration.parameters, arguments):
            environment.define(parameter.lexeme, argument)
        try:
            interpreter.execute_block(self.declaration.body.statements, environment)
        except ReturnSignal as returned:
            return returned.value
        return None

    def arity(self) -> int:
        cached_arity = getattr(self.declaration, "_arity", None)
        return len(self.declaration.parameters) if cached_arity is None else cached_arity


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


class Interpreter:
    def __init__(self, output: Callable[[str], None] = print) -> None:
        self.globals = Environment()
        self.environment = self.globals
        self.output = output
        self.globals.define("print", NativeFunction("print", 1, self._print))

    def interpret(self, statements: list[Stmt]) -> None:
        try:
            for statement in statements:
                statement.execute(self)
        except ReturnSignal as returned:
            raise StoneRuntimeError(
                "cannot return from top-level code", returned.keyword
            ) from None

    def execute_block(self, statements: list[Stmt], environment: Environment) -> None:
        previous = self.environment
        try:
            self.environment = environment
            for statement in statements:
                statement.execute(self)
        finally:
            self.environment = previous

    def apply_binary_base(
        self, left: object, right: object, operator: Token
    ) -> object:
        kind = operator.kind
        if kind in ("PLUS", "MINUS", "STAR", "SLASH", "PERCENT"):
            left_number = self.require_number(left, operator)
            right_number = self.require_number(right, operator)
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
            left_number = self.require_number(left, operator)
            right_number = self.require_number(right, operator)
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
    def require_number(value: object, token: Token) -> int | float:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise StoneRuntimeError("operand must be a number", token)
        return value

    @staticmethod
    def is_truthy(value: object) -> bool:
        if value is None or value is False:
            return False
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return value != 0
        if isinstance(value, str):
            return value != ""
        return True

    def _print(self, arguments: list[object]) -> object:
        self.output(self.stringify(arguments[0]))
        return None

    @staticmethod
    def stringify(value: object) -> str:
        if value is True:
            return "true"
        if value is False:
            return "false"
        if value is None:
            return "null"
        if isinstance(value, float) and value.is_integer():
            return str(int(value))
        return str(value)
