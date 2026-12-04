def run(compiler, state=None):
    code = compiler.code
    consts = compiler.consts
    stack = []
    variables = [None] * len(compiler.names)
    if state is not None:
        for name, index in compiler.names.items():
            variables[index] = state.get(name)
    ip = 0
    halted = False

    def pop():
        if not stack:
            raise RuntimeError("стек вычислений пуст")
        return stack.pop()

    while ip < len(code):
        instruction = code[ip]
        ip += 1
        op = instruction.op
        arg = instruction.arg
        if op == "LOAD_CONST":
            stack.append(consts[arg])
        elif op == "LOAD_VAR":
            value = variables[arg]
            if value is None:
                raise RuntimeError("чтение необъявленной переменной")
            stack.append(value)
        elif op == "STORE_VAR":
            variables[arg] = pop()
        elif op == "ADD":
            right = pop()
            left = pop()
            stack.append(left + right)
        elif op == "SUB":
            right = pop()
            left = pop()
            stack.append(left - right)
        elif op == "MUL":
            right = pop()
            left = pop()
            stack.append(left * right)
        elif op == "DIV":
            right = pop()
            left = pop()
            if right == 0:
                raise RuntimeError("деление на ноль")
            stack.append(left / right)
        elif op == "MOD":
            right = pop()
            left = pop()
            if right == 0:
                raise RuntimeError("деление на ноль")
            stack.append(left % right)
        elif op == "UMINUS":
            stack.append(-pop())
        elif op == "NOT":
            stack.append(not bool(pop()))
        elif op == "EQ":
            right = pop()
            left = pop()
            stack.append(left == right)
        elif op == "NE":
            right = pop()
            left = pop()
            stack.append(left != right)
        elif op == "LT":
            right = pop()
            left = pop()
            stack.append(left < right)
        elif op == "GT":
            right = pop()
            left = pop()
            stack.append(left > right)
        elif op == "LE":
            right = pop()
            left = pop()
            stack.append(left <= right)
        elif op == "GE":
            right = pop()
            left = pop()
            stack.append(left >= right)
        elif op == "AND":
            right = pop()
            left = pop()
            stack.append(bool(left) and bool(right))
        elif op == "OR":
            right = pop()
            left = pop()
            stack.append(bool(left) or bool(right))
        elif op == "JUMP_FWD" or op == "LOOP":
            ip = arg
        elif op == "JUMP_IF_FALSE":
            condition = pop()
            if not condition:
                ip = arg
        elif op == "PRINT":
            print(pop())
        elif op == "HALT":
            halted = True
            break
        else:
            raise RuntimeError(f"неизвестная инструкция: {op}")

    if not halted:
        raise RuntimeError("программа не завершилась инструкцией HALT")
    if stack:
        raise RuntimeError("стек вычислений не пуст после HALT")
    if state is not None:
        for name, index in compiler.names.items():
            if variables[index] is not None:
                state[name] = variables[index]
