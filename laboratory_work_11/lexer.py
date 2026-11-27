from tokens import KW, ID, INT, FLOAT, STR, OP, SEP, EOF, KEYWORDS


class Token:
    __slots__ = ("kind", "value", "line", "col")

    def __init__(self, kind, value, line, col):
        self.kind, self.value, self.line, self.col = kind, value, line, col

    def __repr__(self):
        return f"{self.kind}:{self.value!r}@{self.line}:{self.col}"


class LexError(Exception):
    def __init__(self, msg, line, col):
        super().__init__(msg)
        self.msg, self.line, self.col = msg, line, col

    def where(self):
        return f"[{self.line}:{self.col}]"

    def __str__(self):
        return f"LexError {self.where()}: {self.msg}"


TWO_OPS = {"==", "!=", "<=", ">=", "&&", "||", "+=", "-="}
SINGLES = set("+-*/%=<>!(){};:,")
PUNCT = set(";:,{}")


def tokenize(src):
    toks = []
    i = 0
    n = len(src)
    line, col = 1, 1

    def adv(k=1):
        nonlocal i, line, col
        for _ in range(k):
            if i < n and src[i] == "\n":
                line += 1
                col = 1
            else:
                col += 1
            i += 1

    while i < n:
        c = src[i]
        if c in " \t\r\n":
            adv()
            continue
        if c == "#":
            while i < n and src[i] != "\n":
                adv()
            continue
        if src[i:i + 2] in TWO_OPS:
            toks.append(Token(OP, src[i:i + 2], line, col))
            adv(2)
            continue
        if c in SINGLES:
            toks.append(Token(SEP if c in PUNCT else OP, c, line, col))
            adv()
            continue
        if c == '"':
            sl, sc = line, col
            adv()
            buf = []
            while i < n and src[i] != '"':
                if src[i] == "\\":
                    if i + 1 >= n:
                        raise LexError("незакрытый строковый литерал", sl, sc)
                    e = src[i + 1]
                    if e not in 'nt\\"':
                        raise LexError(
                            f"недопустимая escape-последовательность '\\{e}'",
                            line,
                            col,
                        )
                    buf.append({"n": "\n", "t": "\t", "\\": "\\", '"': '"'}[e])
                    adv(2)
                    continue
                buf.append(src[i])
                adv()
            if i >= n:
                raise LexError("незакрытый строковый литерал", sl, sc)
            adv()
            toks.append(Token(STR, "".join(buf), sl, sc))
            continue
        if c.isdigit():
            sl, sc = line, col
            if c == "0" and i + 1 < n and src[i + 1] in "xX":
                adv(2)
                d0 = i
                while i < n and src[i] in "0123456789abcdefABCDEF":
                    adv()
                if i == d0:
                    raise LexError("ожидалась шестнадцатеричная цифра", sl, sc)
                if i < n and (src[i].isalnum() or src[i] == "_"):
                    raise LexError("недопустимый литерал", sl, sc)
                toks.append(Token(INT, str(int(src[d0:i], 16)), sl, sc))
                continue
            if c == "0" and i + 1 < n and src[i + 1] in "bB":
                adv(2)
                d0 = i
                while i < n and src[i] in "01":
                    adv()
                if i == d0:
                    raise LexError("ожидалась двоичная цифра", sl, sc)
                if i < n and (src[i].isalnum() or src[i] == "_"):
                    raise LexError("недопустимый литерал", sl, sc)
                toks.append(Token(INT, str(int(src[d0:i], 2)), sl, sc))
                continue
            d0 = i
            while i < n and src[i].isdigit():
                adv()
            isfloat = False
            if i + 1 < n and src[i] == "." and src[i + 1].isdigit():
                isfloat = True
                adv()
                while i < n and src[i].isdigit():
                    adv()
            if i < n and src[i] in "eE":
                j = i + 1
                if j < n and (
                    src[j].isdigit()
                    or (src[j] in "+-" and j + 1 < n and src[j + 1].isdigit())
                ):
                    isfloat = True
                    adv()
                    if src[i] in "+-":
                        adv()
                    while i < n and src[i].isdigit():
                        adv()
            toks.append(Token(FLOAT if isfloat else INT, src[d0:i], sl, sc))
            continue
        if c.isalpha() or c == "_":
            s0 = i
            sl, sc = line, col
            while i < n and (src[i].isalnum() or src[i] == "_"):
                adv()
            text = src[s0:i]
            toks.append(Token(KW if text in KEYWORDS else ID, text, sl, sc))
            continue
        raise LexError(f"неизвестный символ '{c}'", line, col)
    toks.append(Token(EOF, "", line, col))
    return toks
