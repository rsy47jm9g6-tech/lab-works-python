from math import isfinite, sqrt


def function(x):
    if not isfinite(x):
        raise ValueError("X должен быть конечным числом.")
    if x < -3:
        return x + 3
    if x < 0:
        return sqrt(max(0.0, 9 - x**2))
    if x < 6:
        return 3 - x / 2
    return x - 6


def main():
    try:
        x = float(input("Введите X = "))
        print(
            "X = {0:.2f} Y = {1:.6f}".format(
                x, function(x)
            )
        )
    except ValueError as error:
        print("Ошибка:", error)


if __name__ == "__main__":
    main()
