from math import isfinite


def hit(x, y, r1, r2):
    if not all(
        isfinite(value) for value in (x, y, r1, r2)
    ):
        raise ValueError(
            "Все значения должны быть конечными числами."
        )
    if not 0 < r1 < r2:
        raise ValueError(
            "Радиусы должны удовлетворять 0 < R1 < R2."
        )
    d2 = x * x + y * y
    sector = x <= 0 and y >= 0 and d2 <= r1 * r1
    ring = x >= 0 and y <= 0 and r1 * r1 <= d2 <= r2 * r2
    return sector or ring


def main():
    try:
        r1 = float(input("R1 = "))
        r2 = float(input("R2 = "))
        x = float(input("X = "))
        y = float(input("Y = "))
        result = (
            "попадает"
            if hit(x, y, r1, r2)
            else "не попадает"
        )
        print(
            "Точка ({0:.2f}; {1:.2f}) {2} в область."
            .format(x, y, result)
        )
    except ValueError as error:
        print("Ошибка:", error)


if __name__ == "__main__":
    main()
