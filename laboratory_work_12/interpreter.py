class InterpreterError(RuntimeError):
    pass


def evaluate(node, env):
    kind = node.kind
    if kind in ("Число", "Строка", "Логическое"):
        return node.value
    if kind == "Имя":
        if node.name not in env or env[node.name] is None:
            raise InterpreterError("чтение необъявленной переменной")
        return env[node.name]
    if kind == "БинОп":
        left = evaluate(node.l, env)
        right = evaluate(node.r, env)
        op = node.op
        if op == "+":
            return left + right
        if op == "-":
            return left - right
        if op == "*":
            return left * right
        if op == "/":
            if right == 0:
                raise InterpreterError("деление на ноль")
            return left / right
        if op == "%":
            if right == 0:
                raise InterpreterError("деление на ноль")
            return left % right
        if op == "==":
            return left == right
        if op == "!=":
            return left != right
        if op == "<":
            return left < right
        if op == ">":
            return left > right
        if op == "<=":
            return left <= right
        if op == ">=":
            return left >= right
        if op == "&&":
            return bool(left) and bool(right)
        if op == "||":
            return bool(left) or bool(right)
        raise InterpreterError(f"неизвестная операция: {op}")
    if kind == "УнОп":
        value = evaluate(node.operand, env)
        if node.op == "-":
            return -value
        if node.op == "+":
            return +value
        if node.op == "!":
            return not bool(value)
        raise InterpreterError(f"неизвестная унарная операция: {node.op}")
    raise InterpreterError(f"неизвестный узел: {kind}")


def execute(node, env, output):
    kind = node.kind
    if kind == "Программа":
        for statement in node.body:
            execute(statement, env, output)
    elif kind == "Объявл":
        if node.init is not None:
            env[node.name] = evaluate(node.init, env)
        else:
            env.setdefault(node.name, None)
    elif kind == "Присв":
        if node.op == "=":
            env[node.name] = evaluate(node.expr, env)
        elif node.op == "+=":
            if node.name not in env or env[node.name] is None:
                raise InterpreterError("чтение необъявленной переменной")
            env[node.name] = env[node.name] + evaluate(node.expr, env)
        elif node.op == "-=":
            if node.name not in env or env[node.name] is None:
                raise InterpreterError("чтение необъявленной переменной")
            env[node.name] = env[node.name] - evaluate(node.expr, env)
        else:
            raise InterpreterError(f"неизвестная операция присваивания: {node.op}")
    elif kind == "Печать":
        for argument in node.args:
            output(evaluate(argument, env))
    elif kind == "Если":
        if evaluate(node.cond, env):
            for statement in node.then:
                execute(statement, env, output)
        elif node.els:
            for statement in node.els:
                execute(statement, env, output)
    elif kind == "Пока":
        while evaluate(node.cond, env):
            for statement in node.body:
                execute(statement, env, output)
    elif kind == "Блок":
        for statement in node.body:
            execute(statement, env, output)
    elif kind == "Возврат":
        raise InterpreterError("конструкция «возврат» не поддерживается")
    else:
        raise InterpreterError(f"неизвестный оператор: {kind}")


def run_tree(tree, output=print):
    env = {}
    execute(tree, env, output)
    return env
