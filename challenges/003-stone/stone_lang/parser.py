from __future__ import annotations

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
from .errors import StoneSyntaxError, Token


class Parser:
    def __init__(self, tokens: list[Token]) -> None:
        self.tokens = tokens
        self.current = 0

    def parse(self) -> list[Stmt]:
        statements: list[Stmt] = []
        while not self._at_end():
            statements.append(self._declaration())
        return statements

    def _declaration(self) -> Stmt:
        if self._match("LET"):
            return self._let_declaration()
        if self._match("DEF"):
            return self._function_declaration()
        return self._statement()

    def _let_declaration(self) -> LetStmt:
        name = self._consume("IDENTIFIER", "expected a variable name after 'let'")
        self._consume("EQUAL", "expected '=' after variable name")
        initializer = self._expression()
        self._consume("SEMICOLON", "expected ';' after variable declaration")
        return LetStmt(name, initializer)

    def _function_declaration(self) -> FunctionStmt:
        name = self._consume("IDENTIFIER", "expected a function name after 'def'")
        self._consume("LEFT_PAREN", "expected '(' after function name")
        parameters: list[Token] = []
        if not self._check("RIGHT_PAREN"):
            while True:
                if len(parameters) >= 255:
                    self._error(self._peek(), "a function cannot have more than 255 parameters")
                parameters.append(self._consume("IDENTIFIER", "expected a parameter name"))
                if not self._match("COMMA"):
                    break
        self._consume("RIGHT_PAREN", "expected ')' after parameters")
        body = self._block()
        return FunctionStmt(name, parameters, body)

    def _statement(self) -> Stmt:
        if self._match("IF"):
            return self._if_statement(self._previous())
        if self._match("WHILE"):
            return self._while_statement(self._previous())
        if self._match("RETURN"):
            return self._return_statement(self._previous())
        if self._match("LEFT_BRACE"):
            return self._block_after_open()
        return self._expression_statement()

    def _if_statement(self, token: Token) -> IfStmt:
        self._consume("LEFT_PAREN", "expected '(' after 'if'")
        condition = self._expression()
        self._consume("RIGHT_PAREN", "expected ')' after condition")
        then_branch = self._statement()
        else_branch = self._statement() if self._match("ELSE") else None
        return IfStmt(condition, then_branch, else_branch, token)

    def _while_statement(self, token: Token) -> WhileStmt:
        self._consume("LEFT_PAREN", "expected '(' after 'while'")
        condition = self._expression()
        self._consume("RIGHT_PAREN", "expected ')' after condition")
        body = self._statement()
        return WhileStmt(condition, body, token)

    def _return_statement(self, keyword: Token) -> ReturnStmt:
        value = None if self._check("SEMICOLON") else self._expression()
        self._consume("SEMICOLON", "expected ';' after return value")
        return ReturnStmt(keyword, value)

    def _block(self) -> BlockStmt:
        self._consume("LEFT_BRACE", "expected '{' before function body")
        return self._block_after_open()

    def _block_after_open(self) -> BlockStmt:
        statements: list[Stmt] = []
        while not self._check("RIGHT_BRACE") and not self._at_end():
            statements.append(self._declaration())
        self._consume("RIGHT_BRACE", "expected '}' after block")
        return BlockStmt(statements)

    def _expression_statement(self) -> ExpressionStmt:
        expression = self._expression()
        self._consume("SEMICOLON", "expected ';' after expression")
        return ExpressionStmt(expression)

    def _expression(self) -> Expr:
        return self._assignment()

    def _assignment(self) -> Expr:
        expression = self._or()
        if self._match("EQUAL"):
            equals = self._previous()
            value = self._assignment()
            if isinstance(expression, Variable):
                return Assign(expression.name, value, equals)
            self._error(equals, "invalid assignment target")
        return expression

    def _or(self) -> Expr:
        expression = self._and()
        while self._match("OR"):
            operator = self._previous()
            expression = Logical(expression, operator, self._and())
        return expression

    def _and(self) -> Expr:
        expression = self._equality()
        while self._match("AND"):
            operator = self._previous()
            expression = Logical(expression, operator, self._equality())
        return expression

    def _equality(self) -> Expr:
        expression = self._comparison()
        while self._match("BANG_EQUAL", "EQUAL_EQUAL"):
            operator = self._previous()
            expression = Binary(expression, operator, self._comparison())
        return expression

    def _comparison(self) -> Expr:
        expression = self._term()
        while self._match("GREATER", "GREATER_EQUAL", "LESS", "LESS_EQUAL"):
            operator = self._previous()
            expression = Binary(expression, operator, self._term())
        return expression

    def _term(self) -> Expr:
        expression = self._factor()
        while self._match("MINUS", "PLUS"):
            operator = self._previous()
            expression = Binary(expression, operator, self._factor())
        return expression

    def _factor(self) -> Expr:
        expression = self._unary()
        while self._match("SLASH", "STAR", "PERCENT"):
            operator = self._previous()
            expression = Binary(expression, operator, self._unary())
        return expression

    def _unary(self) -> Expr:
        if self._match("BANG", "NOT", "MINUS"):
            operator = self._previous()
            return Unary(operator, self._unary())
        return self._call()

    def _call(self) -> Expr:
        expression = self._primary()
        while self._match("LEFT_PAREN"):
            arguments: list[Expr] = []
            if not self._check("RIGHT_PAREN"):
                while True:
                    if len(arguments) >= 255:
                        self._error(self._peek(), "a call cannot have more than 255 arguments")
                    arguments.append(self._expression())
                    if not self._match("COMMA"):
                        break
            closing_paren = self._consume("RIGHT_PAREN", "expected ')' after arguments")
            expression = Call(expression, closing_paren, arguments)
        return expression

    def _primary(self) -> Expr:
        if self._match("FALSE"):
            return Literal(False, self._previous())
        if self._match("NULL"):
            return Literal(None, self._previous())
        if self._match("TRUE"):
            return Literal(True, self._previous())
        if self._match("NUMBER", "STRING"):
            token = self._previous()
            return Literal(token.literal, token)
        if self._match("IDENTIFIER"):
            token = self._previous()
            return Variable(token.lexeme, token)
        if self._match("LEFT_PAREN"):
            expression = self._expression()
            self._consume("RIGHT_PAREN", "expected ')' after expression")
            return expression
        self._error(self._peek(), "expected an expression")

    def _match(self, *kinds: str) -> bool:
        for kind in kinds:
            if self._check(kind):
                self._advance()
                return True
        return False

    def _consume(self, kind: str, message: str) -> Token:
        if self._check(kind):
            return self._advance()
        self._error(self._peek(), message)

    def _check(self, kind: str) -> bool:
        if self._at_end():
            return kind == "EOF"
        return self._peek().kind == kind

    def _advance(self) -> Token:
        if not self._at_end():
            self.current += 1
        return self._previous()

    def _at_end(self) -> bool:
        return self._peek().kind == "EOF"

    def _peek(self) -> Token:
        return self.tokens[self.current]

    def _previous(self) -> Token:
        return self.tokens[self.current - 1]

    @staticmethod
    def _error(token: Token, message: str) -> None:
        raise StoneSyntaxError(message, token.line, token.column)
