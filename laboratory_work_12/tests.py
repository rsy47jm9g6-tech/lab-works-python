import io
import os
import random
import sys
import time
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from frontend import compile_source, parse_source, normalize_source, run_source
from compiler import Compiler, CompileError
from vm import run
from disasm import disasm
from interpreter import run_tree
from lexer import LexError
from parser import ParseError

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


def vm_output(source):
    compiler = compile_source(source)
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        run(compiler)
    return buffer.getvalue().splitlines()


def tree_output(source):
    tree = parse_source(source)
    values = []
    run_tree(tree, values.append)
    return [str(value) for value in values]


def raises(error_type, function, contains=""):
    try:
        function()
    except error_type as error:
        return contains in str(error)
    return False


compiler = compile_source("x = 3; print(x * x + 1)")
check(
    1,
    [instruction.op for instruction in compiler.code]
    == [
        "LOAD_CONST",
        "STORE_VAR",
        "LOAD_VAR",
        "LOAD_VAR",
        "MUL",
        "LOAD_CONST",
        "ADD",
        "PRINT",
        "HALT",
    ],
    "эталонный листинг компилятора: x = 3; print(x * x + 1)",
)
check(
    2,
    compiler.consts == [3, 1] and compiler.names == {"x": 0}
    and compiler.code[0].arg == 0 and compiler.code[5].arg == 1,
    "пул констант и таблица имён",
)
check(3, vm_output("x = 3; print(x * x + 1)") == ["10"], "исполнение на ВМ: результат 10")
lines = disasm(compiler).splitlines()
check(
    4,
    len(lines) == 9 and lines[0].split() == ["0", "LOAD_CONST", "0"] and lines[-1].split() == ["8", "HALT"],
    "дизассемблер выводит индекс, инструкцию и аргумент",
)

bools = compile_source("print(1); print(true); print(false);")
check(
    5,
    vm_output("print(true); print(false);") == ["True", "False"]
    and [type(value).__name__ for value in bools.consts] == ["int", "bool", "bool"]
    and bools.consts[0] == 1 and bools.consts[1] is True and bools.consts[2] is False,
    "булевы литералы и отдельные константы True/False и 1",
)

check(
    6,
    vm_output(
        "print(true && false); print(true || false); print(!true); "
        "print(2 > 1); print(1 < 2); print(3 == 3); print(3 != 3); print(2 >= 3);"
    )
    == ["False", "True", "False", "True", "True", "True", "False", "False"],
    "логические значения и сравнения в стеке",
)

check(
    7,
    vm_output("x = 0; if (true) { x = 1; } else { x = 2; } печать(x);") == ["1"]
    and vm_output("x = 0; if (false) { x = 1; } else { x = 2; } печать(x);") == ["2"],
    "ветвление по булеву условию",
)

source = """
x : целое = 5;
sum : целое = 0;
пока (x > 0) {
    если (x % 2 == 0) { печать("чет"); } иначе { печать(x); }
    sum += x;
    x -= 1;
}
печать(sum);
"""
check(
    8,
    vm_output(source) == ["5", "чет", "3", "чет", "1", "15"],
    "патчи переходов: вложенные если и пока, % и составные присваивания",
)

check(
    9,
    vm_output("print(10 - 3 - 2); print(8 / 2); print(-5 + 2); print(7 % 4);")
    == ["5", "4.0", "-3", "3"],
    "порядок операндов и арифметика",
)

check(
    10,
    raises(
        RuntimeError,
        lambda: vm_output("y : целое; print(y);"),
        "необъявленной переменной",
    ),
    "чтение необъявленной переменной",
)
check(
    11,
    raises(RuntimeError, lambda: vm_output("print(1 / 0);"), "деление на ноль")
    and raises(RuntimeError, lambda: vm_output("print(1 % 0);"), "деление на ноль"),
    "деление на ноль",
)

bad_stack = Compiler()
bad_stack.emit("LOAD_CONST", bad_stack.const_index(5))
bad_stack.emit("HALT")
check(
    12,
    raises(RuntimeError, lambda: run(bad_stack), "стек вычислений не пуст после HALT"),
    "инвариант пустого стека после HALT",
)

