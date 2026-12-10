"""Task 7 - test cases with printed output (used for the report screenshots)."""
from Task7_poisoned_wine import designWineTests, simulate_deaths


def case(title, testers, poisoned=None):
    print(f"=== {title} ===")
    print(f"Input: testers = {testers}" + (f", poisoned barrel = {poisoned}" if poisoned is not None else ""))
    possible, schedule, decoder = designWineTests(testers)
    print(f"possible = {possible}")
    if not possible:
        print(f"schedule = {schedule}, decoder = {decoder}")
        print()
        return
    print(f"barrels per tester = {[len(s) for s in schedule]}")
    if poisoned is not None:
        dead = simulate_deaths(schedule, poisoned)
        print(f"dead testers (after 30 days) = {sorted(dead)}")
        print(f"decoder output = {decoder(dead)}")
        print("correct" if decoder(dead) == poisoned else "WRONG")
    print()


case("Test 1: 10 testers, barrel 357", 10, 357)
case("Test 2: 10 testers, barrel 0 (nobody dies)", 10, 0)
case("Test 3: 10 testers, barrel 999 (last barrel)", 10, 999)
case("Test 4: 8 testers (not enough)", 8)
case("Test 5: 0 testers (edge case)", 0)

# all barrels
possible, schedule, decoder = designWineTests(10)
ok = all(decoder(simulate_deaths(schedule, b)) == b for b in range(1000))
print(f"=== Test 6: all 1000 barrels with 10 testers ===")
print(f"all identified correctly = {ok}")
