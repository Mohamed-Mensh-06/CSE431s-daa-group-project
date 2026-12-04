# Task 7 - Poisoned Wine

One of 1,000 wine barrels is poisoned. The poison kills exactly 30 days after
tasting, and the king's feast is in five weeks (35 days). The task is to find
the poisoned barrel with a limited number of testers, using the technique
Divide and Conquer.

## Answers

- **Can the king identify the barrel in time with ten testers?** Yes. The poison
  takes 30 days and the deadline is 35 days, so only one round of testing fits.
  All testers drink at day 0 and the deaths are read at day 30. Ten testers give
  2^10 = 1024 different death patterns, which is enough for 1,000 barrels.
- **Would eight testers also suffice?** No. Eight testers give only
  2^8 = 256 death patterns, fewer than 1,000 barrels, so some barrels would
  share the same pattern.

## How it works

Each tester answers one yes/no question about the poisoned barrel. A tester
drinks from every barrel where the answer would be "yes". If the poisoned barrel
is one of them, the tester dies (yes); otherwise the tester survives (no).

The questions are built by recursive halving, one tester per level:

- The top tester drinks from the upper half of all barrels.
- The next tester drinks from the upper part of each of those two halves.
- Each following tester splits every block in two again and drinks from the
  upper part of each, until the last tester takes the second barrel of each pair.

Example with 8 barrels (0-7) and 3 testers:

| Tester | Drinks from |
|--------|-------------|
| 2      | 4 5 6 7     |
| 1      | 2 3 6 7     |
| 0      | 1 3 5 7     |

If barrel 6 is poisoned, testers 2 and 1 die and tester 0 survives. Reading the
deaths from the top tester down gives: upper half (4-7), upper pair (6-7), lower
barrel of the pair, which is barrel 6.

With 1,000 barrels the same idea goes 10 levels deep.

## Files

- `task7_poisoned_wine.py` - implementation and tests.
- `task7_poisoned_wine_assumptions.txt` - assumptions and design decisions.

## How to run

```
python task7_poisoned_wine.py
```

Requires Python 3 only. Expected output:

```
All tests passed.
10 testers -> possible: True
8 testers -> possible: False
```

## Function reference

```python
designWineTests(testers: int) -> (possible, schedule, decoder)
```

- `possible`: `True` if a plan exists (2^testers >= 1000), otherwise `False`.
- `schedule`: a list of length `testers`; `schedule[i]` is the sorted list of
  barrels tester `i` drinks from.
- `decoder`: a function that takes the set of indices of the testers who died
  and returns the index of the poisoned barrel. It raises `ValueError` for a
  tester index that does not exist or for an outcome that does not match any
  barrel. An empty set of deaths decodes to barrel 0.
- When no plan exists (for example `testers = 8`, or `testers <= 0`), the result
  is `(False, None, None)`.

## Notes

- The resulting plan is the same as binary encoding (tester `i` drinks barrel
  `b` if and only if bit `i` of `b` is set). The divide-and-conquer structure
  lies in the recursive construction of the schedule and the recursive decoding.
- The full list of assumptions and design decisions is in
  `Task7_poisoned_wine_assumptions.txt`.
