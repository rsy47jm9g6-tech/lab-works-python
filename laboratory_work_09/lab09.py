import re
import sys
from pathlib import Path

DEMO = (
    "Сегодня 23.10.2026 в 14:58 и 09.05.25 в 07.05; "
    "температура -12 градусов, цена 3.14 рубля и .5 доллара, всего 100 штук; "
    "ВМК МГТУ abc123 а1б2 WORD внутри аааБББввв, Яблоко apple, арбуз Улитка 7"
)

PATTERNS = [
    ("дата", r"\b(?:0[1-9]|[12]\d|3[01])\.(?:0[1-9]|1[0-2])\.(?:\d{4}|\d{2})\b"),
    ("время", r"(?<![\w.])(?:[01]\d|2[0-3])[:.][0-5]\d(?!\w|[:.]\d)"),
    ("целое число", r"(?<![\w.])[+-]?\d+(?!\w|\.\d)"),
    ("вещественное число", r"(?<![\w.])[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?![\w.])"),
    ("натуральные числа", r"\d*[1-9]\d*"),
    ("слова капсом", r"(?<![А-ЯЁA-Z])[А-ЯЁA-Z]{2,}(?![А-ЯЁA-Z])"),
    ("слова с русской буквой и цифрой после неё", r"\b\w*[А-Яа-яЁё]\w*\d\w*\b"),
    ("слова с большой русской или латинской буквы", r"\b[А-ЯЁA-Z]\w*"),
    ("слова с гласной", r"\b[АЕЁИОУЫЭЮЯаеёиоуыэюяAEIOUaeiou]\w*"),
]


def main():
    if len(sys.argv) > 1:
        first = Path(sys.argv[1])
        if first.is_file():
            text = first.read_text(encoding="utf-8")
        else:
            text = " ".join(sys.argv[1:])
    elif not sys.stdin.isatty():
        text = sys.stdin.read()
    else:
        text = DEMO

    if not text.strip():
        text = DEMO

    numbers_text = text
    for _, pattern in PATTERNS[:2]:
        numbers_text = re.sub(pattern, lambda match: " " * len(match[0]), numbers_text)
    for name, pattern in PATTERNS:
        source = numbers_text if name in ("целое число", "вещественное число") else text
        print(f"{name}: {re.findall(pattern, source)}")


if __name__ == "__main__":
    main()
