import re
import sys
from pathlib import Path

from frontend import run_source, LexError, ParseError, CompileError


def repl(show_disasm):
    lines = []
    state = {}
    while True:
        prompt = "... " if lines else ">>> "
        try:
            line = input(prompt)
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not lines and line.strip() in ("exit", "quit"):
            return 0
        if not lines and not line.strip():
            continue
        lines.append(line)
        source = "\n".join(lines)
        complete = re.search(r"}\s*конец\s*(?:#[^\n]*)?$", source) is not None
        if (not complete and len(lines) == 1 and line.rstrip().endswith(";")
                and "{" not in line):
            complete = True
        if complete:
            try:
                run_source(source, show_disasm, state)
            except (LexError, ParseError, CompileError, RuntimeError) as error:
                print(error, file=sys.stderr)
            lines = []


def main():
    args = sys.argv[1:]
    show = "--disasm" in args
    args = [argument for argument in args if argument != "--disasm"]
    if not args and sys.stdin.isatty():
        return repl(show)
    try:
        if args:
            source = Path(args[0]).read_text(encoding="utf-8")
        else:
            source = sys.stdin.read()
        run_source(source, show)
    except OSError as error:
        print(f"Ошибка чтения файла: {error}", file=sys.stderr)
        return 2
    except (LexError, ParseError, CompileError, RuntimeError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
