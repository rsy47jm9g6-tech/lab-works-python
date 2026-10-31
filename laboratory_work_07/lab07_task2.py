from math import floor, isfinite, log10, pi
from random import Random
import turtle as tr

R1 = 3
R2 = 4
POINTS = 10000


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


def monte_carlo(r1, r2, count=10000, seed_value=None):
    hit(0, 0, r1, r2)
    if not 1 <= count <= 10000:
        raise ValueError(
            "Число испытаний должно быть от 1 до 10000."
        )
    radius = r2
    rng = Random(seed_value)
    points = []
    inside = 0
    for _ in range(count):
        x = rng.uniform(-radius, radius)
        y = rng.uniform(-radius, radius)
        ok = hit(x, y, r1, r2)
        inside += int(ok)
        points.append((x, y, ok))
    estimated = 4 * radius * radius * inside / count
    exact = pi * r2 * r2 / 4
    error = abs(estimated - exact) / exact * 100
    return points, estimated, exact, error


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


def draw(points, area, exact, error, radius):
    title = "Монте-Карло: вариант 13"
    summary = (
        "N={0}; S={1:.5f}; Sточн={2:.5f}; ошибка={3:.3f}%"
        .format(len(points), area, exact, error)
    )
    print(summary)
    screen = tr.Screen()
    screen.setup(width=0.88, height=0.88)
    screen.title(title)
    screen.tracer(0, 0)
    bounds = (-radius, -radius, radius, radius)
    xmin, xmax = -radius * 1.24, radius * 1.24
    ymin, ymax = -radius * 1.36, radius * 1.56
    ratio = screen.window_width() / screen.window_height()
    cx, cy = (xmin + xmax) / 2, (ymin + ymax) / 2
    half_height = max(
        (ymax - ymin) / 2, (xmax - xmin) / (2 * ratio)
    )
    xmin, xmax = (
        cx - half_height * ratio,
        cx + half_height * ratio,
    )
    ymin, ymax = cy - half_height, cy + half_height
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
    for x, y, inside in points:
        if inside:
            pen.goto(x, y)
            pen.dot(2, "#176b45")
    pen.goto(
        (xmin + xmax) / 2, ymin + (ymax - ymin) * 0.02
    )
    pen.write(
        summary,
        align="center",
        font=("Arial", 10, "normal"),
    )
    screen.update()
    screen.mainloop()


def main():
    try:
        points, area, exact, error = monte_carlo(
            R1, R2, POINTS
        )
        draw(points, area, exact, error, R2)
    except (ValueError, tr.Terminator) as error:
        print("Ошибка:", error)


if __name__ == "__main__":
    main()
