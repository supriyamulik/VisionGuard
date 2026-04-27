#include <bits/stdc++.h>
using namespace std;

struct Cell
{
    int cost, x, y;
    bool operator>(const Cell &other) const
    {
        return cost > other.cost;
    }
};

int minCostPath(vector<vector<int>> &grid, int N, int M)
{
    vector<vector<int>> dist(N, vector<int>(M, INT_MAX));
    priority_queue<Cell, vector<Cell>, greater<Cell>> pq;

    dist[0][0] = grid[0][0];
    pq.push({grid[0][0], 0, 0});

    int dx[] = {0, 1, 1};
    int dy[] = {1, 0, 1};

    while (!pq.empty())
    {
        Cell current = pq.top();
        int cost = current.cost;
        int x = current.x;
        int y = current.y;
        pq.pop();

        if (x == N - 1 && y == M - 1)
            return cost;

        if (cost > dist[x][y])
            continue;

        for (int k = 0; k < 3; k++)
        {
            int nx = x + dx[k];
            int ny = y + dy[k];

            if (nx < N && ny < M)
            {
                // Diagonal condition
                if (k == 2 && ((grid[x][y] + grid[nx][ny]) % 2 != 0))
                    continue;

                int newCost = cost + grid[nx][ny];
                if (newCost < dist[nx][ny])
                {
                    dist[nx][ny] = newCost;
                    pq.push({newCost, nx, ny});
                }
            }
        }
    }
    return -1; // No valid path
}

int main()
{
    int N, M;
    cin >> N >> M;
    vector<vector<int>> grid(N, vector<int>(M));
    for (int i = 0; i < N; i++)
        for (int j = 0; j < M; j++)
            cin >> grid[i][j];

    cout << minCostPath(grid, N, M) << endl;
    return 0;
}
