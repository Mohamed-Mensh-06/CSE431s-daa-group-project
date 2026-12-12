#include <iostream>
#include <vector>
#include <unordered_map>
#include <utility>

using namespace std;

const int INF = 1e9;

// Board data for the current test case
vector<pair<int, int>> toothpicks;   // toothpicks[t] = (row, col) using alternating rows
vector<vector<int>> squareEdges;     // squareEdges[s] = toothpick IDs on the perimeter of square s
vector<long long> toothpickMask;     // toothpickMask[t] = bitmask of squares touching toothpick t

// Top-down DP memoization tables (same idea as MinCoinsDP in Lab 6)
// memo[remaining]   = minimum toothpicks needed to break all intact squares in 'remaining'
// choice[remaining] = which toothpick to remove first for state 'remaining'
unordered_map<long long, int> memo;
unordered_map<long long, int> choice;

int solveDP(long long remaining) {
    // Base case: no intact squares left
    if (remaining == 0) {
        return 0;
    }

    // Reuse saved answer if this subproblem was already solved
    if (memo.count(remaining)) {
        return memo[remaining];
    }

    // Pick the first square that is still intact (lowest set bit)
    int firstSquare = 0;
    while (((remaining >> firstSquare) & 1LL) == 0) {
        firstSquare++;
    }

    int best = INF;
    int bestToothpick = -1;

    // Try removing each toothpick on the perimeter of firstSquare
    for (int t : squareEdges[firstSquare]) {
        // Removing toothpick t breaks every square that contains t
        long long nextRemaining = remaining & (~toothpickMask[t]);
        int cost = 1 + solveDP(nextRemaining);

        if (cost < best) {
            best = cost;
            bestToothpick = t;
        }
    }

    memo[remaining] = best;
    choice[remaining] = bestToothpick;
    return best;
}

// Required function: breakAllSquares(n) -> removedToothpicks: (row, col)[]
// Coordinate convention (alternating rows, 0-based):
//   Even rows (0, 2, ..., 2n):     horizontal toothpicks, col = 0 .. n-1
//   Odd  rows (1, 3, ..., 2n - 1): vertical toothpicks,   col = 0 .. n
vector<pair<int, int>> breakAllSquares(int n) {
    if (n <= 0) {
        return {};
    }

    toothpicks.clear();
    squareEdges.clear();
    memo.clear();
    choice.clear();

    // Step 1: Index all toothpicks row by row
    // id[row][col] gives the integer ID of the toothpick at (row, col)
    vector<vector<int>> id(2 * n + 1, vector<int>(n + 1, -1));
    for (int row = 0; row <= 2 * n; row++) {
        int numCols = (row % 2 == 0) ? n : (n + 1);
        for (int col = 0; col < numCols; col++) {
            id[row][col] = (int)toothpicks.size();
            toothpicks.push_back({row, col});
        }
    }

    int totalToothpicks = (int)toothpicks.size();
    toothpickMask.assign(totalToothpicks, 0);

    // Step 2: Generate all squares of size k = 1..n (smallest squares first)
    for (int k = 1; k <= n; k++) {
        for (int r = 0; r <= n - k; r++) {
            for (int c = 0; c <= n - k; c++) {
                int s = (int)squareEdges.size();
                vector<int> edges;

                // Top and bottom horizontal edges (even rows)
                for (int j = 0; j < k; j++) {
                    edges.push_back(id[2 * r][c + j]);
                    edges.push_back(id[2 * (r + k)][c + j]);
                }

                // Left and right vertical edges (odd rows)
                for (int j = 0; j < k; j++) {
                    edges.push_back(id[2 * (r + j) + 1][c]);
                    edges.push_back(id[2 * (r + j) + 1][c + k]);
                }

                // Mark that each perimeter toothpick breaks square s
                for (int t : edges) {
                    toothpickMask[t] |= (1LL << s);
                }
                squareEdges.push_back(edges);
            }
        }
    }

    int totalSquares = (int)squareEdges.size();

    // Step 3: Solve DP starting with all S squares intact
    long long allSquares = (1LL << totalSquares) - 1;
    solveDP(allSquares);

    // Step 4: Reconstruct the minimum list of removed toothpicks
    vector<pair<int, int>> removedToothpicks;
    long long current = allSquares;
    while (current != 0) {
        int t = choice[current];
        removedToothpicks.push_back(toothpicks[t]);
        current = current & (~toothpickMask[t]);
    }

    return removedToothpicks;
}

// Independent verification: confirms every square (1x1 .. nxn) has >= 1 removed edge
bool verifySolution(int n, const vector<pair<int, int>>& removed) {
    vector<vector<bool>> isRemoved(2 * n + 1, vector<bool>(n + 1, false));
    for (auto p : removed) {
        isRemoved[p.first][p.second] = true;
    }

    for (int k = 1; k <= n; k++) {
        for (int r = 0; r <= n - k; r++) {
            for (int c = 0; c <= n - k; c++) {
                bool broken = false;
                for (int j = 0; j < k; j++) {
                    if (isRemoved[2 * r][c + j]) broken = true;
                    if (isRemoved[2 * (r + k)][c + j]) broken = true;
                    if (isRemoved[2 * (r + j) + 1][c]) broken = true;
                    if (isRemoved[2 * (r + j) + 1][c + k]) broken = true;
                }
                if (!broken) return false;
            }
        }
    }
    return true;
}

int main() {
    int n;
    cout << "Enter board size n: ";
    if (!(cin >> n)) {
        cout << "Invalid input.\n";
        return 1;
    }

    if (n <= 0) {
        cout << "Invalid input: n must be a positive integer.\n";
        return 0;
    }

    if (n > 5) {
        cout << "Board size n > 5 exceeds 64-bit bitmask limit (supported range: 1 to 5).\n";
        return 0;
    }

    vector<pair<int, int>> removed = breakAllSquares(n);

    cout << "Total squares: " << squareEdges.size() << "\n";
    cout << "Minimum toothpicks removed: " << removed.size() << "\n";
    cout << "DP states computed: " << memo.size() << "\n";
    cout << "Removed toothpicks (row, col): ";
    for (size_t i = 0; i < removed.size(); i++) {
        cout << "(" << removed[i].first << ", " << removed[i].second << ")";
        if (i + 1 < removed.size()) cout << ", ";
    }
    cout << "\n";
    cout << "All squares broken: " << (verifySolution(n, removed) ? "True" : "False") << "\n";

    return 0;
}
