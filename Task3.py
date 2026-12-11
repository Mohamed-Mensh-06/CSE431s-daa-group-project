# task 3 - Security Switches Decrease and Conquer
# Switches are numbered 1..n from left to right so switch n is the rightmost one.


def turnOffSwitches(n):
    if n < 0:
        raise ValueError("n must be 0 or more")

    toggles = []


    def turn_off(k):
        if k == 0:
            return
        if k == 1:
            toggles.append(n)
            return
        turn_off(k - 2)           
        toggles.append(n - k + 1)  
        turn_on(k - 2)           
        turn_off(k - 1)          

    def turn_on(k):
        if k == 0:
            return
        if k == 1:
            toggles.append(n)
            return
        turn_on(k - 1)
        turn_off(k - 2)
        toggles.append(n - k + 1)
        turn_on(k - 2)

    turn_off(n)
    return len(toggles), toggles

def show_steps(n, toggles):
    state = [1] * n
    print("start  :", "".join(map(str, state)))
    for i, s in enumerate(toggles, 1):
        state[s - 1] = 1 - state[s - 1]
        print(f"move {i:2}: toggle {s} ->", "".join(map(str, state)))
if __name__ == "__main__":
    n = int(input("Enter n: "))
    moves, toggles = turnOffSwitches(n)
    print("minMoves =", moves)
    print("toggles  =", toggles)
    if 0 < moves <= 50:
        print()
        show_steps(n, toggles)