no_halt = Compiler()
no_halt.emit("LOAD_CONST", no_halt.const_index(1))
check(
    13,
    raises(RuntimeError, lambda: run(no_halt), "HALT"),
    "программа без HALT обнаруживается",
)

check(
    14,
    normalize_source('print("print if true while"); if (true) { print(1); }')
    == 'печать("print if true while"); если (истина) { печать(1); }',
    "алиасы мини-Python не затрагивают строковые литералы",
)

check(
    15,
    raises(CompileError, lambda: compile_source("возврат 1;"), "возврат")
    and raises(ParseError, lambda: compile_source("x = ;"))
    and raises(LexError, lambda: compile_source("x = $;")),
    "ошибки компилятора, парсера и лексера",
)

fixed = "a : целое = 4; b : целое = 2; c : целое = a * b - 1; печать(c);"
check(16, vm_output(fixed) == tree_output(fixed) == ["7"], "совпадение ВМ и интерпретатора дерева")


def random_program(rng, number):
    a = rng.randint(1, 9)
    b = rng.randint(1, 9)
    c = rng.randint(1, 5)
    threshold = rng.randint(1, 15)
    d1 = rng.randint(1, 5)
    d2 = rng.randint(1, 5)
    n = rng.randint(1, 4)
    e = rng.randint(0, 5)
    return f"""программа p{number} {{
    a : целое = {a};
    b : целое = {b};
    c : целое = a + b * {c};
    если (c > {threshold}) {{ c = c - {d1}; }} иначе {{ c = c + {d2}; }}
    n : целое = {n};
    пока (n > 0) {{ c += n; n -= 1; }}
    печать(c + {e});
    печать(c > {threshold});
}} конец"""


rng = random.Random(13)
mismatches = 0
for number in range(50):
    program = random_program(rng, number)
    if vm_output(program) != tree_output(program):
        mismatches += 1
check(17, mismatches == 0, "50 случайных программ: ВМ и интерпретатор дают одинаковый вывод")


def py_direct(n):
    total = 0
    index = 0
    while index < n:
        total += index
        index += 1
    return total


bench_source = """
s : целое = 0;
i : целое = 0;
пока (i < 3000) { s += i; i += 1; }
печать(s);
"""
bench_tree = parse_source(bench_source)
bench_compiler = compile_source(bench_source)
expected = py_direct(3000)


def measure(function):
    times = []
    for _ in range(3):
        start = time.perf_counter()
        function()
        times.append(time.perf_counter() - start)
    return sum(times) / len(times)


def run_bench_interp():
    values = []
    run_tree(bench_tree, values.append)
    return values


def run_bench_vm():
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        run(bench_compiler)
    return buffer.getvalue().strip()


avg_direct = measure(lambda: py_direct(3000))
avg_interp = measure(run_bench_interp)
avg_vm = measure(run_bench_vm)
vm_last = vm_output(bench_source)
interp_last = tree_output(bench_source)
check(
    18,
    vm_last == interp_last == [str(expected)] == run_bench_vm().splitlines(),
    "замерочная программа: три исполнителя дают один результат",
)

state = {}
run_source("true_value = 7;", state=state)
with redirect_stdout(io.StringIO()) as output:
    run_source('печать(true_value); # " true', state=state)
check(19, state == {"true_value": 7} and output.getvalue().strip() == "7",
      "переменные между командами и границы ключевых слов")

print(f"\nPASS: {OK}  FAIL: {FAIL}")
print("\nЗамеры (среднее по 3 запускам), размер программы: "
      f"{len(bench_source.strip().splitlines())} строк, "
      f"{len(bench_compiler.code)} инструкций байткода")
print(f"{'Исполнитель':<34}{'Среднее, с':>12}")
print(f"{'CPython напрямую':<34}{avg_direct:>12.6f}")
print(f"{'Интерпретатор AST':<34}{avg_interp:>12.6f}")
print(f"{'Стековая ВМ':<34}{avg_vm:>12.6f}")
sys.exit(1 if FAIL else 0)
