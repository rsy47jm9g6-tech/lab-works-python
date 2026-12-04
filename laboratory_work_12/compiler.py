from dataclasses import dataclass

BIN_OPS = {
    "+": "ADD",
    "-": "SUB",
    "*": "MUL",
    "/": "DIV",
    "%": "MOD",
    "==": "EQ",
    "!=": "NE",
    "<": "LT",
    ">": "GT",
    "<=": "LE",
    ">=": "GE",
    "&&": "AND",
    "||": "OR",
}


class CompileError(Exception):
    pass


@dataclass
class Instruction:
    op: str
    arg: object = None


class Compiler:
    def __init__(self):
        self.code = []
        self.consts = []
        self.names = {}

    def emit(self, op, arg=None):
        self.code.append(Instruction(op, arg))
        return len(self.code) - 1

    def const_index(self, value):
        for index, existing in enumerate(self.consts):
            if type(existing) is type(value) and existing == value:
                return index
        self.consts.append(value)
        return len(self.consts) - 1

    def var_index(self, name):
        if name not in self.names:
            self.names[name] = len(self.names)
        return self.names[name]

    def compile_program(self, node):
        for statement in node.body:
            self.compile_stmt(statement)
        self.emit("HALT")
        return self

    def compile_stmt(self, node):
        kind = node.kind
        if kind == "Объявл":
            index = self.var_index(node.name)
            if node.init is not None:
                self.compile_expr(node.init)
                self.emit("STORE_VAR", index)
        elif kind == "Присв":
            index = self.var_index(node.name)
            if node.op == "=":
                self.compile_expr(node.expr)
            elif node.op == "+=":
                self.emit("LOAD_VAR", index)
                self.compile_expr(node.expr)
                self.emit("ADD")
            elif node.op == "-=":
                self.emit("LOAD_VAR", index)
                self.compile_expr(node.expr)
                self.emit("SUB")
            else:
                raise CompileError(f"неизвестная операция присваивания: {node.op}")
            self.emit("STORE_VAR", index)
        elif kind == "Печать":
            for argument in node.args:
                self.compile_expr(argument)
                self.emit("PRINT")
        elif kind == "Если":
            self.compile_expr(node.cond)
            jump_else = self.emit("JUMP_IF_FALSE")
            for statement in node.then:
                self.compile_stmt(statement)
            if node.els:
                jump_end = self.emit("JUMP_FWD")
                self.code[jump_else].arg = len(self.code)
                for statement in node.els:
                    self.compile_stmt(statement)
                self.code[jump_end].arg = len(self.code)
            else:
                self.code[jump_else].arg = len(self.code)
        elif kind == "Пока":
            start = len(self.code)
            self.compile_expr(node.cond)
            jump_exit = self.emit("JUMP_IF_FALSE")
            for statement in node.body:
                self.compile_stmt(statement)
            self.emit("LOOP", start)
            self.code[jump_exit].arg = len(self.code)
        elif kind == "Блок":
            for statement in node.body:
                self.compile_stmt(statement)
        elif kind == "Возврат":
            raise CompileError("конструкция «возврат» не поддерживается")
        else:
            raise CompileError(f"неизвестный оператор: {kind}")

    def compile_expr(self, node):
        kind = node.kind
        if kind == "Число":
            self.emit("LOAD_CONST", self.const_index(node.value))
        elif kind == "Строка":
            self.emit("LOAD_CONST", self.const_index(node.value))
        elif kind == "Логическое":
            self.emit("LOAD_CONST", self.const_index(bool(node.value)))
        elif kind == "Имя":
            self.emit("LOAD_VAR", self.var_index(node.name))
        elif kind == "БинОп":
            self.compile_expr(node.l)
            self.compile_expr(node.r)
            instruction = BIN_OPS.get(node.op)
            if instruction is None:
                raise CompileError(f"неизвестная операция: {node.op}")
            self.emit(instruction)
        elif kind == "УнОп":
            if node.op == "-":
                self.compile_expr(node.operand)
                self.emit("UMINUS")
            elif node.op == "+":
                self.compile_expr(node.operand)
            elif node.op == "!":
                self.compile_expr(node.operand)
                self.emit("NOT")
            else:
                raise CompileError(f"неизвестная унарная операция: {node.op}")
        else:
            raise CompileError(f"неизвестное выражение: {kind}")
