from dataclasses import dataclass

KW = "KW"
ID = "ID"
INT = "INT"
FLOAT = "FLOAT"
STR = "STR"
OP = "OP"
SEP = "SEP"
EOF = "EOF"

KEYWORDS = {
    "если",
    "иначе",
    "пока",
    "возврат",
    "функция",
    "истина",
    "ложь",
    "программа",
}


@dataclass
class Token:
    type: str
    value: str
    line: int
    col: int

    def __repr__(self):
        return f"{self.type}({self.value!r}) [{self.line}:{self.col}]"
