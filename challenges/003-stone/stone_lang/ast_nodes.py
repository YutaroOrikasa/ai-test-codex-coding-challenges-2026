from __future__ import annotations

from dataclasses import dataclass

from .errors import Token


class Expr:
    pass


@dataclass
class Literal(Expr):
    value: object
    token: Token


@dataclass
class Variable(Expr):
    name: str
    token: Token


@dataclass
class Assign(Expr):
    name: str
    value: Expr
    token: Token


@dataclass
class Unary(Expr):
    operator: Token
    right: Expr


@dataclass
class Binary(Expr):
    left: Expr
    operator: Token
    right: Expr


@dataclass
class Logical(Expr):
    left: Expr
    operator: Token
    right: Expr


@dataclass
class Call(Expr):
    callee: Expr
    closing_paren: Token
    arguments: list[Expr]


class Stmt:
    pass


@dataclass
class ExpressionStmt(Stmt):
    expression: Expr


@dataclass
class LetStmt(Stmt):
    name: Token
    initializer: Expr


@dataclass
class BlockStmt(Stmt):
    statements: list[Stmt]


@dataclass
class IfStmt(Stmt):
    condition: Expr
    then_branch: Stmt
    else_branch: Stmt | None
    token: Token


@dataclass
class WhileStmt(Stmt):
    condition: Expr
    body: Stmt
    token: Token


@dataclass
class FunctionStmt(Stmt):
    name: Token
    parameters: list[Token]
    body: BlockStmt


@dataclass
class ReturnStmt(Stmt):
    keyword: Token
    value: Expr | None
