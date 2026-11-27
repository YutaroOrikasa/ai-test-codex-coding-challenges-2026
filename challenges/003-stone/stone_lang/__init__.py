from __future__ import annotations

from .errors import StoneError, StoneRuntimeError, StoneSyntaxError
from .interpreter import Interpreter
from .lexer import Lexer
from .parser import Parser
from .revisers import install_all as _install_revisers

_install_revisers()


def run(source: str, output=print) -> None:
    tokens = Lexer(source).scan_tokens()
    statements = Parser(tokens).parse()
    Interpreter(output=output).interpret(statements)


__all__ = [
    "Interpreter",
    "Lexer",
    "Parser",
    "StoneError",
    "StoneRuntimeError",
    "StoneSyntaxError",
    "run",
]
