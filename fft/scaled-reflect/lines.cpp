// Group earlier normalized points by slope to each new point.
// Prefix products allow one modular inversion per pivot.
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
constexpr int p = 998244353, H = 1 << 17;
int mul(int64_t a, int64_t b) { return a*b % p; }
int inv(int x) {
    int a = 1;
    for (int t = p-2; t; t >>= 1, x = mul(x,x))
        if (t & 1) a = mul(a,x);
    return a;
}

int main() {
    vector<int> x, y;
    int a, b;
    while (cin >> a >> b) {
        if (a < 0 || b < 0 || a >= p || b >= p) return 1;
        x.push_back(a);
        y.push_back(b);
    }
    int n = x.size();
    if (n != 2048 + 21838) return 1;
    vector<int> prefix(n), dx(n), head(H), link(n), stamp(H,-1), key(H);
    for (int i = 2048; i < n; ++i) {
        int s = 1;
        for (int j = 0; j < i; ++j) {
            prefix[j] = s;
            dx[j] = (p+x[i]-x[j]) % p;
            if (dx[j]) s = mul(s,dx[j]);
        }
        s = inv(s);
        for (int j = i-1; j >= 0; --j) {
            // p denotes a vertical line. Resolve hash collisions by exact slope.
            int r = dx[j] ? mul(mul(s,prefix[j]),p+y[i]-y[j]) : p;
            if (dx[j]) s = mul(s,dx[j]);
            unsigned h = uint32_t(r*2654435761u) >> 15;
            while (stamp[h] == i && key[h] != r) h = (h+1) & (H-1);
            if (stamp[h] != i) {
                head[h] = -1;
                stamp[h] = i;
                key[h] = r;
            }
            for (int k = head[h]; k >= 0; k = link[k])
                cout << i+1 << " " << j+1 << " " << k+1 << "\n";
            link[j] = head[h];
            head[h] = j;
        }
    }
    return cout.flush() ? 0 : 1;
}
