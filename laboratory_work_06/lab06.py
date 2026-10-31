from math import cos, isfinite, sin
from pathlib import Path


def calculate(a, b):
    if not (isfinite(a) and isfinite(b)):
        raise ValueError(
            "Аргументы должны быть конечными числами."
        )
    denominator = cos(a) - sin(2 * b - a)
    if (
        abs(denominator) < 1e-12
        or abs(cos(2 * b)) < 1e-12
    ):
        raise ValueError(
            "Знаменатель равен нулю или слишком близок к"
            " нулю."
        )
    z1 = (sin(a) + cos(2 * b - a)) / denominator
    z2 = (1 + sin(2 * b)) / cos(2 * b)
    return z1, z2


def analyze(arr, a, b):
    if not 1 <= len(arr) <= 30:
        raise ValueError(
            "Нужно от 1 до 30 элементов массива."
        )
    if (
        not all(isfinite(x) for x in [a, b] + list(arr))
        or a > b
    ):
        raise ValueError(
            "Нужны конечные значения и A <= B."
        )
    count = 0
    max_index = 0
    for i in range(len(arr)):
        if a <= arr[i] <= b:
            count += 1
        if arr[i] > arr[max_index]:
            max_index = i
    after = 0.0
    for i in range(max_index + 1, len(arr)):
        after += arr[i]
    result = list(arr)
    # Сортировка вставками по убыванию модуля.
    for i in range(1, len(result)):
        value = result[i]
        j = i - 1
        while j >= 0 and abs(result[j]) < abs(value):
            result[j + 1] = result[j]
            j -= 1
        result[j + 1] = value
    return count, after, result


def layer_positions(rows, cols, layer):
    top = layer
    left = layer
    bottom = rows - 1 - layer
    right = cols - 1 - layer
    if top > bottom or left > right:
        return []
    if top == bottom:
        return [(top, j) for j in range(left, right + 1)]
    if left == right:
        return [(i, left) for i in range(top, bottom + 1)]

    positions = []
    for j in range(left, right + 1):
        positions.append((top, j))
    for i in range(top + 1, bottom + 1):
        positions.append((i, right))
    for j in range(right - 1, left - 1, -1):
        positions.append((bottom, j))
    for i in range(bottom - 1, top, -1):
        positions.append((i, left))
    return positions


def shift_layers_right(matrix, k):
    if not matrix or not matrix[0]:
        raise ValueError("Матрица не должна быть пустой.")
    if any(len(row) != len(matrix[0]) for row in matrix):
        raise ValueError(
            "Все строки должны иметь одинаковую длину."
        )
    if type(k) is not int:
        raise ValueError("K должно быть целым числом.")
    rows = len(matrix)
    cols = len(matrix[0])
    result = [row[:] for row in matrix]
    layers = min(rows, cols) // 2 + min(rows, cols) % 2
    for layer in range(layers):
        positions = layer_positions(rows, cols, layer)
        if not positions:
            continue
        values = [matrix[i][j] for i, j in positions]
        shift = k % len(values)
        shifted = (
            values[-shift:] + values[:-shift]
            if shift
            else values
        )
        for (i, j), value in zip(positions, shifted):
            result[i][j] = value
    return result


def read_sections(path):
    sections = {}
    current = None
    for raw in path.read_text(
        encoding="utf-8"
    ).splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        if line in ("LAB1", "LAB4", "LAB5"):
            if line in sections:
                raise ValueError(
                    "Раздел " + line + " указан дважды."
                )
            current = line
            sections[current] = []
        elif current is None:
            raise ValueError(
                "Данные должны начинаться с названия"
                " раздела."
            )
        else:
            sections[current].append(line)
    if set(sections) != {"LAB1", "LAB4", "LAB5"}:
        raise ValueError(
            "Нужны разделы LAB1, LAB4, LAB5."
        )
    return sections


def process(sections):
    result = ["Лабораторная работа 1, вариант 13"]
    if not sections["LAB1"]:
        raise ValueError(
            "Раздел LAB1 не должен быть пустым."
        )
    for line in sections["LAB1"]:
        x, y = map(float, line.split())
        z1, z2 = calculate(x, y)
        result.append(
            "a={0:g}; b={1:g}; z1={2:.6f}; z2={3:.6f}"
            .format(x, y, z1, z2)
        )
    lines = sections["LAB4"]
    if len(lines) != 3:
        raise ValueError(
            "Неверное число строк в разделе LAB4."
        )
    n = int(lines[0])
    a, b = map(float, lines[1].split())
    arr = list(map(float, lines[2].split()))
    if len(arr) != n:
        raise ValueError(
            "Число элементов массива не совпадает с N."
        )
    count, after, changed = analyze(arr, a, b)
    result += [
        "",
        "Лабораторная работа 4, вариант 13",
        "Исходный массив: " + str(arr),
    ]
    result.append("Количество в [A; B]: " + str(count))
    result.append(
        "Сумма после максимума: {0:.6f}".format(after)
    )
    result.append(
        "Преобразованный массив: " + str(changed)
    )
    lines = sections["LAB5"]
    if not lines:
        raise ValueError("Пустой раздел LAB5.")
    m, n, k = map(int, lines[0].split())
    if (
        not (1 <= m <= 50 and 1 <= n <= 50)
        or len(lines) != m + 1
    ):
        raise ValueError(
            "Неверные размеры матрицы или число строк."
        )
    matrix = [
        list(map(int, line.split())) for line in lines[1:]
    ]
    if any(len(row) != n for row in matrix):
        raise ValueError(
            "Число элементов строки не совпадает с N."
        )
    result += [
        "",
        "Лабораторная работа 5, вариант 13",
        "Исходная матрица:",
    ]
    result += [
        " ".join("{0:5d}".format(x) for x in row)
        for row in matrix
    ]
    changed = shift_layers_right(matrix, k)
    result.append("Сдвиг K = " + str(k))
    result.append("Преобразованная матрица:")
    result += [
        " ".join("{0:5d}".format(x) for x in row)
        for row in changed
    ]
    return "\n".join(result) + "\n"


def main():
    folder = Path(__file__).resolve().parent
    try:
        sections = read_sections(
            folder / "input.txt"
        )
        output = process(sections)
        (folder / "output.txt").write_text(
            output, encoding="utf-8"
        )
        print(output, end="")
    except (OSError, ValueError) as error:
        print("Ошибка:", error)


if __name__ == "__main__":
    main()
