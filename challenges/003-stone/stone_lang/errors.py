from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Token:
    kind: str
    lexeme: str
    literal: object
    line: int
    column: int


class StoneError(Exception):
    """Base class for user-facing Stone errors."""


class StoneSyntaxError(StoneError):
    def __init__(self, message: str, line: int, column: int) -> None:
        super().__init__(f"line {line}, column {column}: {message}")
        self.line = line
        self.column = column


class StoneRuntimeError(StoneError):
    def __init__(self, message: str, token: Token) -> None:
        super().__init__(f"line {token.line}, column {token.column}: {message}")
        self.token = token
