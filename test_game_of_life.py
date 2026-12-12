"""Tests for the readable engine, parsers, and the golfed step function."""

import random
import unittest
from pathlib import Path

from game_of_life import Life, load_pattern, parse_plaintext, parse_rle, to_rle
from golf import s as golf_step

HERE = Path(__file__).parent


def translated(cells, dx, dy):
    return {(x + dx, y + dy) for x, y in cells}


class EngineTests(unittest.TestCase):
    def test_block_is_still_life(self):
        block = {(0, 0), (1, 0), (0, 1), (1, 1)}
        self.assertEqual(Life(block).run(10).cells, block)

    def test_blinker_period_two(self):
        blinker = {(0, 1), (1, 1), (2, 1)}
        life = Life(blinker)
        life.step()
        self.assertEqual(life.cells, {(1, 0), (1, 1), (1, 2)})
        life.step()
        self.assertEqual(life.cells, blinker)

    def test_glider_translates_diagonally(self):
        glider = load_pattern("glider")
        self.assertEqual(Life(glider).run(4).cells, translated(glider, 1, 1))

    def test_lwss_translates_horizontally(self):
        lwss = load_pattern("lwss")
        moved = Life(lwss).run(4).cells
        self.assertEqual(len(moved), 9)
        self.assertIn(moved, [translated(lwss, 2, 0), translated(lwss, -2, 0)])

    def test_pulsar_period_three(self):
        pulsar = load_pattern("pulsar")
        life = Life(pulsar)
        life.step()
        self.assertNotEqual(life.cells, pulsar)
        life.run(2)
        self.assertEqual(life.cells, pulsar)

    def test_diehard_vanishes_at_130(self):
        life = Life(load_pattern("diehard"))
        life.run(129)
        self.assertGreater(life.population, 0)
        life.step()
        self.assertEqual(life.population, 0)

    def test_gosper_gun_emits_glider_every_30(self):
        gun = load_pattern("gosper-glider-gun")
        life = Life(gun)
        life.run(30)
        self.assertEqual(life.population, len(gun) + 5)
        self.assertTrue(gun <= life.cells)
        life.run(30)
        self.assertEqual(life.population, len(gun) + 10)

    def test_empty_stays_empty(self):
        self.assertEqual(Life().run(5).population, 0)
        self.assertIsNone(Life().bounding_box())
        self.assertEqual(Life().render(), "")

    def test_generation_counter_and_negative_run(self):
        life = Life(load_pattern("glider")).run(7)
        self.assertEqual(life.generation, 7)
        with self.assertRaises(ValueError):
            life.run(-1)

    def test_bounded_grid_clips_births(self):
        # Vertical blinker against the left wall of a 3x3 box loses the
        # cell that would be born at x = -1.
        life = Life({(0, 0), (0, 1), (0, 2)}, width=3, height=3)
        life.step()
        self.assertEqual(life.cells, {(0, 1), (1, 1)})

    def test_toroidal_wraps(self):
        # A glider on a 5x5 torus returns to its start after 20 gens
        # (4 gens per diagonal step, 5 steps to wrap around).
        glider = load_pattern("glider")
        life = Life(glider, width=5, height=5, toroidal=True)
        life.run(20)
        self.assertEqual(life.cells, glider)

    def test_toroidal_requires_dimensions(self):
        with self.assertRaises(ValueError):
            Life(toroidal=True)
        with self.assertRaises(ValueError):
            Life(width=5)


class ParserTests(unittest.TestCase):
    def test_rle_with_header_and_comments(self):
        cells = parse_rle("#N Glider\nx = 3, y = 3, rule = B3/S23\nbob$2bo$3o!\n")
        self.assertEqual(cells, {(1, 0), (2, 1), (0, 2), (1, 2), (2, 2)})

    def test_rle_multidigit_counts_and_row_skips(self):
        cells = parse_rle("12o3$bo!")
        self.assertEqual(len(cells), 13)
        self.assertIn((1, 3), cells)

    def test_rle_rejects_other_rules(self):
        with self.assertRaises(ValueError):
            parse_rle("x = 1, y = 1, rule = B36/S23\no!")

    def test_rle_round_trip_all_patterns(self):
        for name in ("glider", "lwss", "pulsar", "diehard",
                     "gosper-glider-gun", "r-pentomino"):
            cells = load_pattern(name)
            self.assertEqual(parse_rle(to_rle(cells)), cells, name)

    def test_rle_round_trip_translated(self):
        cells = translated(load_pattern("glider"), 40, -17)
        self.assertEqual(
            parse_rle(to_rle(cells)), load_pattern("glider")
        )

    def test_plaintext(self):
        cells = parse_plaintext("!Name: Glider\n.O.\n..O\nOOO\n")
        self.assertEqual(cells, load_pattern("glider"))

    def test_plaintext_rejects_garbage(self):
        with self.assertRaises(ValueError):
            parse_plaintext(".Ox\n")

    def test_sample_files(self):
        glider = parse_rle((HERE / "patterns" / "glider.rle").read_text())
        self.assertEqual(glider, load_pattern("glider"))
        lwss = parse_plaintext((HERE / "patterns" / "lwss.cells").read_text())
        self.assertEqual(lwss, load_pattern("lwss"))


class GolfEquivalenceTests(unittest.TestCase):
    def test_golf_matches_engine_on_known_patterns(self):
        for name in ("glider", "lwss", "pulsar", "diehard",
                     "gosper-glider-gun", "r-pentomino"):
            cells = load_pattern(name)
            life = Life(cells)
            for _ in range(60):
                cells = golf_step(cells)
                life.step()
                self.assertEqual(cells, life.cells, name)

    def test_golf_matches_engine_on_random_soups(self):
        rng = random.Random(20261210)
        for trial in range(30):
            cells = {
                (x, y)
                for x in range(24)
                for y in range(24)
                if rng.random() < 0.3
            }
            life = Life(cells)
            for _ in range(40):
                cells = golf_step(cells)
                life.step()
                self.assertEqual(cells, life.cells, f"trial {trial}")

    def test_golf_empty_and_singleton(self):
        self.assertEqual(golf_step(set()), set())
        self.assertEqual(golf_step({(0, 0)}), set())

    def test_golf_file_is_149_bytes(self):
        self.assertEqual(len((HERE / "golf.py").read_bytes()), 149)


if __name__ == "__main__":
    unittest.main()
