from math import cos, isfinite, sin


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


def main():
    try:
        a = float(input("Введите alpha (радианы): "))
        b = float(input("Введите beta (радианы): "))
        z1, z2 = calculate(a, b)
        print(
            "alpha = {0:.2f} beta = {1:.2f}".format(a, b)
        )
        print("z1 = {0:.6f}\nz2 = {1:.6f}".format(z1, z2))
    except ValueError as error:
        print("Ошибка:", error)


if __name__ == "__main__":
    main()
