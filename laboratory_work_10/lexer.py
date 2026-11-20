from tokens import Token, KW, ID, INT, FLOAT, STR, OP, SEP, EOF, KEYWORDS

DOUBLE = {"==", "!=", "<=", ">=", "+=", "-=", "&&", "||", "++", "->"}
SINGLE_OP = set("+-*/%=<>!.")
SEPARATORS = set("(){}[],;:")
ESCAPES = {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}


class LexError(Exception):
    def __init__(self, msg, line, col):
        super().__init__(msg)
        self.msg = msg
        self.line = line
        self.col = col

    def where(self):
        return f"[{self.line}:{self.col}]"

    def __str__(self):
        return f"LexError {self.where()}: {self.msg}"


class Lexer:
    def __init__(self, source):
        self.src = source
        self.pos = 0
        self.line = 1
        self.col = 1
        self.errors = []

    def advance(self):
        ch = self.src[self.pos]
        self.pos += 1
        if ch == "\n":
            self.line += 1
            self.col = 1
        elif ch == "\t":
            self.col += 4
        else:
            self.col += 1
        return ch

    def peek(self, offset=0):
        index = self.pos + offset
        if index < len(self.src):
            return self.src[index]
        return ""

    def tokenize(self):
        tokens = []
        while self.pos < len(self.src):
            ch = self.peek()
            start = self.pos
            if ch.isspace():
                self.advance()
            elif ch == "/" and self.peek(1) == "/":
                self.skip_line_comment()
            elif ch == "/" and self.peek(1) == "*":
                try:
                    self.skip_block_comment()
                except LexError as error:
                    self.errors.append(error)
            elif ch.isdigit() or (ch == "." and self.peek(1).isdigit()):
                try:
                    tokens.append(self.read_number())
                except LexError as error:
                    self.errors.append(error)
                    if self.pos == start:
                        self.advance()
            elif ch.isalpha() or ch == "_":
                tokens.append(self.read_identifier())
            elif ch == '"':
                token = self.read_string()
                if token is not None:
                    tokens.append(token)
            elif ch + self.peek(1) in DOUBLE:
                tokens.append(self.read_operator())
            elif ch in SINGLE_OP:
                tokens.append(self.read_operator())
            elif ch in SEPARATORS:
                line, col = self.line, self.col
                tokens.append(Token(SEP, self.advance(), line, col))
            else:
                self.errors.append(
                    LexError(f"недопустимый символ {ch!r}", self.line, self.col)
                )
                self.advance()
        tokens.append(Token(EOF, "", self.line, self.col))
        return tokens

    def skip_line_comment(self):
        while self.peek() not in ("", "\n"):
            self.advance()

    def skip_block_comment(self):
        line, col = self.line, self.col
        self.advance()
        self.advance()
        while self.pos < len(self.src):
            if self.peek() == "*" and self.peek(1) == "/":
                self.advance()
                self.advance()
                return
            self.advance()
        raise LexError("незакрытый блочный комментарий", line, col)

    def read_operator(self):
        line, col = self.line, self.col
        one = self.advance()
        two = one + self.peek()
        if two in DOUBLE:
            self.advance()
            return Token(OP, two, line, col)
        return Token(OP, one, line, col)

    def read_number(self):
        line, col, start = self.line, self.col, self.pos
        first = self.peek()
        second = self.peek(1)
        if first == "0" and second in ("x", "X", "b", "B"):
            prefix = self.advance() + self.advance()
            if prefix[1] in ("x", "X"):
                digits = "0123456789abcdefABCDEF"
            else:
                digits = "01"
            current = self.peek()
            if current == "" or current not in digits:
                raise LexError(f"ожидаются цифры после {prefix!r}", line, col)
            while self.peek() != "" and self.peek() in digits:
                self.advance()
            if self.peek().isalnum() or self.peek() == "_":
                while self.peek().isalnum() or self.peek() == "_":
                    self.advance()
                literal = self.src[start:self.pos]
                raise LexError(f"недопустимые цифры в литерале {literal!r}", line, col)
            return Token(INT, self.src[start:self.pos], line, col)
        while self.peek().isdigit():
            self.advance()
        is_float = False
        if self.peek() == "." and self.peek(1).isdigit():
            is_float = True
            self.advance()
            while self.peek().isdigit():
                self.advance()
        if self.peek() in ("e", "E"):
            exp_line, exp_col = self.line, self.col
            self.advance()
            if self.peek() in ("+", "-"):
                self.advance()
            if not self.peek().isdigit():
                raise LexError("ожидаются цифры в экспоненте", exp_line, exp_col)
            while self.peek().isdigit():
                self.advance()
            is_float = True
        lexeme = self.src[start:self.pos]
        return Token(FLOAT if is_float else INT, lexeme, line, col)

    def read_identifier(self):
        line, col, start = self.line, self.col, self.pos
        while self.peek().isalnum() or self.peek() == "_":
            self.advance()
        lexeme = self.src[start:self.pos]
        kind = KW if lexeme in KEYWORDS else ID
        return Token(kind, lexeme, line, col)

    def read_string(self):
        line, col = self.line, self.col
        self.advance()
        parts = []
        while True:
            ch = self.peek()
            if ch == "":
                self.errors.append(
                    LexError("строка не закрыта до конца файла", line, col)
                )
                return None
            if ch == "\n":
                self.errors.append(
                    LexError("перевод строки внутри литерала", line, col)
                )
                return None
            if ch == '"':
                self.advance()
                return Token(STR, "".join(parts), line, col)
            if ch == "\\":
                esc_line, esc_col = self.line, self.col
                self.advance()
                esc = self.peek()
                if esc in ESCAPES:
                    parts.append(ESCAPES[esc])
                    self.advance()
                elif esc == "":
                    self.errors.append(
                        LexError("строка не закрыта до конца файла", line, col)
                    )
                    return None
                else:
                    self.errors.append(
                        LexError(
                            f"неизвестная escape-последовательность \\{esc}",
                            esc_line,
                            esc_col,
                        )
                    )
                    parts.append(esc)
                    self.advance()
                continue
            parts.append(self.advance())
