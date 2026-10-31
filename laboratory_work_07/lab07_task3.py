from decimal import Decimal, localcontext
from math import floor, isfinite, log10
import turtle as tr

XMIN = -3
XMAX = 3
STEP = 0.02
EPS = 0.001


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


def curve_points(xmin, xmax, step, eps):
    if not all(
        isfinite(x) for x in (xmin, xmax, step, eps)
    ):
        raise ValueError(
            "Параметры должны быть конечными числами."
        )
    if xmin >= xmax or step <= 0:
        raise ValueError(
            "Нужны Xmin < Xmax и положительный шаг."
        )
    if not 0 < eps <= 0.001:
        raise ValueError(
            "Для графика ряда нужно 0 < Eps <= 0.001."
        )
    count = (xmax - xmin) / step
    if not isfinite(count) or count > 10000:
        raise ValueError(
            "Допускается не более 10001 точки графика."
        )
    xs = [
        xmin + i * step for i in range(int(count) + 1)
    ] + [xmax]
    return [
        (x, series(x, eps)[0]) for x in sorted(set(xs))
    ]


def tick_step(span):
    power = 10 ** floor(log10(span / 7))
    for factor in (1, 2, 5, 10):
        if span / (factor * power) <= 8:
            return factor * power
    return power


def draw_axes(pen, bounds):
    xmin, ymin, xmax, ymax = bounds
    xzero = min(max(0, xmin), xmax)
    yzero = min(max(0, ymin), ymax)
    pen.color("black")
    for start, end in (
        ((xmin, yzero), (xmax, yzero)),
        ((xzero, ymin), (xzero, ymax)),
    ):
        pen.penup()
        pen.goto(start)
        pen.pendown()
        pen.goto(end)
    pen.penup()
    dx, dy = (xmax - xmin) / 100, (ymax - ymin) / 100
    for axis, low, high in (
        (0, xmin, xmax),
        (1, ymin, ymax),
    ):
        step = tick_step(high - low)
        value = (floor(low / step) + 1) * step
        while value < high - step / 3:
            if axis == 0:
                pen.goto(value, yzero - dy)
                pen.pendown()
                pen.goto(value, yzero + dy)
                pen.penup()
                pen.goto(value, yzero - 4 * dy)
            else:
                pen.goto(xzero - dx, value)
                pen.pendown()
                pen.goto(xzero + dx, value)
                pen.penup()
                pen.goto(xzero + 2 * dx, value)
            pen.write(
                "{0:g}".format(value),
                font=("Arial", 10, "normal"),
            )
            value += step
    pen.goto(xmax - 3 * dx, yzero + 2 * dy)
    pen.write("X", font=("Arial", 12, "bold"))
    pen.goto(xzero + 2 * dx, ymax - 4 * dy)
    pen.write("Y", font=("Arial", 12, "bold"))


def draw(points, title, summary=""):
    xs, ys = zip(*points)
    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)
    if ymin == ymax:
        pad = max(1.0, abs(ymin) * 0.1)
        ymin, ymax = ymin - pad, ymax + pad
    bounds = (xmin, ymin, xmax, ymax)
    width, height = xmax - xmin, ymax - ymin
    xmin, xmax = xmin - width * 0.12, xmax + width * 0.12
    ymin, ymax = (
        ymin - height * 0.18,
        ymax + height * 0.28,
    )
    screen = tr.Screen()
    screen.setup(width=0.88, height=0.88)
    screen.title(title)
    screen.tracer(0, 0)
    screen.setworldcoordinates(xmin, ymin, xmax, ymax)
    pen = tr.Turtle(visible=False)
    pen.speed(0)
    draw_axes(pen, bounds)
    pen.penup()
    pen.goto(
        (xmin + xmax) / 2, ymax - (ymax - ymin) * 0.06
    )
    pen.write(
        title, align="center", font=("Arial", 14, "bold")
    )
    pen.color("#176b45")
    pen.width(2)
    for x, y in points:
        pen.goto(x, y)
        pen.pendown()
    pen.penup()
    if summary:
        pen.goto(
            (xmin + xmax) / 2, ymin + (ymax - ymin) * 0.02
        )
        pen.write(
            summary,
            align="center",
            font=("Arial", 11, "normal"),
        )
    screen.update()
    screen.mainloop()


def main():
    try:
        points = curve_points(XMIN, XMAX, STEP, EPS)
        summary = "Eps={0:g}".format(EPS)
        draw(points, "Ряд Тейлора: вариант 13", summary)
    except (ValueError, tr.Terminator) as error:
        print("Ошибка:", error)


if __name__ == "__main__":
    main()
