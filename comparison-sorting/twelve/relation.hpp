// SPDX-License-Identifier: Apache-2.0
#pragma once
// Independent checking code. No search implementation is imported.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <cstdlib>
#include <ctime>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <tuple>
#include <unordered_map>
#include <vector>

namespace average_sort {
using std::countr_zero;
using std::popcount;
using Word = uint64_t;
using Code = unsigned __int128;
using Mask = unsigned;
constexpr int N = 15;
using Vec = std::array<Mask, N>;
struct State {
    int n = 0;
    Vec higher{}, lower{};
};
inline void demand(bool x) {
    if (!x)
        throw std::runtime_error("invalid comparison certificate");
}
// Canonical names need not identify all isomorphisms. Compress only
// after constructing an explicit permutation of uncertain vertices.
struct Route {
    std::array<uint8_t, N> to_child{}, to_result{};
    uint8_t size = 0;
    bool flip = false;
    int next = 0;
};
inline Code child(State const& u, int low, int high, Route* route = nullptr) {
    State v = u;
    for (int i = 0; i < u.n; ++i)
        if (i == low || ((u.higher[i] >> low) & 1)) {
            v.higher[i] |= (1u << high) | u.higher[high];
        }
    for (int i = 0; i < v.n; ++i) {
        v.lower[i] = 0;
        for (int j = 0; j < v.n; ++j)
            if (v.higher[j] >> i & 1)
                v.lower[i] |= 1u << j;
        demand(!((v.higher[i] | v.lower[i]) >> i & 1));
    }
    int delta = 0;
    for (int i = 0; i < v.n; ++i) {
        auto h = popcount(v.higher[i]), l = popcount(v.lower[i]);
        delta += (h + l) * (h - l);
    }
    if (route) {
        route->flip = delta > 0;
        route->to_result.fill(N);
        for (int i = 0; i < v.n; ++i)
            if (popcount(v.higher[i] | v.lower[i]) == v.n - 1)
                route->to_result[popcount(v.lower[i])] = i;
    }
    if (delta > 0)
        v.higher.swap(v.lower);
    std::array<int, N> permutation{};
    std::array<std::array<int, 5>, N> score{};
    int m = 0;
    for (int i = 0; i < v.n; ++i)
        if (popcount(v.higher[i] | v.lower[i]) < v.n - 1) {
            permutation[m++] = i;
            score[i] = {popcount(v.lower[i]), -popcount(v.higher[i]), 0, 0, i};
            for (int j = 0; j < v.n; ++j) {
                if (v.higher[j] >> i & 1)
                    score[i][2] += popcount(v.higher[j]);
                if (v.higher[i] >> j & 1)
                    score[i][3] += popcount(v.lower[j]);
            }
        }
    std::sort(permutation.begin(), permutation.begin() + m,
              [&](int i, int j) { return score[i] < score[j]; });
    if (route) {
        route->size = m;
        for (int i = 0; i < m; ++i)
            route->to_child[i] = permutation[i];
    }
    Code code = m;
    for (int i = 0; i < m; ++i) {
        for (int j = m - 1; j >= i; --j)
            demand(!(v.higher[permutation[j]] >> permutation[i] & 1));
        for (int j = i - 1; j >= 0; --j)
            code = 2 * code + ((v.higher[permutation[j]] >> permutation[i]) & 1);
    }
    return code;
}
// The prefix first compares k pairs and sorts their larger elements.
// Labels are the k smaller keys, the k larger keys in order, then the untouched keys.
struct Start {
    Route route;
    Word ways = 1;
    Code key;
    Start(int n, int k) {
        demand(n >= 2 && n <= N && k >= 0 && k <= (n - 1) / 2);
        for (int i = 2; i <= n; ++i)
            ways *= i;
        if (!k) {
            key = Code(n) << (n * (n - 1) / 2);
            for (int i = 0; i < n; ++i)
                route.to_child[i] = i;
            return;
        }
        State u;
        u.n = n;
        for (int i = 0; i < k; ++i) {
            ways /= 2 * (i + 1);
            for (int j = i; j < k; ++j) {
                u.higher[i] |= 1u << (j + k);
                if (i < j)
                    u.higher[i + k] |= 1u << (j + k);
            }
        }
        // The relation already contains 0 < k. Reapplying it normalizes the names.
        key = child(u, 0, k, &route);
        demand(route.size == n);
    }
};
inline State parse(Code k) {
    int n = 0;
    while (n <= N && k >> (n * (n - 1) / 2) != Word(n))
        ++n;
    demand(n >= 2 && n <= N);
    State u;
    u.n = n;
    for (int i = n - 1; i > 0; --i)
        for (int j = 0; j < i; ++j) {
            if (k & 1) {
                u.higher[j] |= 1u << i;
                u.lower[i] |= 1u << j;
            }
            k >>= 1;
        }
    demand(k == Word(n));
    for (int i = 0; i < n; ++i)
        for (int j = 0; j < i; ++j)
            if (u.lower[i] >> j & 1)
                demand(!(u.lower[j] & ~u.lower[i]));
    return u;
}
} // namespace average_sort
