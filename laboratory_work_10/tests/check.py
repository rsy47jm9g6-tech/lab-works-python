import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from lexer import Lexer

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


def lex(source):
    lexer = Lexer(source)
    tokens = lexer.tokenize()
    return tokens, lexer.errors


def pairs(tokens):
    return [(token.type, token.value) for token in tokens if token.type != "EOF"]


tokens, errors = lex("a->b")
check(1, not errors and pairs(tokens) == [("ID", "a"), ("OP", "->"), ("ID", "b")], "стрелка -> слитно")

tokens, errors = lex("obj.field")
check(2, not errors and pairs(tokens) == [("ID", "obj"), ("OP", "."), ("ID", "field")], "доступ к полю через точку")

tokens, errors = lex("3.14")
check(3, not errors and pairs(tokens) == [("FLOAT", "3.14")], "вещественное число с точкой")

tokens, errors = lex("a- >b")
check(4, not errors and pairs(tokens) == [("ID", "a"), ("OP", "-"), ("OP", ">"), ("ID", "b")], "стрелка через пробел")

tokens, errors = lex("a->>b")
check(5, not errors and pairs(tokens) == [("ID", "a"), ("OP", "->"), ("OP", ">"), ("ID", "b")], "стрелка и сравнение")

tokens, errors = lex("3.-2")
check(6, not errors and pairs(tokens) == [("INT", "3"), ("OP", "."), ("OP", "-"), ("INT", "2")], "3.-2")

tokens, errors = lex("x--y; a += 2;")
check(7, not errors and pairs(tokens) == [("ID", "x"), ("OP", "-"), ("OP", "-"), ("ID", "y"), ("SEP", ";"), ("ID", "a"), ("OP", "+="), ("INT", "2"), ("SEP", ";")], "операторы сначала двухсимвольные")

tokens, errors = lex("0x1F 0b101 2.5e-3 10")
check(8, not errors and pairs(tokens) == [("INT", "0x1F"), ("INT", "0b101"), ("FLOAT", "2.5e-3"), ("INT", "10")], "числа разных видов")

tokens, errors = lex('"a\\n\\t\\"\\\\"')
check(9, not errors and pairs(tokens) == [("STR", 'a\n\t"\\')], "строки и escape-последовательности")

tokens, errors = lex("// строка\nx /* блок */ y")
check(10, not errors and pairs(tokens) == [("ID", "x"), ("ID", "y")], "комментарии")

tokens, errors = lex("если иначе пока возврат функция истина ложь программа конец")
check(11, not errors and [t.type for t in tokens if t.type != "EOF"] == ["KW"] * 8 + ["ID"], "ключевые слова и конец")

tokens, errors = lex("счёт : целое = 0;")
check(12, not errors and pairs(tokens) == [("ID", "счёт"), ("SEP", ":"), ("ID", "целое"), ("OP", "="), ("INT", "0"), ("SEP", ";")], "кириллические идентификаторы")

tokens, errors = lex("x = $")
check(13, len(errors) == 1 and errors[0].where() == "[1:5]" and "недопустимый символ" in errors[0].msg, "недопустимый символ с координатой")

tokens, errors = lex("/* не закрыт")
check(14, len(errors) == 1 and errors[0].where() == "[1:1]" and "блочный комментарий" in errors[0].msg, "незакрытый блочный комментарий")

tokens, errors = lex('"abc')
check(15, len(errors) == 1 and "строка не закрыта" in errors[0].msg, "незакрытая строка")

tokens, errors = lex('"a\\q"')
check(16, len(errors) == 1 and errors[0].where() == "[1:3]" and "escape" in errors[0].msg, "неизвестная escape-последовательность")

tokens, errors = lex("0x")
check(17, len(errors) == 1 and "ожидаются цифры" in errors[0].msg, "неполный шестнадцатеричный литерал")

tokens, errors = lex("3e")
check(18, len(errors) == 1 and "экспонент" in errors[0].msg, "неполная экспонента")

tokens, errors = lex("x\n  y")
check(19, pairs(tokens)[1][0] == "ID" and tokens[1].line == 2 and tokens[1].col == 3, "координаты во второй строке")

tokens, errors = lex("")
check(20, not errors and pairs(tokens) == [] and tokens[-1].type == "EOF", "пустой ввод")

tokens, errors = lex("\t0b102 0x1G; x")
check(21, [error.where() for error in errors] == ["[1:5]", "[1:11]"]
      and pairs(tokens) == [("SEP", ";"), ("ID", "x")], "ошибочные цифры и восстановление разбора")

print(f"\nPASS: {OK}  FAIL: {FAIL}")
sys.exit(1 if FAIL else 0)
