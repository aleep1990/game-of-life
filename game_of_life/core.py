"""Sparse Conway's Game of Life engine (B3/S23), standard library only.

Live cells are stored as a set of ``(x, y)`` tuples, so memory and
per-generation work scale with the number of live cells, not with the
size of the grid.  The grid is unbounded by default; pass ``width`` and
``height`` for a bounded grid, and ``toroidal=True`` to wrap edges
(a torus requires both dimensions).
"""

from collections import Counter

Cell = tuple[int, int]

_NEIGHBOR_OFFSETS = tuple(
    (dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy
)


class Life:
    """A Game of Life universe holding a sparse set of live cells."""

    def __init__(
        self,
        cells=(),
        width: int | None = None,
        height: int | None = None,
        toroidal: bool = False,
    ) -> None:
        if toroidal and (width is None or height is None):
            raise ValueError("toroidal grids require both width and height")
        if (width is None) != (height is None):
            raise ValueError("width and height must be given together")
        if width is not None and (width <= 0 or height <= 0):
            raise ValueError("width and height must be positive")
        self.width = width
        self.height = height
        self.toroidal = toroidal
        self.cells: set[Cell] = {self._normalize(c) for c in cells}
        self.generation = 0

    # -- basics ---------------------------------------------------------

    @property
    def population(self) -> int:
        return len(self.cells)

    def bounding_box(self) -> tuple[int, int, int, int] | None:
        """(min_x, min_y, max_x, max_y) of live cells, or None if empty."""
        if not self.cells:
            return None
        xs = [x for x, _ in self.cells]
        ys = [y for _, y in self.cells]
        return min(xs), min(ys), max(xs), max(ys)

    def _normalize(self, cell: Cell) -> Cell:
        x, y = cell
        if self.toroidal:
            return x % self.width, y % self.height
        return x, y

    def _inside(self, cell: Cell) -> bool:
        if self.width is None:
            return True
        x, y = cell
        return 0 <= x < self.width and 0 <= y < self.height

    # -- evolution --------------------------------------------------------

    def step(self) -> "Life":
        """Advance one generation in place; returns self for chaining."""
        counts: Counter[Cell] = Counter()
        for x, y in self.cells:
            for dx, dy in _NEIGHBOR_OFFSETS:
                counts[self._normalize((x + dx, y + dy))] += 1
        self.cells = {
            cell
            for cell, n in counts.items()
            if (n == 3 or (n == 2 and cell in self.cells)) and self._inside(cell)
        }
        self.generation += 1
        return self

    def run(self, generations: int) -> "Life":
        """Advance ``generations`` generations in place; returns self."""
        if generations < 0:
            raise ValueError("generations must be >= 0")
        for _ in range(generations):
            self.step()
        return self

    # -- rendering ----------------------------------------------------------

    def render(self, pad: int = 1) -> str:
        """Plaintext picture ('O' live, '.' dead) of the bounding box."""
        box = self.bounding_box()
        if box is None:
            return ""
        min_x, min_y, max_x, max_y = box
        rows = []
        for y in range(min_y - pad, max_y + pad + 1):
            rows.append(
                "".join(
                    "O" if (x, y) in self.cells else "."
                    for x in range(min_x - pad, max_x + pad + 1)
                )
            )
        return "\n".join(rows)

    def __eq__(self, other) -> bool:
        return isinstance(other, Life) and self.cells == other.cells

    def __repr__(self) -> str:
        return f"Life(population={self.population}, generation={self.generation})"
