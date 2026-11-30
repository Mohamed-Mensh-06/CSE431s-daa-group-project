#include <iostream>
#include <vector>
using namespace std;

// output flags
vector<int> flips;

char flip(char coin) {
    if (coin == ' ') {
        return ' ';
    }
    return (coin == 'h' ? 't' : 'h');
}

bool invalid(int n, char checkCoins[]) {
    int counter = 0;
    for (int i = 0; i < n; i++) {
        if (checkCoins[i] == ' ') {
            counter++;
        }
    }
    return (counter == n ? 0 : 1);
}

int pickHead(int n, char coins[]) {
    int fallback = -1;
    for (int i = 0; i < n; i++) {
        if (coins[i] == 'h') {
            if (fallback == -1) fallback = i;

            bool leftHead = (i - 1 >= 0 && coins[i - 1] == 'h');
            bool rightHead = (i + 1 < n && coins[i + 1] == 'h');

            // Prefer an 'h' that won't turn an adjacent 'h' into 't'
            if (!leftHead && !rightHead) {
                return i;
            }
        }
    }
    return fallback;
}

void removeCoins(int n, char coins[]) { // -> (possible: bool, flips: int[])
    if (!invalid(n, coins)) {
        cout << "possible: True\n";
        for (auto idx : flips) {
            cout << idx << " ";
        }
        cout << "\n";
        return;
    }

    int H_index = pickHead(n, coins);

    if (H_index == -1) {
        cout << "possible: False\n";
        return;
    }

    flips.push_back(H_index);
    coins[H_index] = ' ';

    if (H_index - 1 >= 0) {
        coins[H_index - 1] = flip(coins[H_index - 1]);
    }
    if (H_index + 1 < n) {
        coins[H_index + 1] = flip(coins[H_index + 1]);
    }

    removeCoins(n, coins);
}

int main() {
    int n;
    cin >> n;

    if (n <= 0) {
        cout << "invalid input\n";
        return 0;
    }

    char coins[n];
    for (int i = 0; i < n; i++) {
        cin >> coins[i];
    }

    removeCoins(n, coins);

    return 0;
}