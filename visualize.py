"""Graphical rendering of a colored tromino tiling (needs matplotlib).

draw_tiling(...)  draws onto a matplotlib Axes   (used by make_figures.py)
save_png(...)     writes a PNG file              (demo.py --png FILE)
show(...)         opens an interactive window    (demo.py --show)
"""
from __future__ import annotations

from typing import List, Optional

from matplotlib.collections import LineCollection
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle

from tromino import COLOR_LETTERS, Tromino

PALETTE = {0: "#E15759", 1: "#59A14F", 2: "#4E79A7"}     # Red, Green, Blue
HOLE_FILL = "#2B2B2B"
GHOST_FILL = "#F4F4F4"


def draw_tiling(ax, n: int, missing_row: int, missing_col: int, tiles: List[Tromino],
                *, max_level: Optional[int] = None, block_grid: bool = False,
                split_lines: bool = False, letters: bool = False,
                numbers: bool = False, title: Optional[str] = None) -> None:
    """Draw the board.  Only trominoes with level <= max_level are drawn (others stay
    blank), which is used to show the recursion unfolding level by level."""
    size = 1 << n
    shown = [(i, t) for i, t in enumerate(tiles, 1) if max_level is None or t.level <= max_level]
    ax.add_patch(Rectangle((0, 0), size, size, facecolor=GHOST_FILL, edgecolor="none", zorder=0))
    grid = [((0, k), (size, k)) for k in range(size + 1)] + [((k, 0), (k, size)) for k in range(size + 1)]
    ax.add_collection(LineCollection(grid, colors="#D0D0D0", linewidths=0.5, zorder=1))

    font = max(4.0, min(14.0, 95.0 / size))
    for idx, t in shown:
        for r, c in t.cells:
            ax.add_patch(Rectangle((c, r), 1, 1, facecolor=PALETTE[t.color],
                                   edgecolor="white", linewidth=0.5, zorder=2))
            if letters:
                ax.text(c + .5, r + .5, COLOR_LETTERS[t.color], ha="center", va="center",
                        color="white", fontsize=font, fontweight="bold", zorder=5)
    # the missing square
    ax.add_patch(Rectangle((missing_col, missing_row), 1, 1, facecolor=HOLE_FILL,
                           edgecolor="white", linewidth=0.5, zorder=3))
    ax.plot([missing_col + .25, missing_col + .75], [missing_row + .25, missing_row + .75],
            color="white", lw=max(0.8, 20 / size), zorder=4)
    ax.plot([missing_col + .25, missing_col + .75], [missing_row + .75, missing_row + .25],
            color="white", lw=max(0.8, 20 / size), zorder=4)

    if block_grid:                                       # the 2x2 base blocks
        segs = [((0, k), (size, k)) for k in range(0, size + 1, 2)] + \
               [((k, 0), (k, size)) for k in range(0, size + 1, 2)]
        ax.add_collection(LineCollection(segs, colors="#222222", linewidths=0.9,
                                         linestyles=(0, (3, 2)), zorder=6))
    outline = []                                         # thick border around each tromino
    for _, t in shown:
        cs = set(t.cells)
        for r, c in cs:
            if (r - 1, c) not in cs: outline.append(((c, r), (c + 1, r)))
            if (r + 1, c) not in cs: outline.append(((c, r + 1), (c + 1, r + 1)))
            if (r, c - 1) not in cs: outline.append(((c, r), (c, r + 1)))
            if (r, c + 1) not in cs: outline.append(((c + 1, r), (c + 1, r + 1)))
    ax.add_collection(LineCollection(outline, colors="black", capstyle="projecting",
                                     linewidths=max(1.0, 30 / size), zorder=7))
    if split_lines:                                      # first divide step
        h = size / 2
        ax.plot([0, size], [h, h], color="white", lw=1.2, ls=(0, (4, 3)), zorder=8)
        ax.plot([h, h], [0, size], color="white", lw=1.2, ls=(0, (4, 3)), zorder=8)
    if numbers:                                          # placement order
        for idx, t in shown:
            rows = [r for r, _ in t.cells]
            cols = [c for _, c in t.cells]
            cr = max(set(rows), key=rows.count)          # corner square of the L
            cc = max(set(cols), key=cols.count)
            ax.text(cc + .5, cr + .5, str(idx), ha="center", va="center", color="white",
                    fontsize=font, fontweight="bold", zorder=9)
    ax.set_xlim(0, size)
    ax.set_ylim(size, 0)
    ax.set_aspect("equal")
    ax.axis("off")
    if title:
        ax.set_title(title, fontsize=11, pad=6)


def _title(n, mr, mc):
    return f"{1 << n} x {1 << n} board, missing square = ({mr}, {mc})"


def save_png(path: str, n: int, missing_row: int, missing_col: int, tiles: List[Tromino],
             title: Optional[str] = None, dpi: int = 200, **kwargs) -> None:
    fig = Figure(figsize=(6.2, 6.5), dpi=dpi)
    ax = fig.add_subplot(111)
    draw_tiling(ax, n, missing_row, missing_col, tiles,
                title=title or _title(n, missing_row, missing_col), **kwargs)
    fig.subplots_adjust(left=0.02, right=0.98, bottom=0.02, top=0.93)
    fig.savefig(path, dpi=dpi)


def show(n: int, missing_row: int, missing_col: int, tiles: List[Tromino], **kwargs) -> None:
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7, 7.3))
    draw_tiling(ax, n, missing_row, missing_col, tiles,
                title=_title(n, missing_row, missing_col), **kwargs)
    fig.tight_layout()
    plt.show()
