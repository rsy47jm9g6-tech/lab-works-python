from math import isfinite, sqrt


def function(x):
    if x < -3:
        return x + 3
    if x < 0:
        return sqrt(max(0.0, 9 - x**2))
    if x < 6:
        return 3 - x / 2
    return x - 6


def arguments(xb, xe, dx):
    if not all(isfinite(value) for value in (xb, xe, dx)):
        raise ValueError(
            "Границы и шаг должны быть конечными."
        )
    if dx <= 0 or xb > xe:
        raise ValueError("Нужны Dx > 0 и Xbeg <= Xend.")
    count = (xe - xb) / dx
    if not isfinite(count) or count > 10000:
        raise ValueError(
            "В таблице допускается не более 10001 строки."
        )
    for i in range(int(count + 1e-10) + 1):
        yield min(xe, xb + i * dx)


def main():
    try:
        xb = float(input("Xbeg = "))
        xe = float(input("Xend = "))
        dx = float(input("Dx = "))
        xs = list(arguments(xb, xe, dx))
        print("Таблица значений функции")
        print(
            "Xbeg={0:g}; Xend={1:g}; Dx={2:g}".format(
                xb, xe, dx
            )
        )
        print("+-----------+-------------+")
        print("|     X     |      Y      |")
        print("+-----------+-------------+")
        for x in xs:
            y = function(x)
            text = (
                "---"
                if y is None
                else "{0:.6f}".format(y)
            )
            print("|{0:10.4f} |{1:>12} |".format(x, text))
        print("+-----------+-------------+")
    except ValueError as error:
        print("Ошибка:", error)


if __name__ == "__main__":
    main()
