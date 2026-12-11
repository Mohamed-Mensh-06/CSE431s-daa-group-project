# Task 8 - Colored Tromino Tiling (Divide and Conquer)

Tile a 2^n x 2^n board (n > 1) that has one missing square with right trominoes (L-shaped,
three squares) and color the trominoes with **three colors** so that no two trominoes that
share an edge have the same color.

```
tileTromino(n, missingRow, missingCol) -> list of Tromino(cells, color, level)
```

Language: Python 3.8+. The algorithm uses only the standard library; `matplotlib` and `Pillow`
are needed only for pictures/screenshots (`pip install matplotlib pillow`).

## Run

```bash
python demo.py                                   # interactive: asks for n, row, col
python demo.py 3 5 2                             # 8 x 8 board, missing square (5, 2)
python demo.py -f tests/inputs/case3_16x16_interior.txt
python demo.py 4 9 6 --png board.png             # also save a picture
python demo.py 4 9 6 --show                      # also open it in a window
python demo.py 3 5 2 --json                      # tiles as JSON
python -m unittest discover -s tests -v          # 21 tests (set TROMINO_SLOW=1 for the 64 x 64 exhaustive run)
python make_figures.py                           # regenerates everything in docs/
```

Input file format (`tests/inputs/*.txt`): three integers `n missingRow missingCol`, `#` starts a comment.
Rows/columns are zero-based, `(0, 0)` is the top-left square.

## Files

| File | Purpose |
|---|---|
| `tromino.py` | the algorithm (`tile_tromino` / `tileTromino`), independent verifier, text rendering |
| `demo.py` | command-line + interactive demo (colored board in the terminal) |
| `visualize.py` | matplotlib pictures (`--png`, `--show`) |
| `tests/test_tromino.py`, `tests/inputs/` | unit tests and test inputs |
| `make_figures.py`, `docs/` | generates / stores the figures used in the report and slides |

## Idea in four lines

1. **Divide**: cut the board into four quadrants; one contains the missing square.
2. Put **one L** on the three center squares that lie in the other three quadrants - now every quadrant has exactly one missing square.
3. **Conquer**: solve the four quadrants recursively; a 2 x 2 board with one missing square is a single L.
4. **Colors** (decided inside the recursion): every center L is Blue; the L of the 2 x 2 block `(i, j)` is Red/Green by `(i + j) mod 2`.
   Center L's never touch each other and base L's only touch base L's of side-neighbour blocks, so the coloring is always proper.

## Complexity

`T(n) = 4 T(n-1) + O(1)`  ->  **Theta(4^n)** time (linear in the number of squares, optimal because the output has (4^n - 1)/3 tiles);
auxiliary space **O(n)** (recursion depth), output **Theta(4^n)**.
