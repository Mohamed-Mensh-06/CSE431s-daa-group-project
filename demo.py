#!/usr/bin/env python3
"""
Demo for Task 8 - Colored Tromino Tiling (Divide and Conquer).

  python demo.py                       interactive: asks for n, row and column
  python demo.py N ROW COL             e.g.  python demo.py 3 5 2
  python demo.py --file tests/inputs/case2_8x8_interior.txt
  python demo.py 4 9 6 --png out.png   also save a picture of the tiling
  python demo.py 4 9 6 --show          also open it in a window
  python demo.py 3 5 2 --json          machine-readable output only
  options: --all (list every tromino)  --no-board  --color {auto,always,never}
"""
import argparse
import json
import os
import sys
import time
from collections import Counter

from tromino import COLOR_NAMES, render_text, tile_tromino, tromino_to_dict, verify_tiling

MAX_BOARD_PRINT = 32          # largest board side that is printed as text


def parse_input_file(path):
    """Input file format: three integers  `n missingRow missingCol`  ('#' starts a comment)."""
    numbers = []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            line = line.split("#", 1)[0].replace(",", " ").strip()
            if line:
                numbers.extend(int(token) for token in line.split())
    if len(numbers) != 3:
        raise ValueError(f"{path}: expected 3 integers (n missingRow missingCol), found {len(numbers)}")
    return tuple(numbers)


def main(argv=None):
    if os.name == "nt":
        os.system("")                                   # enable ANSI colors on Windows 10+
    parser = argparse.ArgumentParser(description="Colored tromino tiling demo (Divide and Conquer)")
    parser.add_argument("values", nargs="*", type=int, metavar="N ROW COL",
                        help="n (board is 2^n x 2^n), missing row, missing column (zero-based)")
    parser.add_argument("--file", "-f", help="read 'n row col' from a text file")
    parser.add_argument("--png", metavar="FILE", help="save a picture of the tiling (needs matplotlib)")
    parser.add_argument("--show", action="store_true", help="open the picture in a window")
    parser.add_argument("--color", choices=["auto", "always", "never"], default="auto")
    parser.add_argument("--no-board", action="store_true", help="do not print the board as text")
    parser.add_argument("--all", action="store_true", help="list every tromino, not just the first few")
    parser.add_argument("--json", action="store_true", help="print only the tiles as JSON")
    args = parser.parse_args(argv)

    try:
        if args.file:
            n, row, col = parse_input_file(args.file)
        elif len(args.values) == 3:
            n, row, col = args.values
        elif not args.values:
            print("Colored Tromino Tiling - board is 2^n x 2^n with one missing square")
            n = int(input("  n (>= 2)            : "))
            row = int(input(f"  missing row (0..{(1 << n) - 1})   : "))
            col = int(input(f"  missing col (0..{(1 << n) - 1})   : "))
        else:
            parser.error("give exactly three numbers: N ROW COL")
        started = time.perf_counter()
        tiles = tile_tromino(n, row, col)
        elapsed = time.perf_counter() - started
    except (ValueError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps({"n": n, "missingRow": row, "missingCol": col,
                          "tiles": [tromino_to_dict(t) for t in tiles]}))
        return 0

    use_color = args.color == "always" or (
        args.color == "auto" and sys.stdout.isatty() and not os.environ.get("NO_COLOR"))
    size = 1 << n
    print("=== Task 8: Colored Tromino Tiling (Divide and Conquer) ===")
    print(f"Input : n = {n}, missingRow = {row}, missingCol = {col}   ({size} x {size} board)")
    print(f"Output: {len(tiles)} trominoes   (expected (4^{n} - 1) / 3 = {(size * size - 1) // 3})")
    print()
    if size <= MAX_BOARD_PRINT and not args.no_board:
        print(render_text(n, row, col, tiles, use_color))
        print("\nLegend: R = Red, G = Green, B = Blue, ## = missing square")
    else:
        print("(board not printed - use --png FILE or --show to see it)")
    limit = len(tiles) if args.all else min(len(tiles), 6)
    print(f"\nPlacement order, first {limit} of {len(tiles)}  (#, level, color, squares):")
    for number, tile in enumerate(tiles[:limit], 1):
        squares = " ".join(f"({r},{c})" for r, c in tile.cells)
        print(f"  #{number:<3d} L{tile.level}   {tile.color_name:<5s}  {squares}")
    if limit < len(tiles):
        print(f"  ... {len(tiles) - limit} more (use --all to list every tromino)")

    counts = Counter(t.color for t in tiles)
    print("\nColors used: " + ", ".join(f"{COLOR_NAMES[k]} x {counts[k]}" for k in sorted(counts)))
    problems = verify_tiling(n, row, col, tiles)
    if problems:
        print("Verification: FAILED")
        for problem in problems[:10]:
            print("  -", problem)
    else:
        print("Verification: PASSED - exact cover, valid L tiles, proper 3-coloring")
    print(f"Time: {elapsed * 1000:.3f} ms")

    if args.png or args.show:
        try:
            import visualize
            if args.png:
                visualize.save_png(args.png, n, row, col, tiles, letters=size <= 16)
                print(f"Picture saved to {args.png}")
            if args.show:
                visualize.show(n, row, col, tiles, letters=size <= 16)
        except ImportError:
            print("matplotlib is not installed: run  pip install matplotlib  to use --png / --show")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
