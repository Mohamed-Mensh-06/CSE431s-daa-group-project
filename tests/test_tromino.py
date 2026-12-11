"""Tests for Task 8 (colored tromino tiling).   Run:  python -m unittest discover -s tests -v"""
import contextlib
import glob
import io
import json
import os
import random
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

import demo                                                         # noqa: E402
from tromino import (Tromino, build_grid, render_text, tile_tromino, tileTromino,   # noqa: E402
                     verify_tiling)


def check(n, r, c):
    tiles = tile_tromino(n, r, c)
    return tiles, verify_tiling(n, r, c, tiles)


class ExhaustiveSmallBoards(unittest.TestCase):
    """Every possible missing square of every board up to 32 x 32."""

    def test_all_holes_n1_to_n5(self):
        for n in range(1, 6):
            size = 1 << n
            for r in range(size):
                for c in range(size):
                    with self.subTest(n=n, row=r, col=c):
                        self.assertEqual(check(n, r, c)[1], [])

    @unittest.skipUnless(os.environ.get("TROMINO_SLOW"), "set TROMINO_SLOW=1 for the 64 x 64 exhaustive run")
    def test_all_holes_n6(self):
        for r in range(64):
            for c in range(64):
                self.assertEqual(check(6, r, c)[1], [], (r, c))


class LargerBoards(unittest.TestCase):
    def test_special_and_random_holes(self):
        rng = random.Random(8)
        for n in (6, 7, 8):
            size = 1 << n
            holes = [(0, 0), (0, size - 1), (size - 1, 0), (size - 1, size - 1),
                     (size // 2, size // 2), (size // 2 - 1, size // 2 - 1),
                     (0, size // 2), (size // 2, 0)]
            holes += [(rng.randrange(size), rng.randrange(size)) for _ in range(12)]
            for r, c in holes:
                with self.subTest(n=n, row=r, col=c):
                    self.assertEqual(check(n, r, c)[1], [])


class Structure(unittest.TestCase):
    def test_tile_count(self):
        for n in range(1, 8):
            self.assertEqual(len(tile_tromino(n, 0, 0)), (4 ** n - 1) // 3)

    def test_levels_follow_the_recursion(self):
        n = 5
        tiles = tile_tromino(n, 13, 7)
        for level in range(n):
            self.assertEqual(sum(t.level == level for t in tiles), 4 ** level)
        self.assertEqual(tiles[0].level, 0)

    def test_all_three_colors_appear_for_n_ge_2(self):
        for n in range(2, 6):
            self.assertEqual({t.color for t in tile_tromino(n, 1, 1)}, {0, 1, 2})

    def test_center_trominoes_are_blue_and_leaves_are_not(self):
        n = 4
        for t in tile_tromino(n, 3, 12):
            self.assertEqual(t.color == 2, t.level < n - 1)

    def test_deterministic_and_alias(self):
        self.assertEqual(tile_tromino(4, 9, 6), tile_tromino(4, 9, 6))
        self.assertEqual(tileTromino(3, 5, 2), tile_tromino(3, 5, 2))

    def test_known_4x4_corner_tiling(self):
        tiles = tile_tromino(2, 0, 0)
        self.assertEqual(tiles[0], Tromino(((1, 2), (2, 1), (2, 2)), 2, 0))
        self.assertEqual(render_text(2, 0, 0, tiles, use_color=False).split("\n"),
                         ["##R G G ", "R R B G ", "G B B R ", "G G R R "])


class InvalidInput(unittest.TestCase):
    def test_bad_n(self):
        for n in (0, -2, 2.0, "3", None):
            with self.assertRaises(ValueError):
                tile_tromino(n, 0, 0)

    def test_hole_outside_board(self):
        for r, c in ((4, 0), (0, 4), (-1, 0), (0, -1), (9, 9)):
            with self.assertRaises(ValueError):
                tile_tromino(2, r, c)


class VerifierCatchesFaults(unittest.TestCase):
    """The verifier must not be a rubber stamp: broken tilings have to be rejected."""

    def setUp(self):
        self.n, self.r, self.c = 3, 5, 2
        self.tiles = tile_tromino(self.n, self.r, self.c)

    def problems(self, tiles):
        return verify_tiling(self.n, self.r, self.c, tiles)

    def test_missing_tile(self):
        self.assertTrue(self.problems(self.tiles[1:]))

    def test_overlapping_tile(self):
        self.assertTrue(self.problems(self.tiles + [self.tiles[3]]))

    def test_same_color_neighbours(self):
        owner = build_grid(self.n, self.tiles)
        a, b = next((owner[r][c], owner[r][c + 1]) for r in range(8) for c in range(7)
                    if owner[r][c] >= 0 and owner[r][c + 1] >= 0 and owner[r][c] != owner[r][c + 1])
        broken = list(self.tiles)
        broken[b] = broken[b]._replace(color=broken[a].color)       # two touching tiles, one color
        self.assertTrue(any("share an edge" in p for p in self.problems(broken)))

    def test_tile_on_the_missing_square(self):
        broken = list(self.tiles)
        broken[2] = broken[2]._replace(cells=((self.r, self.c), (self.r, self.c + 1), (self.r + 1, self.c)))
        self.assertTrue(self.problems(broken))

    def test_not_an_L(self):
        broken = list(self.tiles)
        r, c = broken[2].cells[0]
        broken[2] = broken[2]._replace(cells=((r, c), (r, c + 1), (r, c + 2)))
        self.assertTrue(any("do not form an L" in p for p in self.problems(broken)))

    def test_color_out_of_range(self):
        broken = list(self.tiles)
        broken[0] = broken[0]._replace(color=3)
        self.assertTrue(self.problems(broken))


class InputFilesAndDemo(unittest.TestCase):
    def test_every_input_file(self):
        files = sorted(glob.glob(os.path.join(HERE, "inputs", "*.txt")))
        self.assertGreaterEqual(len(files), 3)
        for path in files:
            with self.subTest(file=os.path.basename(path)):
                n, r, c = demo.parse_input_file(path)
                self.assertEqual(check(n, r, c)[1], [])

    def run_demo(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = demo.main(list(argv))
        return code, out.getvalue()

    def test_demo_reports_success(self):
        code, text = self.run_demo("3", "5", "2", "--color", "never")
        self.assertEqual(code, 0)
        self.assertIn("Verification: PASSED", text)
        self.assertIn("21 trominoes", text)

    def test_demo_json(self):
        code, text = self.run_demo("2", "1", "3", "--json")
        data = json.loads(text)
        self.assertEqual((code, len(data["tiles"])), (0, 5))

    def test_demo_rejects_bad_input(self):
        self.assertEqual(self.run_demo("2", "4", "0")[0], 2)


if __name__ == "__main__":
    unittest.main()
