from decimal import Decimal, localcontext
from math import isfinite, log10


def series(x, eps):
    if not isfinite(x):
        raise ValueError("X должен быть конечным числом.")
    if not isfinite(eps) or not 0 < eps < 1:
        raise ValueError(
            "Точность должна удовлетворять 0 < Eps < 1."
        )
    if abs(x) > 28:
        return 0.0, 0
    t = x * x
    # Запас разрядов нужен при сокращении больших членов.
    with localcontext() as context:
        context.prec = int(t * 0.435) + max(
            30, int(-log10(eps)) + 20
        )
        argument = Decimal(str(x)) ** 2
        tolerance = Decimal(str(eps))
        term = Decimal(1)
        total = term
        n = 0
        while abs(term) >= tolerance:
            n += 1
            term *= -argument / n
            total += term
        return float(max(Decimal(0), total)), n + 1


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
        eps = float(input("Eps = "))
        xs = list(arguments(xb, xe, dx))
        series(xb, eps)
        print("exp(-x^2); Eps={0:g}".format(eps))
        print("       X             Y       Число членов")
        for x in xs:
            y, count = series(x, eps)
            print(
                "{0:9.4f} {1:13.8f} {2:12d}".format(
                    x, y, count
                )
            )
    except ValueError as error:
        print("Ошибка:", error)


if __name__ == "__main__":
    main()
