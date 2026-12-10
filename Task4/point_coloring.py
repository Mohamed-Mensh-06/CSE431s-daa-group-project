# CSE431s - Design and Analysis of Algorithms
# Task 4: Point Coloring
# Technique: Iterative Improvement
#
# Run:  python point_coloring.py inputs/test1.txt

import sys
from collections import deque


def buildLines(points):
    """Group the points by line. Each point is on one horizontal and one vertical line.
    Example: {("y", 2): [0, 3], ("x", 5): [0, 1]}"""
    lines = {}
    for i, (x, y) in enumerate(points):
        lines.setdefault(("y", y), []).append(i)   # horizontal line
        lines.setdefault(("x", x), []).append(i)   # vertical line
    return lines


def otherLine(points, i, line):
    """Return the second line that passes through point i."""
    x, y = points[i]
    if line[0] == "y":
        return ("x", x)
    return ("y", y)


def opposite(color):
    return "W" if color == "B" else "B"


def findPath(points, lines, colors, balance, start):
    """BFS for a list of points to flip that fixes line 'start'.

    Colors must alternate along the path, so every line in the middle
    loses one color and gains it back (its balance does not change).
    """
    major = "B" if balance[start] > 0 else "W"     # the color we have too much of
    sign = 1 if major == "B" else -1

    parent = {start: None}                          # line -> (previous line, point used)
    queue = deque([start])

    while queue:
        line = queue.popleft()

        # lines parallel to start are left through a 'major' point,
        # lines perpendicular to start through a point of the other color
        sameDirection = (line[0] == start[0])
        wanted = major if sameDirection else opposite(major)

        for i in lines[line]:
            if colors[i] != wanted:
                continue
            nextLine = otherLine(points, i, line)
            if nextLine in parent:
                continue
            parent[nextLine] = (line, i)

            # can the path end here without making nextLine worse?
            b = sign * balance[nextLine]
            if nextLine[0] == start[0]:
                canStop = b < 0      # this line gains one more 'major' point
            else:
                canStop = b > 0      # this line loses one 'major' point

            if canStop:
                path = []
                current = nextLine
                while parent[current] is not None:
                    current, point = parent[current]
                    path.append(point)
                path.reverse()
                return path, nextLine

            queue.append(nextLine)

    return None   # never happens, see the proof in the report


def colorPoints(n, points, showSteps=False):
    """Return a list of 'B'/'W', one color for each point."""
    if n != len(points):
        raise ValueError("n does not match the number of points")
    if len(set(points)) != n:
        raise ValueError("points must be distinct")

    lines = buildLines(points)

    # Step 1: initial solution, all points are black
    colors = ["B"] * n
    balance = {line: len(lines[line]) for line in lines}    # (#black - #white)

    # Step 2: improve until every line is balanced
    iteration = 0
    if showSteps:
        print("Start: all black, total imbalance =", totalImbalance(balance))

    while True:
        # look for a line that breaks the rule
        bad = None
        for line in balance:
            if abs(balance[line]) >= 2:
                bad = line
                break
        if bad is None:
            break

        path, end = findPath(points, lines, colors, balance, bad)

        # flip all points on the path
        for i in path:
            change = -2 if colors[i] == "B" else 2
            x, y = points[i]
            balance[("y", y)] += change
            balance[("x", x)] += change
            colors[i] = opposite(colors[i])

        iteration += 1
        if showSteps:
            flipped = " -> ".join(str(points[i]) for i in path)
            print(f"Iteration {iteration}: fix line {bad[0]}={bad[1]}, "
                  f"flip {flipped}, total imbalance = {totalImbalance(balance)}")

    return colors


def totalImbalance(balance):
    """Objective function: sum of |black - white| over all lines."""
    return sum(abs(b) for b in balance.values())


def isValid(points, colors):
    """Check the answer from scratch, without using the algorithm's own counters."""
    for members in buildLines(points).values():
        black = sum(1 for i in members if colors[i] == "B")
        white = len(members) - black
        if abs(black - white) > 1:
            return False
    return True


def readInput(fileName):
    """File format: first line is n, then n lines of 'x y'."""
    with open(fileName) as f:
        n = int(f.readline())
        points = []
        for _ in range(n):
            x, y = f.readline().split()
            points.append((int(x), int(y)))
    return n, points


def printGrid(points, colors):
    """Draw the points, only rows and columns that contain points are shown."""
    xs = sorted(set(x for x, y in points))
    ys = sorted(set(y for x, y in points), reverse=True)
    colorAt = dict(zip(points, colors))
    for y in ys:
        row = [colorAt.get((x, y), ".").rjust(3) for x in xs]
        print(f"y={y:<3}|" + "".join(row))
    print("     +" + "---" * len(xs))
    print("   x= " + "".join(str(x).rjust(3) for x in xs))


def main():
    if len(sys.argv) != 2:
        print("Usage: python point_coloring.py <input file>")
        return

    n, points = readInput(sys.argv[1])
    print("n =", n)
    print("points =", points)
    print()
    colors = colorPoints(n, points, showSteps=True)
    print()
    print("colors =", colors)
    print()
    printGrid(points, colors)
    print()
    print("Valid coloring:", isValid(points, colors))


if __name__ == "__main__":
    main()
