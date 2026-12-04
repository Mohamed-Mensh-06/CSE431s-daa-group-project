"""
Task 7 - Poisoned Wine (Divide and Conquer)

Design decisions are documented in task7_poisoned_wine_assumptions.txt.

Idea: each tester answers one yes/no question about the poisoned barrel.
A tester drinks from every barrel where the answer would be "yes". If the
poisoned barrel is one of them, the tester dies (= yes); otherwise the tester
survives (= no). All testers drink at once (day 0) and the deaths are read at
day 30, so nobody waits for anyone else's result.

What each tester does (divide and conquer, one tester per halving level):
    - The top tester splits all barrels into a lower half and an upper half
      and drinks from the whole upper half.
        (Dies -> poison is in the upper half. Survives -> lower half.)
    - The next tester does the same split INSIDE each of those two halves:
      in each half, it drinks from the upper part of that half. So it drinks
      from two blocks, each half the size of the previous tester's block.
    - Each following tester again splits every block in two and drinks from
      the upper part of each, so it drinks from twice as many blocks as the
      tester before it, each block half as big.
    - The last tester splits blocks of two barrels and drinks from the second
      barrel of each pair.
    In the end every tester drinks from half of all barrels.

Example with 8 barrels (0-7) and 3 testers:
    tester 2 drinks: 4 5 6 7        (upper half of 0-7)
    tester 1 drinks: 2 3  6 7       (upper half of 0-3, upper half of 4-7)
    tester 0 drinks: 1  3  5  7     (upper barrel of each pair)
    If barrel 6 is poisoned, testers 2 and 1 die and tester 0 survives.
    Reading the deaths from the top tester down: upper half (4-7), then the
    upper pair (6-7), then the lower barrel of the pair -> barrel 6.

With 1000 barrels the same idea goes 10 levels deep (10 testers).
"""

NUM_BARRELS = 1000

# ANSWERS TO THE TASK QUESTIONS
#
# Can the king identify the poisoned barrel in time with 10 testers?
#   YES. The poison acts after 30 days and the feast is in 35 days (5 weeks),
#   so only one round of testing fits. All 10 testers drink at day 0 and the
#   deaths are read at day 30, leaving 5 days to spare. Ten testers give
#   2**10 = 1024 different death patterns, which is enough for 1000 barrels.
#
# Would 8 testers also suffice?
#   NO. Eight testers give only 2**8 = 256 different death patterns, which is
#   fewer than 1000 barrels, so some barrels would share the same pattern and
#   the poisoned one could not be identified for certain.
#
# Testing plans:
#   designWineTests(10) returns the plan (schedule) and the decoder.
#   designWineTests(8) returns (False, None, None) because no plan exists.


def designWineTests(testers: int):
    """Return (possible, schedule, decoder)."""
    # Not possible: no testers, or too few to tell 1000 barrels apart
    if testers <= 0 or 2 ** testers < NUM_BARRELS:
        return False, None, None

    schedule = _build_schedule(testers)
    decoder = _make_decoder(testers)
    return True, schedule, decoder


# ---------------------------------------------------------------------------
# Divide and Conquer: building the schedule
# ---------------------------------------------------------------------------
def _build_schedule(testers):
    schedule = [[] for _ in range(testers)]  # schedule[i] = barrels of tester i
    _build(0, testers, schedule)             # start with the whole range
    return schedule


def _build(lo, level, schedule):
    """Handle the range of 2**level barrels starting at lo, using `level` testers."""
    if level == 0 or lo >= NUM_BARRELS:      # one barrel left, or range is empty
        return

    half = 2 ** (level - 1)
    mid = lo + half                          # upper half starts here

    # Divide: the top tester of this level drinks from the upper half
    top_tester = level - 1
    for barrel in range(mid, min(mid + half, NUM_BARRELS)):
        schedule[top_tester].append(barrel)

    # Conquer: split both halves again with one fewer tester
    _build(lo, level - 1, schedule)
    _build(mid, level - 1, schedule)


# ---------------------------------------------------------------------------
# Divide and Conquer: decoding the results
# ---------------------------------------------------------------------------
def _make_decoder(testers):
    def decoder(dead):
        dead = set(dead)
        if any(t < 0 or t >= testers for t in dead):
            raise ValueError("tester index out of range")

        barrel = _decode(dead, testers, 0)
        if barrel >= NUM_BARRELS:
            raise ValueError("impossible outcome")
        return barrel

    return decoder


def _decode(dead, level, lo):
    """Mirror of _build: pick the upper or lower half at each level."""
    if level == 0:
        return lo                            # one barrel left

    half = 2 ** (level - 1)
    if (level - 1) in dead:                  # top tester died -> upper half
        lo += half
    return _decode(dead, level - 1, lo)      # continue with the chosen half


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------
def simulate_deaths(schedule, poisoned):
    """A tester dies if and only if the poisoned barrel is in their list."""
    return {i for i, barrels in enumerate(schedule) if poisoned in barrels}


def run_tests():
    # 10 testers: every barrel must be identified correctly
    possible, schedule, decoder = designWineTests(10)
    assert possible
    for barrel in range(NUM_BARRELS):
        assert decoder(simulate_deaths(schedule, barrel)) == barrel

    # Barrel 0: nobody dies
    assert simulate_deaths(schedule, 0) == set() and decoder(set()) == 0

    # 8 testers: 2**8 = 256 < 1000, not possible
    assert designWineTests(8) == (False, None, None)

    # Edge cases: zero or negative testers
    assert designWineTests(0) == (False, None, None)
    assert designWineTests(-3) == (False, None, None)

    # More testers than needed also works
    possible, schedule, decoder = designWineTests(11)
    assert possible
    for barrel in range(NUM_BARRELS):
        assert decoder(simulate_deaths(schedule, barrel)) == barrel

    # Invalid decoder inputs raise ValueError
    _, _, decoder = designWineTests(10)
    # {10} and {-1}: bad tester index; {9,8,7,6,5,3}: decodes to 1000 (too big)
    for bad in ({10}, {-1}, {9, 8, 7, 6, 5, 3}):
        try:
            decoder(bad)
            assert False, "expected ValueError"
        except ValueError:
            pass


if __name__ == "__main__":
    run_tests()
    print("All tests passed.")
    for t in (10, 8):
        print(f"{t} testers -> possible: {designWineTests(t)[0]}")
