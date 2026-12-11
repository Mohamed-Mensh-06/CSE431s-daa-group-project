#!/usr/bin/env python3
"""Regenerates every figure in docs/ (used by the report and the slides).

  python make_figures.py          needs matplotlib and Pillow

* caseK_terminal.png  - the REAL stdout of demo.py (ANSI colors) drawn like a terminal window
* caseK_board.png     - picture of the same tiling (what `demo.py --png` writes)
* fig_recursion.png   - the divide-and-conquer recursion unfolding level by level
* fig_coloring.png    - the 3-coloring rule
* benchmark.json / fig_runtime.png - measured running time for n = 2 .. 10
"""
import gc
import json
import math
import os
import re
import subprocess
import sys
import time

import matplotlib
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(ROOT, "docs")
sys.path.insert(0, ROOT)
import visualize                                         # noqa: E402
from demo import parse_input_file                        # noqa: E402
from tromino import tile_tromino                         # noqa: E402

CASES = [  # (number, input file, extra demo options)
    (1, "case1_4x4_corner", []),
    (2, "case2_8x8_interior", []),
    (3, "case3_16x16_interior", []),
    (4, "case4_32x32_large", ["--no-board"]),
]

# ------------------------------ terminal screenshots ----------------------------------
FONT_DIR = os.path.join(matplotlib.get_data_path(), "fonts", "ttf")
FG = {30: "#000000", 97: "#FFFFFF", 37: "#E5E5E5"}
BG = {41: "#CD3131", 42: "#0DBC79", 44: "#2472C8", 100: "#6B6B6B"}
DEFAULT_FG, WINDOW_BG, BAR_BG = "#CCCCCC", "#1E1E1E", "#323233"


