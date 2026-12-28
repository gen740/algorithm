// Exact dense-equivalence certificate for rational row-separated determinants.
// Sum of squared coefficient errors via an integer Gram matrix.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>

using Wide = __int128_t;
using Row = std::array<long long, 9>;
using Square = std::array<Row, 9>;

void require(bool passed) {
    if (!passed) throw std::runtime_error("invalid certificate or nonzero error");
}

// Fraction-free elimination. All intermediates are bounded by products of
// minors of a 9 x 9 matrix with entries in {-1,0,1}, below 2*(9!)^2.
long long determinant(Square a, int n) {
    long long divisor = 1;
    int sign = 1;
    for (int i = 0; i+1 < n; ++i) {
        int j = i;
        while (j < n && a[j][i] == 0) ++j;
        if (j == n) return 0;
        if (j != i) {
            std::swap(a[i], a[j]);
            sign = -sign;
        }
        for (int r = i+1; r < n; ++r) {
            for (int c = i+1; c < n; ++c) {
                auto z = a[r][c]*a[i][i] - a[r][i]*a[i][c];
                require(z % divisor == 0);
                a[r][c] = z / divisor;
            }
        }
        divisor = a[i][i];
    }
    return sign*a[n-1][n-1];
}

struct Term {
    int weight;
    unsigned used[9]{}, negative[9]{};
};

int main() {
    int n = 0, count = 0, d = 0;
    std::cin >> n >> count >> d;
    require(n >= 3 && n <= 9 && count > 0 && count <= 30000 && d > 0 && d <= 1024);
    long long factorial = 1;
    for (int i = 1; i <= n; ++i) factorial *= i;
    // Absolute bound on the Gram sum is count^2 * 10^12 * 9^9 < 2^100.
    Wide error = Wide(d)*d*factorial;
    std::vector<Term> terms(count);
    for (auto &z : terms) {
        std::cin >> z.weight;
        require(z.weight >= -1000000 && z.weight <= 1000000 && z.weight != 0);
        Square a{};
        for (int i = 0; i < n; ++i) {
            for (int j = 0; j < n; ++j) {
                auto &v = a[i][j];
                std::cin >> v;
                require(v >= -1 && v <= 1);
                if (v != 0) z.used[i] |= 1u<<j;
                if (v < 0) z.negative[i] |= 1u<<j;
            }
            require(z.used[i]);
        }
        require(bool(std::cin));
        error -= 2*Wide(d)*z.weight*determinant(a, n);
    }
    std::string extra;
    require(!(std::cin >> extra));
    for (int i = 0; i < count; ++i) {
        auto &a = terms[i];
        for (int j = 0; j <= i; ++j) {
            auto &b = terms[j];
            int dot = 1;
            for (int k = 0; k < n && dot; ++k) {
                auto both = a.used[k] & b.used[k];
                auto flip = a.negative[k] ^ b.negative[k];
                dot *= std::popcount(both) - 2*std::popcount(both & flip);
            }
            error += Wide(dot)*a.weight*b.weight*(i == j ? 1 : 2);
        }
    }
    require(error == 0);
    std::cout << "verified " << n << ' ' << count << ' ' << d << '\n';
}
