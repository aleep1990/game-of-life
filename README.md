# Game of Life

Conway's Game of Life (B3/S23) in pure Python — standard library only.
Two implementations of the same step logic:

- a **readable sparse engine** (`game_of_life/`) with pattern parsers
  (RLE and plaintext `.cells`), bounded/toroidal grids, and a small
  built-in pattern library;
- a **code-golfed one-file version** (`golf.py`, 149 bytes) that the
  test suite proves equivalent to the readable engine.

Live cells are a set of `(x, y)` tuples, so memory and per-generation
work scale with the number of live cells, not the grid size.

## Rules

Each generation, every cell counts its eight neighbors:

- a dead cell with exactly **3** live neighbors is born;
- a live cell with **2 or 3** live neighbors survives;
- everything else dies or stays dead.

## Usage

```bash
# Evolve a built-in pattern and print a picture
python3 -m game_of_life --pattern glider -n 4

# Evolve a pattern file (RLE or .cells, by extension)
python3 -m game_of_life patterns/glider.rle -n 100 --rle
python3 -m game_of_life patterns/lwss.cells -n 50 --toroidal 40x40
```

Library API:

```python
from game_of_life import Life, load_pattern, parse_rle, to_rle

life = Life(load_pattern("gosper-glider-gun"))
life.run(300)
print(life.population, life.bounding_box())
print(to_rle(life.cells))

# Bounded grid, or a torus that wraps at the edges:
life = Life(load_pattern("glider"), width=20, height=20)
life = Life(load_pattern("glider"), width=5, height=5, toroidal=True)
```

Built-in patterns (`load_pattern(name)`): `glider`, `lwss` (lightweight
spaceship), `pulsar` (period 3), `diehard` (vanishes at generation
130), `gosper-glider-gun` (emits a glider every 30 generations), and
`r-pentomino`.

## Pattern formats

**RLE** — the interchange format used by Life tools. Comment lines
start with `#`, an optional header gives size and rule, and the body is
run counts with `b` (dead), `o` (live), `$` (next row), `!` (end):

```
#N Glider
x = 3, y = 3, rule = B3/S23
bob$2bo$3o!
```

`parse_rle` accepts multi-digit counts and counted row skips (`3$`),
and rejects rules other than B3/S23. `to_rle` serializes back,
normalized to the bounding box; it round-trips through `parse_rle`
(up to translation).

**Plaintext (.cells)** — `!` comment lines, `.` dead, `O` live:

```
!Name: Lightweight spaceship
.O..O
O....
O...O
OOOO.
```

## The golfed version: 149 bytes

`golf.py` is the whole engine in two lines:

```python
from collections import*
s=lambda c:{p for p,k in Counter((x+i,y+j)for x,y in c for i in(-1,0,1)for j in(-1,0,1)).items()if k==3 or p in c and k==4}
```

`s(cells)` takes a set of `(x, y)` live cells and returns the next
generation's set. Techniques used:

- **Count the cell itself.** The generator walks the full 3x3 block
  around each live cell, self included. A dead cell is then born at
  count exactly 3, and a live cell survives at count 3 or 4
  (2–3 neighbors plus itself) — so the rule collapses to
  `k==3 or p in c and k==4`, with no separate neighbor-exclusion test.
- **`Counter` over a generator** does all the bookkeeping; the set
  comprehension filters its items in one expression.
- **Star import** (`from collections import*`) is shorter than naming
  `Counter` in an alias once the name is used at full length.
- A `lambda` assigned to a one-letter name, no spaces where the
  tokenizer doesn't need them, and no trailing anything.

Equivalence is not eyeballed: the tests run the golfed step against
the readable engine for 60 generations on every built-in pattern and
40 generations on 30 seeded random soups, comparing cell sets every
generation.

## Benchmark

`python3 benchmark.py` evolves a seeded random soup — 200x200 cells at
20% density, 7,971 live cells — for 200 generations, best of 3 runs,
and asserts both implementations finish on identical cell sets
(final population 3,427). Measured on a small shared VM
(~1.5 CPU, Python 3.12.3), so treat the absolute numbers as
conservative:

| Implementation | Time (200 gens) | Generations/s |
|---|---|---|
| Readable engine | 3.64 s | 55 |
| Golfed step | 2.29 s | 87 |

The golfed version is faster here, not just shorter: it skips the
readable engine's per-cell bounds normalization and membership
bookkeeping. The readable engine is the one to use when you want
toroidal/bounded grids, parsers, or code you can maintain.

## Tests

```bash
python3 -m unittest test_game_of_life -v
```

24 tests: still lifes and oscillators, glider/LWSS translation,
pulsar period 3, diehard vanishing at generation 130, Gosper gun
emitting a glider every 30 generations, bounded clipping, toroidal
wrap-around, RLE/plaintext parsing and round-trips, and
golf-vs-readable equivalence on patterns and random soups.

## License

MIT — see [LICENSE](LICENSE).
