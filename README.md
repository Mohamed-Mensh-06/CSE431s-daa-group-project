# Task 6 — Killing Squares (Dynamic Programming)

**Course:** CSE431s / EED461 — Design and Analysis of Algorithms (Fall 2026)  
**Institution:** Faculty of Engineering, Ain Shams University  
**Author:** Eyad Mohamed Said Mohamed (ID: `2200436`)  
**Assigned Technique:** Dynamic Programming (Top-Down Memoization & Reconstruction)  
**Language:** C++17  

---

## Problem Statement

Given an $n \times n$ board formed from toothpicks outlining all unit squares ($2n(n + 1)$ toothpicks in total), remove the **minimum possible number of toothpicks** so that the boundary of **every square of every size** ($1 \times 1, 2 \times 2, \dots, n \times n$) is broken—meaning every square is missing at least one toothpick on its perimeter.

**Function Signature:**
```cpp
vector<pair<int, int>> breakAllSquares(int n);
```

---

## Coordinate Convention (Alternating 0-Based Rows)

To give every horizontal and vertical toothpick a clean, unambiguous `(row, col)` coordinate with no dummy cells:

* **Even rows (`0, 2, ..., 2n`)** represent **horizontal** toothpicks, with `col` from `0` to `n - 1` ($n$ toothpicks per row).
* **Odd rows (`1, 3, ..., 2n - 1`)** represent **vertical** toothpicks, with `col` from `0` to `n` ($n + 1$ toothpicks per row).

Example layout for $n = 2$ (12 toothpicks total):

```text
row 0 (H):   +--(0,0)--+--(0,1)--+
row 1 (V): (1,0)     (1,1)     (1,2)
row 2 (H):   +--(2,0)--+--(2,1)--+
row 3 (V): (3,0)     (3,1)     (3,2)
row 4 (H):   +--(4,0)--+--(4,1)--+
```

For any $k \times k$ square starting at cell `(r, c)` (for `j = 0 .. k - 1`):
* Top & bottom horizontal edges: `(2 * r, c + j)` and `(2 * (r + k), c + j)`
* Left & right vertical edges: `(2 * (r + j) + 1, c)` and `(2 * (r + j) + 1, c + k)`

---

## Assumptions & Input Validation

* **Supported range:** $1 \le n \le 5$. An $n \times n$ board has $S = \frac{n(n+1)(2n+1)}{6}$ total squares ($S \le 55$ for $n \le 5$), so the set of remaining intact squares fits inside a single 64-bit integer (`long long`).
* **Edge cases:** `breakAllSquares(n)` returns an empty list `{}` for $n \le 0$. The interactive CLI in `main()` validates user input and rejects non-integer values, $n \le 0$, and $n > 5$ with clear error messages.
* **Non-uniqueness:** When multiple minimum-size solutions exist, the function returns one valid optimal set.

---

## Dynamic Programming Formulation

Following the same remaining-work formulation as the **Minimum Coins** DP problem:

1. **State:** `DP(remaining)` = minimum number of toothpicks needed to break all squares whose bit is `1` in the bitmask `remaining` (squares are numbered $0 \dots S - 1$, ordered smallest $1 \times 1$ squares first).
2. **Base Case:** `DP(0) = 0` (no intact squares left).
3. **Recurrence:** Pick the **first intact square** `s` in `remaining`. Since `s` must be broken in any valid solution, try removing each toothpick `t` on the perimeter of `s`. Removing `t` clears every square touching `t` in $O(1)$ using a precomputed bitmask `toothpickMask[t]`:
   $$\text{DP}(\text{remaining}) = 1 + \min_{t \in \text{squareEdges}[s]} \text{DP}\big(\text{remaining} \ \& \ (\sim \text{toothpickMask}[t])\big)$$
4. **Memoization:** Results are cached in `unordered_map<long long, int> memo` so overlapping subproblems (different removal orders leaving the exact same set of intact squares) are solved only once.
5. **Reconstruction:** The best toothpick for each state is saved in `choice[remaining]`. Starting from `current = (1LL << S) - 1`, we follow `t = choice[current]` and clear `toothpickMask[t]` until `current == 0`.

---

## Complexity Analysis

Let $S = \frac{n(n+1)(2n+1)}{6} = \Theta(n^3)$ be the total number of squares, and let $K$ be the number of reachable DP states actually visited ($K \le 2^S$).

| Metric | Complexity | Notes |
| :--- | :--- | :--- |
| **Preprocessing** | $O(n^4)$ | Indexing $2n(n+1)$ toothpicks and building edge/mask tables for all $S$ squares |
| **DP Time** | $O(K \cdot n^3) \le O(2^S \cdot n^3)$ | Each visited state scans $\le S$ bits and branches over 4 edges (for $1 \times 1$ squares) |
| **Space** | $O(K + n^4) \le O(2^S)$ | `memo` and `choice` hash maps plus precomputed edge tables |

In practice, $K \ll 2^S$ because branching on the first intact $1 \times 1$ square only explores reachable states:
* $n = 3$: $2^{14} = 16,384$ subsets $\rightarrow$ only **122** states visited
* $n = 4$: $2^{30} \approx 1.07 \times 10^9$ subsets $\rightarrow$ only **3,597** states visited (< 5 ms)

---

## Build & Run

Compile with any C++17 compiler (GCC / Clang / MinGW):

```bash
g++ -std=c++17 -O2 -Wall -Wextra task6_killing_squares_final.cpp -o task6
./task6
```

On Windows (PowerShell / MinGW):
```powershell
g++ -std=c++17 -O2 -Wall -Wextra task6_killing_squares_final.cpp -o task6.exe
.\task6.exe
```

When prompted, enter a board size `n` between `1` and `5`.

### Interactive Usage Example

```text
Enter board size n: 2
Total squares: 5
Minimum toothpicks removed: 3
DP states computed: 9
Removed toothpicks (row, col): (0, 0), (0, 1), (3, 1)
All squares broken: True
```

Invalid input handling:
```text
Enter board size n: 0
Invalid input: n must be a positive integer.
```
```text
Enter board size n: 6
Board size n > 5 exceeds 64-bit bitmask limit (supported range: 1 to 5).
```

---

## Verified Test Cases

Each test case was run interactively and checked by `verifySolution()`, which independently verifies that every square of size $1 \times 1$ up to $n \times n$ has at least one removed perimeter toothpick.

| Input (`n`) | Total Squares (`S`) | Min Removed | DP States (`K`) | Removed Coordinates `(row, col)` | Verified |
| :---: | :---: | :---: | :---: | :--- | :---: |
| `1` | 1 | **1** | 1 | `(0, 0)` | `True` |
| `2` | 5 | **3** | 9 | `(0, 0), (0, 1), (3, 1)` | `True` |
| `3` | 14 | **6** | 122 | `(0, 0), (0, 1), (2, 2), (4, 0), (2, 1), (5, 2)` | `True` |
| `4` | 30 | **9** | 3,597 | `(2, 0), (0, 1), (2, 2), (2, 3), (4, 1), (6, 0), (4, 2), (6, 3), (7, 2)` | `True` |

---

## Files

* `task6_killing_squares_final.cpp` — Interactive C++17 Dynamic Programming solver (`breakAllSquares`) and independent verifier (`verifySolution`).
* `README.md` — Task documentation, build/run instructions, and verified test results.
