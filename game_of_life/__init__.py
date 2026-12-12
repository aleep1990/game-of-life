"""Conway's Game of Life: sparse engine, pattern parsers, pattern library."""

from .core import Cell, Life
from .patterns import PATTERNS, load_pattern, parse_plaintext, parse_rle, to_rle

__all__ = [
    "Cell",
    "Life",
    "PATTERNS",
    "load_pattern",
    "parse_plaintext",
    "parse_rle",
    "to_rle",
]