def ansi_to_png(text, path, size=22):
    font = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSansMono.ttf"), size)
    bold = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSansMono-Bold.ttf"), size)
    cw, lh, pad, bar = font.getlength("M"), int(size * 1.4), 22, 44
    rows = []
    for line in text.split("\n"):
        segments, fg, bg, is_bold = [], DEFAULT_FG, None, False
        for part in re.split(r"(\x1b\[[0-9;]*m)", line):
            if part.startswith("\x1b["):
                for code in [int(x or 0) for x in part[2:-1].split(";")]:
                    if code == 0:
                        fg, bg, is_bold = DEFAULT_FG, None, False
                    elif code == 1:
                        is_bold = True
                    elif code in FG:
                        fg = FG[code]
                    elif code in BG:
                        bg = BG[code]
            elif part:
                segments.append((part, fg, bg, is_bold))
        rows.append(segments)
    cols = max(sum(len(s[0]) for s in segs) for segs in rows)
    width, height = int(cols * cw + 2 * pad), int(bar + len(rows) * lh + 2 * pad)
    img = Image.new("RGB", (width, height), WINDOW_BG)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, width, bar], fill=BAR_BG)
    for k, color in enumerate(("#FF5F56", "#FFBD2E", "#27C93F")):
        draw.ellipse([18 + 26 * k, 14, 34 + 26 * k, 30], fill=color)
    draw.text((width / 2 - 40, 10), "Terminal", font=font, fill="#9A9A9A")
    for r, segments in enumerate(rows):
        y, col = bar + pad + r * lh, 0
        for string, fg, bg, is_bold in segments:
            for ch in string:
                x = pad + col * cw
                if bg:
                    draw.rectangle([math.floor(x), y, math.ceil(x + cw) - 1, y + lh - 1], fill=bg)
                draw.text((x, y + (lh - size) // 2 - 2), ch, font=bold if is_bold else font, fill=fg)
                col += 1
    img.save(path)


def case_figures():
    for number, name, extra in CASES:
        rel = f"tests/inputs/{name}.txt"
        cmd = ["demo.py", "-f", rel, "--color", "always"] + extra
        out = subprocess.run([sys.executable] + cmd, capture_output=True, text=True, cwd=ROOT, check=True).stdout
        shown = "python demo.py -f " + rel + (" " + " ".join(extra) if extra else "")
        ansi_to_png(f"\x1b[92m$\x1b[0m {shown}\n" + out.rstrip("\n"),
                    os.path.join(DOCS, f"case{number}_terminal.png"))
        n, r, c = parse_input_file(os.path.join(ROOT, rel))
        visualize.save_png(os.path.join(DOCS, f"case{number}_board.png"), n, r, c,
                           tile_tromino(n, r, c), letters=(1 << n) <= 16, dpi=170)


# ------------------------------ explanatory figures -----------------------------------
def fig_recursion():
    n, r, c = 3, 5, 2
    tiles = tile_tromino(n, r, c)
    fig = Figure(figsize=(12.6, 4.5), dpi=170)
    titles = ["1. Divide: center L + 4 quadrants", "2. Recurse: a center L in each 4x4 quadrant",
              "3. Base case: one L in every 2x2 block"]
    for k, ax in enumerate(fig.subplots(1, 3)):
        visualize.draw_tiling(ax, n, r, c, tiles, max_level=k, split_lines=(k < 2), title=titles[k])
    fig.subplots_adjust(left=0.01, right=0.99, bottom=0.02, top=0.9, wspace=0.05)
    fig.savefig(os.path.join(DOCS, "fig_recursion.png"))


def fig_coloring():
    n, r, c = 3, 5, 2
    tiles = tile_tromino(n, r, c)
    fig = Figure(figsize=(9.6, 4.6), dpi=170)
    left, right = fig.subplots(1, 2)
    for i in range(4):
        for j in range(4):
            parity = (i + j) % 2
            left.add_patch(Rectangle((j, i), 1, 1, facecolor=visualize.PALETTE[parity], edgecolor="white", lw=2))
            left.text(j + .5, i + .5, f"({i},{j})\n{i}+{j} = {i + j}\n-> {'Green' if parity else 'Red'}",
                      ha="center", va="center", color="white", fontsize=7.5, fontweight="bold")
    left.set_xlim(0, 4); left.set_ylim(4, 0); left.set_aspect("equal"); left.axis("off")
    left.set_title("2x2 blocks (i, j): base L color = (i + j) mod 2", fontsize=10.5, pad=6)
    visualize.draw_tiling(right, n, r, c, tiles, block_grid=True, letters=True,
                          title="Result: Blue = center L's, Red/Green = base L's")
    fig.subplots_adjust(left=0.01, right=0.99, bottom=0.02, top=0.9, wspace=0.06)
    fig.savefig(os.path.join(DOCS, "fig_coloring.png"))


# ------------------------------ benchmark ---------------------------------------------
def benchmark():
    rows = []
    for n in range(2, 11):
        best = None
        for _ in range(3):
            gc.collect(); gc.disable()
            started = time.perf_counter()
            tiles = tile_tromino(n, (1 << n) // 3, (1 << n) // 5)
            elapsed = time.perf_counter() - started
            gc.enable()
            best = elapsed if best is None else min(best, elapsed)
        rows.append({"n": n, "side": 1 << n, "squares": 4 ** n, "trominoes": len(tiles), "ms": best * 1000})
        del tiles
    with open(os.path.join(DOCS, "benchmark.json"), "w") as handle:
        json.dump(rows, handle, indent=1)
    xs, ys = [r["n"] for r in rows], [r["ms"] for r in rows]
    fig = Figure(figsize=(6.4, 3.7), dpi=170)
    ax = fig.add_subplot(111)
    ax.semilogy(xs, ys, "o-", color="#4E79A7", lw=2, label="measured")
    ax.semilogy(xs, [ys[-1] * 4 ** (x - xs[-1]) for x in xs], "--", color="#E15759", label="c * 4^n (reference)")
    ax.set_xlabel("n  (board is 2^n x 2^n)"); ax.set_ylabel("time (ms, log scale)")
    ax.set_xticks(xs); ax.grid(True, which="both", alpha=.25); ax.legend()
    ax.set_title("tile_tromino running time grows by about 4x per level", fontsize=10.5)
    fig.tight_layout()
    fig.savefig(os.path.join(DOCS, "fig_runtime.png"))
    return rows


if __name__ == "__main__":
    os.makedirs(DOCS, exist_ok=True)
    case_figures()
    fig_recursion()
    fig_coloring()
    for row in benchmark():
        print(row)
    print("figures written to", DOCS)
