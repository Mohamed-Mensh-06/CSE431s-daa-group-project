"""
Task 8 - Colored Tromino Tiling                      (required technique: Divide and Conquer)
=========================================================================================

Problem
-------
Tile a 2^n x 2^n board that has ONE missing square with right trominoes (L-shaped
tiles of three squares).  Use only three colors and make sure that no two trominoes
that share an edge have the same color.

Algorithm (see README.md / the report for figures and the proof)
----------------------------------------------------------------
DIVIDE   Split the current square board into four quadrants.  Exactly one quadrant
         contains the missing square.
         Put ONE "center" tromino on the three squares next to the middle of the
         board that lie in the three OTHER quadrants.  Now every quadrant is a
         smaller board with exactly one missing (= already covered) square.
CONQUER  Solve the four quadrants recursively (each is a 2^(n-1) x 2^(n-1) board).
         Base case: a 2 x 2 board with one missing square is exactly one tromino.
COMBINE  Nothing to merge except the colors, which are decided locally:
           * every center tromino                      -> color 2 (Blue)
           * the tromino of a 2x2 base block (bi, bj)  -> color (bi + bj) mod 2
             (Red / Green in a checkerboard pattern of 2x2 blocks)
         Why this is a proper coloring is proved in the report:
           (1) two center trominoes never share an edge,
           (2) a base tromino only touches base trominoes of side-neighbouring
               2x2 blocks, whose parity (bi + bj) mod 2 is different.

Complexity:  T(n) = 4 T(n-1) + O(1)  ->  Theta(4^n) = Theta(number of squares)
             auxiliary space O(n) (recursion depth); the output itself is Theta(4^n).

Coordinates are zero-based (row, col); (0, 0) is the top-left square.
"""
from __future__ import annotations

from typing import List, NamedTuple, Tuple

Cell = Tuple[int, int]

COLOR_NAMES = ("Red", "Green", "Blue")
COLOR_LETTERS = "RGB"
CENTER_COLOR = 2          # Blue: used by every "center" tromino


class Tromino(NamedTuple):
    """One placed tile: its three squares, its color (0=Red, 1=Green, 2=Blue)
    and the recursion level at which it was placed (0 = top-level call)."""

    cells: Tuple[Cell, Cell, Cell]
    color: int
    level: int = 0

    @property
    def color_name(self) -> str:
        return COLOR_NAMES[self.color]


# --------------------------------------------------------------------------- #
#  The divide-and-conquer algorithm                                           #
# --------------------------------------------------------------------------- #
def tile_tromino(n: int, missing_row: int, missing_col: int) -> List[Tromino]:
    """Tile the 2^n x 2^n board whose square (missing_row, missing_col) is missing.

    Returns a list of (4^n - 1) / 3 trominoes, each with its three squares and a
    color in {0, 1, 2}, such that edge-adjacent trominoes never share a color.
    Raises ValueError for invalid input.
    """
    if not isinstance(n, int) or n < 1:
        raise ValueError(f"n must be an integer >= 1 (the task uses n > 1), got {n!r}")
    size = 1 << n
    if (not isinstance(missing_row, int) or not isinstance(missing_col, int)
            or not (0 <= missing_row < size and 0 <= missing_col < size)):
        raise ValueError(
            f"missing square ({missing_row}, {missing_col}) is outside the "
            f"{size} x {size} board (valid indices are 0..{size - 1})")
    tiles: List[Tromino] = []
    _solve(0, 0, size, missing_row, missing_col, 0, tiles)
    return tiles


def tileTromino(n: int, missingRow: int, missingCol: int) -> List[Tromino]:
    """Same function under the exact name used in the project statement."""
    return tile_tromino(n, missingRow, missingCol)


def _solve(top: int, left: int, size: int, hole_r: int, hole_c: int,
           level: int, out: List[Tromino]) -> None:
    """Tile the size x size sub-board at (top, left) whose square (hole_r, hole_c)
    is already covered / missing.  `size` is a power of two >= 2."""
    if size == 2:                                   # ---- base case: one tromino
        cells = tuple((r, c)
                      for r in (top, top + 1)
                      for c in (left, left + 1)
                      if (r, c) != (hole_r, hole_c))
        color = ((top >> 1) + (left >> 1)) & 1      # checkerboard of 2x2 blocks
        out.append(Tromino(cells, color, level))
        return

    half = size >> 1                                # ---- DIVIDE
    mid_r, mid_c = top + half, left + half          # first row / col of lower / right half
    # (top-left corner of the quadrant, its square that touches the board center)
    quadrants = (
        (top, left, (mid_r - 1, mid_c - 1)),        # upper-left
        (top, mid_c, (mid_r - 1, mid_c)),           # upper-right
        (mid_r, left, (mid_r, mid_c - 1)),          # lower-left
        (mid_r, mid_c, (mid_r, mid_c)),             # lower-right
    )
    holes: List[Cell] = []
    center: List[Cell] = []
    for q_top, q_left, inner in quadrants:
        if q_top <= hole_r < q_top + half and q_left <= hole_c < q_left + half:
            holes.append((hole_r, hole_c))          # quadrant that owns the real hole
        else:
            holes.append(inner)                     # hole created by the center tromino
            center.append(inner)
    out.append(Tromino(tuple(center), CENTER_COLOR, level))   # COMBINE step (the L)

    for (q_top, q_left, _), (h_r, h_c) in zip(quadrants, holes):   # ---- CONQUER
        _solve(q_top, q_left, half, h_r, h_c, level + 1, out)


