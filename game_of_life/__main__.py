"""CLI: evolve a pattern file (or built-in pattern) and print the result.

Examples:
    python3 -m game_of_life --pattern glider --generations 4
    python3 -m game_of_life patterns/glider.rle -n 100 --rle
    python3 -m game_of_life soup.cells -n 50 --toroidal 40x40
"""

import argparse
import sys
from pathlib import Path

from .core import Life
from .patterns import PATTERNS, load_pattern, parse_plaintext, parse_rle, to_rle


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Conway's Game of Life")
    parser.add_argument("file", nargs="?", help="pattern file (.rle or .cells)")
    parser.add_argument(
        "--pattern", choices=sorted(PATTERNS), help="built-in pattern name"
    )
    parser.add_argument("-n", "--generations", type=int, default=1)
    parser.add_argument(
        "--toroidal",
        metavar="WxH",
        help="wrap edges on a W-by-H torus (e.g. 40x40)",
    )
    parser.add_argument("--rle", action="store_true", help="print RLE instead of a picture")
    args = parser.parse_args(argv)

    if bool(args.file) == bool(args.pattern):
        parser.error("give exactly one of FILE or --pattern")

    if args.pattern:
        cells = load_pattern(args.pattern)
    else:
        text = Path(args.file).read_text(encoding="utf-8")
        cells = (
            parse_plaintext(text)
            if args.file.endswith(".cells")
            else parse_rle(text)
        )

    width = height = None
    if args.toroidal:
        w, _, h = args.toroidal.partition("x")
        width, height = int(w), int(h)

    life = Life(cells, width=width, height=height, toroidal=bool(args.toroidal))
    life.run(args.generations)
    print(
        f"generation {life.generation}, population {life.population}",
        file=sys.stderr,
    )
    print(to_rle(life.cells) if args.rle else life.render())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
