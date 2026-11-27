from __future__ import annotations

from .errors import StoneSyntaxError, Token


_KEYWORDS = {
    "and": "AND",
    "def": "DEF",
    "else": "ELSE",
    "false": "FALSE",
    "if": "IF",
    "let": "LET",
    "null": "NULL",
    "not": "NOT",
    "or": "OR",
    "return": "RETURN",
    "true": "TRUE",
    "while": "WHILE",
}


class Lexer:
    def __init__(self, source: str) -> None:
        self.source = source
        self.start = 0
        self.current = 0
        self.line = 1
        self.column = 1
        self.start_line = 1
        self.start_column = 1
        self.tokens: list[Token] = []

    def scan_tokens(self) -> list[Token]:
        while not self._at_end():
            self.start = self.current
            self.start_line = self.line
            self.start_column = self.column
            self._scan_token()
        self.tokens.append(Token("EOF", "", None, self.line, self.column))
        return self.tokens

    def _scan_token(self) -> None:
        char = self._advance()

        if char in " \r\t\n":
            return
        if char == "#":
            self._skip_line_comment()
            return
        if char == "/" and self._match("/"):
            self._skip_line_comment()
            return
        if char.isdigit():
            self._number()
            return
        if char.isalpha() or char == "_":
            self._identifier()
            return
        if char in ('"', "'"):
            self._string(char)
            return

        simple_tokens = {
            "(": "LEFT_PAREN",
            ")": "RIGHT_PAREN",
            "{": "LEFT_BRACE",
            "}": "RIGHT_BRACE",
            ",": "COMMA",
            ";": "SEMICOLON",
            "+": "PLUS",
            "-": "MINUS",
            "*": "STAR",
            "%": "PERCENT",
        }
        if char in simple_tokens:
            self._add_token(simple_tokens[char])
            return

        if char == "!":
            self._add_token("BANG_EQUAL" if self._match("=") else "BANG")
        elif char == "=":
            self._add_token("EQUAL_EQUAL" if self._match("=") else "EQUAL")
        elif char == "<":
            self._add_token("LESS_EQUAL" if self._match("=") else "LESS")
        elif char == ">":
            self._add_token("GREATER_EQUAL" if self._match("=") else "GREATER")
        elif char == "&" and self._match("&"):
            self._add_token("AND")
        elif char == "|" and self._match("|"):
            self._add_token("OR")
        elif char == "/":
            self._add_token("SLASH")
        else:
            raise StoneSyntaxError(
                f"unexpected character {char!r}", self.start_line, self.start_column
            )

    def _number(self) -> None:
        while self._peek().isdigit():
            self._advance()
        if self._peek() == "." and self._peek_next().isdigit():
            self._advance()
            while self._peek().isdigit():
                self._advance()
        lexeme = self.source[self.start : self.current]
        literal: int | float = float(lexeme) if "." in lexeme else int(lexeme)
        self._add_token("NUMBER", literal)

    def _identifier(self) -> None:
        while self._peek().isalnum() or self._peek() == "_":
            self._advance()
        text = self.source[self.start : self.current]
        self._add_token(_KEYWORDS.get(text, "IDENTIFIER"))

    def _string(self, quote: str) -> None:
        chars: list[str] = []
        while not self._at_end() and self._peek() != quote:
            char = self._advance()
            if char == "\\":
                if self._at_end():
                    break
                escaped = self._advance()
                escapes = {
                    "\\": "\\",
                    '"': '"',
                    "'": "'",
                    "n": "\n",
                    "r": "\r",
                    "t": "\t",
                }
                if escaped not in escapes:
                    raise StoneSyntaxError(
                        f"unknown escape sequence \\{escaped}", self.line, self.column - 2
                    )
                chars.append(escapes[escaped])
            else:
                chars.append(char)
        if self._at_end():
            raise StoneSyntaxError("unterminated string", self.start_line, self.start_column)
        self._advance()  # Closing quote.
        self._add_token("STRING", "".join(chars))

    def _skip_line_comment(self) -> None:
        while not self._at_end() and self._peek() != "\n":
            self._advance()

    def _add_token(self, kind: str, literal: object = None) -> None:
        lexeme = self.source[self.start : self.current]
        self.tokens.append(
            Token(kind, lexeme, literal, self.start_line, self.start_column)
        )

    def _match(self, expected: str) -> bool:
        if self._at_end() or self.source[self.current] != expected:
            return False
        self._advance()
        return True

    def _peek(self) -> str:
        return "\0" if self._at_end() else self.source[self.current]

    def _peek_next(self) -> str:
        if self.current + 1 >= len(self.source):
            return "\0"
        return self.source[self.current + 1]

    def _advance(self) -> str:
        char = self.source[self.current]
        self.current += 1
        if char == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        return char

    def _at_end(self) -> bool:
        return self.current >= len(self.source)
