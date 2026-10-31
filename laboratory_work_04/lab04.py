from math import isfinite
from random import Random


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


def main():
    try:
        n = int(input("Количество элементов N (1-30): "))
        a = float(input("A = "))
        b = float(input("B = "))
        if not 1 <= n <= 30:
            raise ValueError("N должно быть от 1 до 30.")
        rng = Random()
        arr = [rng.uniform(-5, 5) for _ in range(n)]
        count, after, result = analyze(arr, a, b)
        print("Исходный массив:")
        print(" ".join("{0:.3f}".format(x) for x in arr))
        print(
            "Количество элементов в [{0:g}; {1:g}]: {2}"
            .format(a, b, count)
        )
        print(
            "Сумма после первого максимума: {0:.6f}"
            .format(after)
        )
        print("Массив по убыванию модулей:")
        print(
            " ".join("{0:.3f}".format(x) for x in result)
        )
    except ValueError as error:
        print("Ошибка:", error)


if __name__ == "__main__":
    main()