# --------------------------------------------------------------------------- #
#  Independent verifier (used by the tests and by the demo)                   #
# --------------------------------------------------------------------------- #
def build_grid(n: int, tiles: List[Tromino]) -> List[List[int]]:
    """owner[r][c] = index of the tromino covering (r, c), or -1 if uncovered."""
    size = 1 << n
    owner = [[-1] * size for _ in range(size)]
    for idx, tile in enumerate(tiles):
        for r, c in tile.cells:
            if 0 <= r < size and 0 <= c < size:
                owner[r][c] = idx
    return owner


def verify_tiling(n: int, missing_row: int, missing_col: int,
                  tiles: List[Tromino]) -> List[str]:
    """Check a tiling from scratch.  Returns a list of problems ([] means valid):
    tile count, L-shape, inside the board, exact cover of every square except the
    missing one, colors in {0,1,2}, and no two edge-adjacent tiles with equal colors."""
    errors: List[str] = []
    size = 1 << n
    expected = (size * size - 1) // 3
    if len(tiles) != expected:
        errors.append(f"expected {expected} trominoes, got {len(tiles)}")
    owner = [[-1] * size for _ in range(size)]
    for idx, tile in enumerate(tiles):
        cells = list(tile.cells)
        if len(cells) != 3 or len(set(cells)) != 3:
            errors.append(f"tile {idx}: must consist of 3 distinct squares")
            continue
        rows = [r for r, _ in cells]
        cols = [c for _, c in cells]
        if max(rows) - min(rows) != 1 or max(cols) - min(cols) != 1:
            errors.append(f"tile {idx}: squares {cells} do not form an L")
        if tile.color not in (0, 1, 2):
            errors.append(f"tile {idx}: color {tile.color!r} is not one of 0, 1, 2")
        for r, c in cells:
            if not (0 <= r < size and 0 <= c < size):
                errors.append(f"tile {idx}: square ({r}, {c}) is outside the board")
            elif (r, c) == (missing_row, missing_col):
                errors.append(f"tile {idx}: covers the missing square ({r}, {c})")
            elif owner[r][c] != -1:
                errors.append(f"tile {idx}: square ({r}, {c}) is already covered by tile {owner[r][c]}")
            else:
                owner[r][c] = idx
    uncovered = [(r, c) for r in range(size) for c in range(size)
                 if owner[r][c] == -1 and (r, c) != (missing_row, missing_col)]
    if uncovered:
        errors.append(f"{len(uncovered)} squares are not covered, e.g. {uncovered[0]}")
    seen = set()
    for r in range(size):
        for c in range(size):
            a = owner[r][c]
            if a < 0:
                continue
            for rr, cc in ((r, c + 1), (r + 1, c)):
                if rr < size and cc < size:
                    b = owner[rr][cc]
                    if b >= 0 and b != a and (a, b) not in seen:
                        seen.add((a, b))
                        if tiles[a].color == tiles[b].color:
                            errors.append(f"tiles {a} and {b} share an edge and both have color {tiles[a].color}")
    return errors


# --------------------------------------------------------------------------- #
#  Text rendering and export helpers                                          #
# --------------------------------------------------------------------------- #
_ANSI_BG = {0: "41", 1: "42", 2: "44"}              # red / green / blue backgrounds


def render_text(n: int, missing_row: int, missing_col: int, tiles: List[Tromino],
                use_color: bool = True) -> str:
    """The board as text: one 2-character cell per square (R / G / B, ## = missing).
    With use_color=True the cells get ANSI background colors."""
    owner = build_grid(n, tiles)
    size = 1 << n
    lines = []
    for r in range(size):
        parts = []
        for c in range(size):
            idx = owner[r][c]
            if (r, c) == (missing_row, missing_col) or idx < 0:
                text, code = "##", "100;97"
            else:
                color = tiles[idx].color
                text, code = COLOR_LETTERS[color] + " ", _ANSI_BG[color] + ";97;1"
            parts.append(f"\x1b[{code}m{text}\x1b[0m" if use_color else text)
        lines.append("".join(parts))
    return "\n".join(lines)


def tromino_to_dict(tile: Tromino) -> dict:
    return {"cells": [list(cell) for cell in tile.cells],
            "color": tile.color_name, "level": tile.level}
