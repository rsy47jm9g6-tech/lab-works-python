import sys

from lexer import tokenize, LexError
from parser import Parser, ParseError


def dump(node, indent=0):
    pad = "   " * indent
    k = node.kind
    if k == "Число":
        print(f"{pad}Число[{node.value}]")
    elif k == "Строка":
        print(f"{pad}Строка[{node.value}]")
    elif k == "Логическое":
        print(f"{pad}Логическое[{node.value}]")
    elif k == "Имя":
        print(f"{pad}Имя[{node.name}]")
    elif k == "БинОп":
        print(f"{pad}БинОп[{node.op}]")
        dump(node.l, indent + 1)
        dump(node.r, indent + 1)
    elif k == "УнОп":
        print(f"{pad}УнОп[{node.op}]")
        dump(node.operand, indent + 1)
    elif k == "Программа":
        print(f"{pad}Программа[{node.name}]")
        for s in node.body:
            dump(s, indent + 1)
    elif k == "Объявл":
        print(f"{pad}Объявл[{node.name} : {node.typ}]")
        if node.init is not None:
            dump(node.init, indent + 1)
    elif k == "Присв":
        print(f"{pad}Присв[{node.name} {node.op}]")
        dump(node.expr, indent + 1)
    elif k == "Если":
        print(f"{pad}Если")
        dump(node.cond, indent + 1)
        for s in node.then:
            dump(s, indent + 1)
        if node.els:
            print(f"{pad}иначе")
            for s in node.els:
                dump(s, indent + 1)
    elif k == "Пока":
        print(f"{pad}Пока")
        dump(node.cond, indent + 1)
        for s in node.body:
            dump(s, indent + 1)
    elif k == "Печать":
        print(f"{pad}Печать")
        for a in node.args:
            dump(a, indent + 1)
    elif k == "Возврат":
        print(f"{pad}Возврат")
        if node.expr is not None:
            dump(node.expr, indent + 1)
    elif k == "Блок":
        print(f"{pad}Блок")
        for s in node.body:
            dump(s, indent + 1)
    else:
        print(f"{pad}{k}")


def parse_source(source):
    tokens = tokenize(source)
    return Parser(tokens).parse_program()


def main():
    if len(sys.argv) > 1:
        with open(sys.argv[1], encoding="utf-8") as handle:
            source = handle.read()
    else:
        source = sys.stdin.read()
    try:
        tree = parse_source(source)
    except (LexError, ParseError) as error:
        print(error, file=sys.stderr)
        return 1
    dump(tree)
    return 0


if __name__ == "__main__":
    sys.exit(main())
