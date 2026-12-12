"""Benchmark: readable engine vs golfed step on a random soup.

    python3 benchmark.py

Soup: 200x200 cells at 20% density (seeded, ~8,000 live cells),
evolved 200 generations, best of 3 runs each.  Both implementations
must finish on identical cell sets or the benchmark fails loudly.
"""

import random
import time

from game_of_life import Life
from golf import s as golf_step

SIZE = 200
DENSITY = 0.20
GENERATIONS = 200
REPEATS = 3


def make_soup() -> set[tuple[int, int]]:
    rng = random.Random(20261210)
    return {
        (x, y)
        for x in range(SIZE)
        for y in range(SIZE)
        if rng.random() < DENSITY
    }


def bench(fn) -> float:
    best = float("inf")
    for _ in range(REPEATS):
        start = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - start)
    return best


def main() -> None:
    soup = make_soup()
    print(f"soup: {SIZE}x{SIZE}, density {DENSITY:.0%}, "
          f"{len(soup):,} live cells, {GENERATIONS} generations, "
          f"best of {REPEATS}")

    readable_result: set = set()

    def run_readable():
        nonlocal readable_result
        readable_result = Life(soup).run(GENERATIONS).cells

    golf_result: set = set()

    def run_golf():
        nonlocal golf_result
        cells = soup
        for _ in range(GENERATIONS):
            cells = golf_step(cells)
        golf_result = cells

    t_readable = bench(run_readable)
    t_golf = bench(run_golf)

    assert readable_result == golf_result, "implementations diverged!"
    print(f"final population: {len(readable_result):,} (identical for both)")
    print(f"readable engine: {t_readable:.2f}s  "
          f"({GENERATIONS / t_readable:,.0f} generations/s)")
    print(f"golfed step:     {t_golf:.2f}s  "
          f"({GENERATIONS / t_golf:,.0f} generations/s)")


if __name__ == "__main__":
    main()
