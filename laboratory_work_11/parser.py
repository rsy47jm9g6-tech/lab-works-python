from tokens import KW, ID, INT, FLOAT, STR, OP, SEP, EOF
from ast_nodes import (
    Программа,
    Объявл,
    Присв,
    Если,
    Пока,
    Печать,
    Возврат,
    Блок,
    БинОп,
    УнОп,
    Число,
    Строка,
    Имя,
    Логическое,
)

TYPES = {"целое", "цел", "вещ", "вещественное", "строка"}


class ParseError(Exception):
    def __init__(self, msg, tok):
        super().__init__(msg)
        self.msg, self.tok = msg, tok

    def where(self):
        return f"[{self.tok.line}:{self.tok.col}]"

    def __str__(self):
        return f"ParseError {self.where()}: {self.msg}"


class Parser:
    def __init__(self, toks):
        self.toks = toks
        self.pos = 0

    def peek(self, k=0):
        j = self.pos + k
        return self.toks[j] if j < len(self.toks) else self.toks[-1]

    def next(self):
        t = self.peek()
        if t.kind != EOF:
            self.pos += 1
        return t

    def match(self, kind, val=None):
        t = self.peek()
        if t.kind == kind and (val is None or t.value == val):
            self.pos += 1
            return t
        return None

    def expect(self, kind, val=None):
        t = self.match(kind, val)
        if t is None:
            want = val if val is not None else kind
            raise ParseError(
                f"ожидалось {want}, получено {self.peek().value!r}", self.peek()
            )
        return t

    def parse_program(self):
        self.expect(KW, "программа")
        name = self.expect(ID)
        self.expect(SEP, "{")
        body = self.parse_statements()
        self.expect(SEP, "}")
        t = self.peek()
        if not ((t.kind == KW or t.kind == ID) and t.value == "конец"):
            raise ParseError("ожидалось 'конец'", t)
        self.pos += 1
        self.expect(EOF)
        return Программа(name=name.value, body=body)

    def parse_statements(self):
        out = []
        while True:
            t = self.peek()
            if t.kind == EOF:
                break
            if t.kind == SEP and t.value == "}":
                break
            out.append(self.parse_statement())
        return out

    def parse_statement(self):
        t = self.peek()
        if t.kind == KW and t.value == "если":
            return self.parse_if()
        if t.kind == KW and t.value == "пока":
            return self.parse_while()
        if t.kind == KW and t.value == "печать":
            return self.parse_print()
        if t.kind == KW and t.value == "возврат":
            return self.parse_return()
        if t.kind == SEP and t.value == "{":
            return self.parse_block()
        if t.kind == ID:
            nxt = self.peek(1)
            if nxt.kind == SEP and nxt.value == ":":
                return self.parse_decl()
            return self.parse_assign()
        raise ParseError(f"неожиданный токен {t.value!r}", t)

    def parse_block(self):
        self.expect(SEP, "{")
        body = self.parse_statements()
        self.expect(SEP, "}")
        return Блок(body=body)

    def parse_decl(self):
        name = self.expect(ID)
        self.expect(SEP, ":")
        t = self.peek()
        if t.kind == KW and t.value in TYPES:
            self.pos += 1
            typ = t.value
        else:
            raise ParseError("ожидался тип", t)
        init = None
        if self.match(OP, "="):
            init = self.parse_expression()
        self.expect(SEP, ";")
        return Объявл(name=name.value, typ=typ, init=init)

    def parse_assign(self):
        name = self.expect(ID)
        t = self.peek()
        if t.kind == OP and t.value in ("=", "+=", "-="):
            self.pos += 1
            expr = self.parse_expression()
            self.expect(SEP, ";")
            return Присв(name=name.value, op=t.value, expr=expr)
        raise ParseError(
            f"ожидался оператор присваивания, получено {t.value!r}", t
        )

    def parse_if(self):
        self.next()
        cond = self.parse_expression()
        self.expect(SEP, "{")
        then = self.parse_statements()
        self.expect(SEP, "}")
        els = None
        if self.match(KW, "иначе"):
            self.expect(SEP, "{")
            els = self.parse_statements()
            self.expect(SEP, "}")
        return Если(cond=cond, then=then, els=els)

    def parse_while(self):
        self.next()
        cond = self.parse_expression()
        self.expect(SEP, "{")
        body = self.parse_statements()
        self.expect(SEP, "}")
        return Пока(cond=cond, body=body)

    def parse_print(self):
        self.match(KW, "печать")
        args = []
        if self.peek().kind == OP and self.peek().value == "(":
            self.pos += 1
            args.append(self.parse_expression())
            while self.match(SEP, ","):
                args.append(self.parse_expression())
            self.expect(OP, ")")
        self.match(SEP, ";")
        return Печать(args=args)

    def parse_return(self):
        self.match(KW, "возврат")
        expr = None
        if not (self.peek().kind == SEP and self.peek().value == ";"):
            expr = self.parse_expression()
        self.expect(SEP, ";")
        return Возврат(expr=expr)

    def parse_expression(self):
        return self.parse_or()

    def parse_or(self):
        node = self.parse_and()
        while self.peek().kind == OP and self.peek().value == "||":
            op = self.next().value
            node = БинОп(op=op, l=node, r=self.parse_and())
        return node

    def parse_and(self):
        node = self.parse_cmp()
        while self.peek().kind == OP and self.peek().value == "&&":
            op = self.next().value
            node = БинОп(op=op, l=node, r=self.parse_cmp())
        return node

    def parse_cmp(self):
        node = self.parse_sum()
        while self.peek().kind == OP and self.peek().value in (
            "==",
            "!=",
            "<",
            ">",
            "<=",
            ">=",
        ):
            op = self.next().value
            node = БинОп(op=op, l=node, r=self.parse_sum())
        return node

    def parse_sum(self):
        node = self.parse_term()
        while self.peek().kind == OP and self.peek().value in ("+", "-"):
            op = self.next().value
            node = БинОп(op=op, l=node, r=self.parse_term())
        return node

    def parse_term(self):
        node = self.parse_unary()
        while self.peek().kind == OP and self.peek().value in ("*", "/", "%"):
            op = self.next().value
            node = БинОп(op=op, l=node, r=self.parse_unary())
        return node

    def parse_unary(self):
        t = self.peek()
        if t.kind == OP and t.value in ("!", "-", "+"):
            self.pos += 1
            return УнОп(op=t.value, operand=self.parse_unary())
        return self.parse_primary()

    def parse_primary(self):
        t = self.peek()
        if t.kind == INT:
            self.pos += 1
            return Число(value=int(t.value))
        if t.kind == FLOAT:
            self.pos += 1
            return Число(value=float(t.value))
        if t.kind == STR:
            self.pos += 1
            return Строка(value=t.value)
        if t.kind == KW and t.value in ("истина", "ложь"):
            self.pos += 1
            return Логическое(value=(t.value == "истина"))
        if t.kind == ID:
            self.pos += 1
            return Имя(name=t.value)
        if t.kind == OP and t.value == "(":
            self.pos += 1
            node = self.parse_expression()
            self.expect(OP, ")")
            return node
        raise ParseError(f"неожиданный токен {t.value!r}", t)
