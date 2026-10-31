from math import isfinite
from random import Random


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


def shots(r1, r2, count=10, seed_value=None):
    hit(0, 0, r1, r2)
    rng = Random(seed_value)
    radius = r2
    result = []
    for _ in range(count):
        x = rng.uniform(-radius, radius)
        y = rng.uniform(-radius, radius)
        result.append((x, y, hit(x, y, r1, r2)))
    return result


def main():
    try:
        r1 = float(input("R1 = "))
        r2 = float(input("R2 = "))
        print("Десять случайных выстрелов")
        print("  N       X         Y       Результат")
        for i, (x, y, ok) in enumerate(shots(r1, r2), 1):
            print(
                "{0:3d} {1:9.4f} {2:9.4f}   {3}".format(
                    i,
                    x,
                    y,
                    "Попадает" if ok else "Не попадает",
                )
            )
    except ValueError as error:
        print("Ошибка:", error)


if __name__ == "__main__":
    main()
