from random import Random


def print_matrix(matrix, title):
    print(title)
    for row in matrix:
        print(" ".join("{0:5d}".format(x) for x in row))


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


def main():
    try:
        m = int(input("Количество строк M (1-50): "))
        n = int(input("Количество столбцов N (1-50): "))
        k = int(input("Сдвиг K = "))
        if not (1 <= m <= 50 and 1 <= n <= 50):
            raise ValueError(
                "Размеры должны быть от 1 до 50."
            )
        rng = Random()
        matrix = [
            [rng.randint(0, 99) for _ in range(n)]
            for _ in range(m)
        ]
        print_matrix(matrix, "Исходная матрица:")
        print_matrix(
            shift_layers_right(matrix, k),
            "После сдвига по контурам:",
        )
    except ValueError as error:
        print("Ошибка:", error)


if __name__ == "__main__":
    main()
