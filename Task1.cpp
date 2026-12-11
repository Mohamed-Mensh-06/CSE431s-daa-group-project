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
    for (int i = 0; i < n; i++) {
        if (coins[i] == 'h') {
            return i;
        }
    }
    return -1;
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
    cout << "enter Number of coins: ";

    cin >> n;


    if (n <= 0) {
        cout << "invalid input\n";
        return 0;
    }
    cout<<"enter coins (eg. t h h h): ";

    char coins[n];
    for (int i = 0; i < n; i++) {
        cin >> coins[i];
    }

    removeCoins(n, coins);

    return 0;
}