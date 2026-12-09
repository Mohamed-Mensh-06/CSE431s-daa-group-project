#include <iostream>
#include <vector>
using namespace std;

bool seatKnightsHelper(int n, vector<vector<bool>>& friends, int mask, int last, vector<vector<int>>& memo, vector<vector<int>>& parent, int& lastKnight);
vector<int> seatKnights(int n ,vector<vector<bool>>& friends);
int main() {

  int n = 5;

vector<vector<bool>> friends = {
   
    {0,0,1,1,1},
    {0,0,1,1,1},
    {1,1,0,0,1},
    {1,1,0,0,1},
    {1,1,1,1,0}

};
    vector<int> result = seatKnights(n, friends);


    cout << "Seating arrangement of knights: " << endl;
    for (int i = 0; i < result.size(); i++) {
        cout << result[i] << endl;
    }
}

bool seatKnightsHelper(int n, vector<vector<bool>>& friends, int mask, int last, vector<vector<int>>& memo, vector<vector<int>>& parent, int& lastKnight){

    if (mask == (1 << n) - 1  && friends[last][0] == true){
        lastKnight = last;
        return true;
    }

    if (memo[mask][last] != -1){
    return memo[mask][last];
    }

    for (int i=0; i < n; i++){
        if ((mask & (1 << i)) == 0 && friends[last][i] == true){
            int newMask = mask | (1 << i);
            
            bool result = seatKnightsHelper(n, friends, newMask, i, memo, parent, lastKnight);
            if (result == true){
               parent[newMask][i] = last;
                memo[mask][last] = true;
                return true;
            }
        }
    }

    memo[mask][last] = false;
    return false;

}

vector<int> seatKnights(int n ,vector<vector<bool>>& friends)
{

    if (n < 3) 
    {
    return {};
    }

    vector<vector<int>> memo(1 << n, vector<int>(n, -1));
    vector<vector<int>> parent(1 << n, vector<int>(n, -1));
    vector<int> seatKnights(n, 0);
    int lastKnight = 0;
    

    for ( int i=1; i < n; i++){
        int mask = 1;
        if (friends[0][i] == true){
            mask |= (1 << i);
            parent[mask][i] = 0;
            bool result= seatKnightsHelper(n, friends, mask, i, memo, parent , lastKnight);
            if (result == true){
                int currentMask = (1 << n) - 1;
                int currentLast = lastKnight;
                for (int j = n - 1; j >= 1; j--) {
                    seatKnights[j] = currentLast;
                    int previous = parent[currentMask][currentLast];
                    currentMask ^= (1 << currentLast);
                    currentLast = previous;
                }
                seatKnights[0] = 0;
                return seatKnights;

            }
    
        }
    }

    return {};

}



