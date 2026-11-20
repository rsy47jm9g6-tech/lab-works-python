import sys
from pathlib import Path

from lexer import Lexer

SEPARATOR = "—"


def print_token_table(tokens):
    header = f"{'№':>4}  {'Тип':<6}  {'Значение':<24}  {'Строка':>6}  {'Столбец':>7}"
    print(header)
    print(SEPARATOR * len(header))
    for number, token in enumerate(tokens, start=1):
        print(
            f"{number:>4}  {token.type:<6}  {token.value!r:<24}  "
            f"{token.line:>6}  {token.col:>7}"
        )


def main():
    try:
        if len(sys.argv) > 1:
            source = Path(sys.argv[1]).read_text(encoding="utf-8")
        else:
            source = sys.stdin.read()
    except OSError as error:
        print(f"Ошибка чтения файла: {error}", file=sys.stderr)
        return 2
    lexer = Lexer(source)
    tokens = lexer.tokenize()
    print_token_table(tokens)
    for error in lexer.errors:
        print(error, file=sys.stderr)
    if lexer.errors:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
