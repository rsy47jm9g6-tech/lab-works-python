import re
import sys
from pathlib import Path

LAB11 = Path(__file__).resolve().parent.parent / "laboratory_work_11"
if str(LAB11) not in sys.path:
    sys.path.insert(0, str(LAB11))

from lexer import tokenize, LexError
from parser import Parser, ParseError
from compiler import Compiler, CompileError
from vm import run
from disasm import disasm

ALIASES = {
    "print": "печать",
    "if": "если",
    "else": "иначе",
    "while": "пока",
    "true": "истина",
    "false": "ложь",
}

IDENTIFIER = re.compile(r"[^\W\d]\w*")


def normalize_source(source):
    out = []
    i = 0
    n = len(source)
    while i < n:
        ch = source[i]
        if ch == "#":
            end = source.find("\n", i)
            end = n if end == -1 else end
            out.append(source[i:end])
            i = end
            continue
        if ch == '"':
            j = i + 1
            while j < n:
                if source[j] == "\\":
                    j += 2
                    continue
                if source[j] == '"':
                    j += 1
                    break
                j += 1
            out.append(source[i:j])
            i = j
            continue
        match = IDENTIFIER.match(source, i)
        if match:
            word = match.group(0)
            out.append(ALIASES.get(word, word))
            i = match.end()
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def parse_source(source):
    source = normalize_source(source)
    tokens = tokenize(source)
    if not tokens or not (tokens[0].kind == "KW" and tokens[0].value == "программа"):
        source = "программа main {\n" + source + "\n}\nконец"
        tokens = tokenize(source)
    return Parser(tokens).parse_program()


def compile_source(source):
    tree = parse_source(source)
    compiler = Compiler()
    compiler.compile_program(tree)
    return compiler


def run_source(source, show_disasm=False, state=None):
    compiler = compile_source(source)
    if show_disasm:
        print(disasm(compiler))
    run(compiler, state)
