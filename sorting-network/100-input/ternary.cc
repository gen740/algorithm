// Independent expectation check. Give exactly one key value 1 (marked);
// the others are 0 or 2. Count a swap when its larger key is the mark.
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
#include <algorithm>
#include <string>
using namespace std;
using Count = __uint128_t;
using State = array<unsigned char, 100>;
int main() {
    int n, b, m;
    cin >> n >> b >> m;
    vector<vector<int>> g(b);
    for (auto& v : g) {
        int r;
        cin >> r;
        v.resize(r);
        for (auto& i : v)
            cin >> i;
    }
    vector<pair<int, int>> pairs(m);
    for (auto& [a, c] : pairs)
        cin >> a >> c;
    Count ways[26][26] = {};
    for (int j = 0; j <= 25; j++) {
        ways[j][0] = 1;
        for (int k = 1; k <= j; k++)
            ways[j][k] = ways[j - 1][k - 1] + ways[j - 1][k];
    }
    vector<array<Count, 100>> sums(m);
    array<Count, 100> coverage{};
    for (int special = 0; special < b; special++) {
        auto enumerate = [&](auto&& self, int k, int lows, Count count, State x) -> void {
            if (k < b) {
                int size = g[k].size(), mark = (k == special);
                for (int z = 0; z <= size - mark; z++) {
                    for (int j = 0; j < size; j++)
                        x[g[k][j]] = j < z ? 0 : j < z + mark ? 1 : 2;
                    Count w = ways[size][z] * (mark ? size - z : 1);
                    self(self, k + 1, lows + z, count * w, x);
                }
                return;
            }
            coverage[lows] += count;
            for (int j = 0; j < m; j++) {
                auto [a, c] = pairs[j];
                if (x[a] > x[c]) {
                    if (x[a] == 1)
                        sums[j][lows] += count;
                    swap(x[a], x[c]);
                }
            }
            assert(is_sorted(x.begin(), x.begin() + n));
        };
        enumerate(enumerate, 0, 0, 1, {});
    }
    auto emit = [&](auto& row) {
        for (int i = 0; i < n; i++) {
            string s;
            Count k = row[i];
            do {
                s += char('0' + k % 10);
                k /= 10;
            } while (k);
            reverse(s.begin(), s.end());
            cout << s << " ";
        }
        cout << "\n";
    };
    emit(coverage);
    for (auto& v : sums)
        emit(v);
}
