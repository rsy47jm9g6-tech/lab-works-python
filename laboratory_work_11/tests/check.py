import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from lexer import tokenize, LexError
from parser import Parser, ParseError

OK = 0
FAIL = 0


def check(number, condition, title):
    global OK, FAIL
    if condition:
        OK += 1
        print(f"[{number:02d}] PASS {title}")
    else:
        FAIL += 1
        print(f"[{number:02d}] FAIL {title}")


def parse(src):
    return Parser(tokenize(src)).parse_program()


def walk(node):
    yield node
    for attr in ("l", "r", "operand", "cond", "init", "expr"):
        value = getattr(node, attr, None)
        if value is not None:
            yield from walk(value)
    for attr in ("body", "then", "els", "args"):
        value = getattr(node, attr, None)
        if isinstance(value, list):
            for child in value:
                yield from walk(child)


def stmts(code):
    return parse("программа Т { " + code + " } конец").body


def decls(tree):
    return {node.name: node for node in walk(tree) if node.kind == "Объявл"}


tree = parse("программа Т { x : целое = 2 + 3; } конец")
check(1, tree.kind == "Программа" and tree.name == "Т" and len(tree.body) == 1, "корень Программа")

tree = parse('программа Т { x : целое; y : строка = "текст"; } конец')
d = decls(tree)
check(2, d["x"].init is None and d["y"].init.kind == "Строка" and d["y"].init.value == "текст", "объявление с инициализацией и без")

d = decls(parse("программа Т { a : цел; b : вещ; c : вещественное; d : целое; } конец"))
check(3, [d[name].typ for name in "abcd"] == ["цел", "вещ", "вещественное", "целое"], "типы объявлений")

node = stmts("x = 2 + 3;")[0]
check(4, node.kind == "Присв" and node.name == "x" and node.op == "=" and node.expr.kind == "БинОп", "присваивание =")

nodes = stmts("a += 1; a -= 2;")
check(5, [n.op for n in nodes] == ["+=", "-="], "составные присваивания")

node = stmts("x = 2 + 3 * 4;")[0].expr
check(6, node.op == "+" and node.r.kind == "БинОп" and node.r.op == "*", "приоритет умножения над сложением")

node = stmts("x = 1 - 2 - 3;")[0].expr
check(7, node.op == "-" and node.l.kind == "БинОп" and node.l.op == "-" and node.r.value == 3, "левая ассоциативность вычитания")

nodes = stmts("x = -y; z = !истина; w = +5;")
ops = [n.expr.op for n in nodes]
check(8, ops == ["-", "!", "+"] and all(n.expr.kind == "УнОп" for n in nodes), "унарные операторы")

nodes = stmts("x = 1 < 2; y = 3 >= 2; z = 1 != 2;")
check(9, [n.expr.op for n in nodes] == ["<", ">=", "!="], "операторы сравнения")

nodes = stmts("x = 1 && 2; y = 0 || 1;")
check(10, [n.expr.op for n in nodes] == ["&&", "||"], "логические операции")

node = stmts("если (x > 0) { печать(x); } иначе { печать(0); }")[0]
check(11, node.kind == "Если" and len(node.then) == 1 and node.els is not None and len(node.els) == 1, "если иначе")

node = stmts("если x > 0 { x = 1; }")[0]
check(12, node.kind == "Если" and node.els is None and len(node.then) == 1, "если без иначе и без скобок вокруг условия")

node = stmts("пока (x > 0) { x -= 1; }")[0]
check(13, node.kind == "Пока" and len(node.body) == 1 and node.body[0].op == "-=", "цикл пока")

nodes = stmts("печать; печать(x); печать(x, y, 3);")
check(14, [len(n.args) for n in nodes] == [0, 1, 3] and nodes[0].kind == "Печать", "печать с аргументами и без")

nodes = stmts("{ x = 1; } возврат 5; возврат;")
check(15, nodes[0].kind == "Блок" and len(nodes[0].body) == 1 and nodes[1].kind == "Возврат" and nodes[1].expr.value == 5 and nodes[2].expr is None, "блок и возврат")

node = stmts("печать(истина, ложь);")[0]
args = node.args
check(16, len(args) == 2 and args[0].kind == "Логическое" and args[0].value is True and args[1].value is False, "булевы литералы")

toks = tokenize('x = 0x1F + 0b101 + 2.5e3; # комментарий\ns = "a\\n\\t";')
values = [(t.kind, t.value) for t in toks[:-1]]
check(17, ("INT", "31") in values and ("INT", "5") in values and ("FLOAT", "2.5e3") in values and ("STR", "a\n\t") in values and len(toks) == 13 and toks[-2].line == 2, "лексер: комментарии, числа, строки")

try:
    tokenize("программа P { $ } конец")
    lex_error = None
except LexError as error:
    lex_error = error
try:
    parse("программа P { x : целое = 2 } конец")
    parse_error = None
except ParseError as error:
    parse_error = error
check(18, lex_error is not None and lex_error.where() == "[1:15]" and parse_error is not None and "ожидалось ;" in parse_error.msg and tokenize("конец")[0].kind == "ID", "ошибки с координатами и конец как ID")

try:
    parse("программа Т {} конец хвост")
except ParseError as error:
    check(19, error.where() == "[1:22]" and "ожидалось EOF" in error.msg, "лишний токен после конца")
else:
    check(19, False, "лишний токен после конца")

print(f"\nPASS: {OK}  FAIL: {FAIL}")
sys.exit(1 if FAIL else 0)
