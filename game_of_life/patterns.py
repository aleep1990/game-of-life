"""Pattern parsers (RLE and plaintext .cells) plus a small pattern library.

RLE is the interchange format used by Life tools: optional ``#`` comment
lines, an optional header (``x = 3, y = 3, rule = B3/S23``), then a body
of run counts with ``b`` (dead), ``o`` (live), ``$`` (next row) and ``!``
(end).  Plaintext (.cells) uses ``!`` comment lines and rows of ``.`` /
``O`` characters.
"""

import re

from .core import Cell

_HEADER_RE = re.compile(r"x\s*=\s*(\d+)\s*,\s*y\s*=\s*(\d+)(?:\s*,\s*rule\s*=\s*(\S+))?")
_TOKEN_RE = re.compile(r"(\d*)([bo$!])")


def parse_rle(text: str) -> set[Cell]:
    """Parse RLE text into a set of live cells with origin at (0, 0)."""
    body_lines = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        header = _HEADER_RE.match(line)
        if header:
            rule = header.group(3)
            if rule and rule.upper().replace("/", "") not in ("B3S23", "23/3"):
                raise ValueError(f"unsupported rule: {rule}")
            continue
        body_lines.append(line)

    cells: set[Cell] = set()
    x = y = 0
    for count_s, tag in _TOKEN_RE.findall("".join(body_lines)):
        count = int(count_s) if count_s else 1
        if tag == "b":
            x += count
        elif tag == "o":
            cells.update((x + i, y) for i in range(count))
            x += count
        elif tag == "$":
            y += count
            x = 0
        elif tag == "!":
            break
    return cells


def to_rle(cells: set[Cell]) -> str:
    """Serialize live cells to RLE, normalized so the bounding box
    starts at (0, 0).  Round-trips through :func:`parse_rle` up to
    translation."""
    if not cells:
        return "x = 0, y = 0, rule = B3/S23\n!\n"
    min_x = min(x for x, _ in cells)
    min_y = min(y for _, y in cells)
    max_x = max(x for x, _ in cells)
    max_y = max(y for _, y in cells)

    rows = []
    for y in range(min_y, max_y + 1):
        row = "".join("o" if (x, y) in cells else "b" for x in range(min_x, max_x + 1))
        rows.append(row.rstrip("b"))
    # Collapse runs of empty rows into counted '$' separators.
    body_parts: list[str] = []
    empty = 0
    for i, row in enumerate(rows):
        if i:
            empty += 1
            if row:
                body_parts.append(f"{empty}$" if empty > 1 else "$")
                empty = 0
        if row:
            body_parts.append(_run_length_encode(row))
    body = "".join(body_parts) + "!"
    width = max_x - min_x + 1
    height = max_y - min_y + 1
    return f"x = {width}, y = {height}, rule = B3/S23\n{body}\n"


def _run_length_encode(row: str) -> str:
    parts = []
    run_char, run_len = row[0], 1
    for ch in row[1:]:
        if ch == run_char:
            run_len += 1
        else:
            parts.append(f"{run_len if run_len > 1 else ''}{run_char}")
            run_char, run_len = ch, 1
    parts.append(f"{run_len if run_len > 1 else ''}{run_char}")
    return "".join(parts)


def parse_plaintext(text: str) -> set[Cell]:
    """Parse plaintext (.cells) format: '!' comments, '.' dead, 'O' live."""
    cells: set[Cell] = set()
    y = 0
    for line in text.splitlines():
        if line.startswith("!"):
            continue
        for x, ch in enumerate(line.rstrip()):
            if ch in "Oo*":
                cells.add((x, y))
            elif ch != ".":
                raise ValueError(f"unexpected character in plaintext: {ch!r}")
        y += 1
    return cells


# A small library of classic patterns, in RLE.
PATTERNS: dict[str, str] = {
    "glider": "x = 3, y = 3, rule = B3/S23\nbob$2bo$3o!\n",
    "lwss": "x = 5, y = 4, rule = B3/S23\nbo2bo$o$o3bo$4o!\n",
    "pulsar": (
        "x = 13, y = 13, rule = B3/S23\n"
        "2b3o3b3o2b2$o4bobo4bo$o4bobo4bo$o4bobo4bo$2b3o3b3o2b2$"
        "2b3o3b3o2b$o4bobo4bo$o4bobo4bo$o4bobo4bo2$2b3o3b3o!\n"
    ),
    "diehard": "x = 8, y = 3, rule = B3/S23\n6bo$2o$bo3b3o!\n",
    "gosper-glider-gun": (
        "x = 36, y = 9, rule = B3/S23\n"
        "24bo$22bobo$12b2o6b2o12b2o$11bo3bo4b2o12b2o$"
        "2o8bo5bo3b2o$2o8bo3bob2o4bobo$10bo5bo7bo$11bo3bo$12b2o!\n"
    ),
    "r-pentomino": "x = 3, y = 3, rule = B3/S23\nb2o$2o$bo!\n",
}


def load_pattern(name: str) -> set[Cell]:
    """Live cells for a built-in pattern by name (see PATTERNS)."""
    return parse_rle(PATTERNS[name])
