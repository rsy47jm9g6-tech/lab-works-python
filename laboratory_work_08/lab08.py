import math
import sys
from pathlib import Path

SECTORS = 6
COLORS = ("#4e79a7", "#f28e2b", "#e15759", "#76b7b2", "#59a14f", "#edc949")
DATA_FILE = Path(__file__).with_name("data.txt")


def read_data(path=None):
    file = Path(path) if path is not None else DATA_FILE
    sections = []
    current = None
    for raw in file.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#"):
            if current is not None:
                sections.append(current)
            current = {
                "title": line.lstrip("#").strip(),
                "names": [],
                "percents": [],
            }
            continue
        if current is None:
            raise ValueError("строка данных до заголовка диаграммы")
        if ";" not in line:
            raise ValueError(f"неверная строка данных: {line!r}")
        name, value = line.rsplit(";", 1)
        try:
            percent = float(value.strip().replace(",", "."))
        except ValueError as error:
            raise ValueError(f"неверная доля в строке: {line!r}") from error
        current["names"].append(name.strip())
        current["percents"].append(percent)
    if current is not None:
        sections.append(current)
    if len(sections) != 2:
        raise ValueError("в файле должно быть ровно две диаграммы")
    for section in sections:
        if (
            len(section["percents"]) != SECTORS
            or len(section["names"]) != SECTORS
        ):
            raise ValueError(
                f"в диаграмме {section['title']!r} должно быть {SECTORS} секторов"
            )
        if any(not math.isfinite(percent) or percent <= 0
               for percent in section["percents"]):
            raise ValueError("доли секторов должны быть положительными")
        total = sum(section["percents"])
        if abs(total - 100.0) > 1e-6:
            raise ValueError(
                f"сумма долей диаграммы {section['title']!r} равна {total:g}, а не 100"
            )
    return sections


def draw_pie(canvas, cx, cy, radius, sectors, percents, names):
    if sectors <= 0 or radius <= 0:
        raise ValueError("количество секторов и радиус должны быть положительными")
    if len(percents) < sectors or len(names) < sectors:
        raise ValueError("недостаточно данных для секторов")
    total = sum(percents[:sectors])
    if total <= 0:
        raise ValueError("сумма долей должна быть положительной")
    start = 90.0
    for index in range(sectors):
        percent = percents[index]
        extent = -360.0 * percent / total
        color = COLORS[index % len(COLORS)]
        canvas.create_arc(
            cx - radius,
            cy - radius,
            cx + radius,
            cy + radius,
            start=start,
            extent=extent,
            fill=color,
            outline="white",
            width=2,
        )
        label_x = cx - radius
        label_y = cy + radius + 16 + index * 21
        canvas.create_rectangle(
            label_x, label_y - 5, label_x + 10, label_y + 5,
            fill=color, outline="",
        )
        canvas.create_text(
            label_x + 16,
            label_y,
            text=f"{names[index]} — {percent:g}%",
            anchor="w",
            fill="#222222",
            font=("Helvetica", 12),
        )
        start += extent


def run_gui(sections):
    import tkinter as tk

    root = tk.Tk()
    root.title("Секторные диаграммы")
    screen_w = root.winfo_screenwidth()
    screen_h = root.winfo_screenheight()
    width = int(screen_w * 0.9)
    height = int(screen_h * 0.85)
    root.geometry(
        f"{width}x{height}+{(screen_w - width) // 2}+{(screen_h - height) // 2}"
    )
    root.minsize(640, 420)
    canvas = tk.Canvas(root, bg="white", highlightthickness=0)
    canvas.pack(fill="both", expand=True)

    def redraw(event=None):
        width_now = event.width if event is not None else canvas.winfo_width()
        height_now = event.height if event is not None else canvas.winfo_height()
        if width_now < 10 or height_now < 10:
            return
        canvas.delete("all")
        title_y = height_now * 0.07
        center_y = height_now * 0.32
        radius = min(width_now * 0.16, height_now * 0.22)
        centers = (width_now * 0.25, width_now * 0.75)
        title_font = ("Helvetica", max(11, int(height_now * 0.022)), "bold")
        for section, center_x in zip(sections, centers):
            canvas.create_text(
                center_x,
                title_y,
                text=section["title"],
                font=title_font,
                fill="#222222",
            )
            draw_pie(
                canvas,
                center_x,
                center_y,
                radius,
                SECTORS,
                section["percents"],
                section["names"],
            )

    canvas.bind("<Configure>", redraw)
    root.after(50, redraw)
    root.mainloop()


def dump(sections):
    for section in sections:
        total = sum(section["percents"])
        print(f"{section['title']}: сумма {total:g}%")
        for name, percent in zip(section["names"], section["percents"]):
            print(f"  {name}: {percent:g}% ({percent / total * 360:g}°)")


def main():
    data_path = None
    dump_only = False
    args = sys.argv[1:]
    index = 0
    while index < len(args):
        argument = args[index]
        if argument in ("--dump", "-d"):
            dump_only = True
            index += 1
        elif argument == "--data" and index + 1 < len(args):
            data_path = args[index + 1]
            index += 2
        elif argument in ("--help", "-h"):
            print("Использование: python3 lab08.py [--data ФАЙЛ] [--dump]")
            return 0
        else:
            data_path = argument
            index += 1
    try:
        sections = read_data(data_path)
    except (OSError, ValueError) as error:
        print(f"Ошибка данных: {error}", file=sys.stderr)
        return 1
    if dump_only:
        dump(sections)
        return 0
    try:
        run_gui(sections)
    except ImportError as error:
        print(f"Tkinter недоступен: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
