// SPDX-License-Identifier: Apache-2.0
#pragma once
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <ctime>
#include <fstream>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <tuple>
#include <unordered_map>
#include <vector>
#ifdef NDEBUG
#error "Build with checks enabled"
#endif
using namespace std;
using I = int64_t;
using Key = unsigned __int128;
constexpr int MAXN = 11;
constexpr I INF = 1LL << 60;
struct Hash {
    size_t operator()(Key key) const {
        uint64_t h = uint64_t(key) + uint64_t(key >> 64) * 0x9e3779b97f4a7c15ULL;
        h = (h ^ (h >> 30)) * 0xbf58476d1ce4e5b9ULL;
        h = (h ^ (h >> 27)) * 0x94d049bb133111ebULL;
        return h ^ (h >> 31);
    }
};
I base(I w) {
    int b = bit_width(uint64_t(w - 1));
    return (b + 1) * w - (I(1) << b);
}
struct Pos {
    int n = 0;
    unsigned pre[MAXN]{}, suc[MAXN]{};
    Pos step(int x, int y) const {
        Pos p = *this;
        const unsigned a = pre[x] | 1u << x, b = suc[y] | 1u << y;
        for (unsigned m = a; m; m &= m - 1)
            p.suc[countr_zero(m)] |= b;
        for (unsigned m = b; m; m &= m - 1)
            p.pre[countr_zero(m)] |= a;
        return p;
    }
    unsigned free(int x) const { return ((1u << n) - 1) ^ (pre[x] | suc[x] | 1u << x); }
    // Only a sufficient test for isomorphism. Failure to merge is harmless.
    Key normalize() {
        int parity = 0;
        for (int i = 0; i < n; ++i) {
            int a = popcount(pre[i]), b = popcount(suc[i]);
            parity += a * a - b * b;
        }
        if (parity < 0) {
            swap(pre, suc);
        }
        array<int, MAXN> ord{};
        int score[MAXN], k = 0;
        for (int i = 0; i < n; ++i) {
            if (!free(i))
                continue;
            int a = popcount(pre[i]), b = popcount(suc[i]);
            int c = 0, d = 0;
            for (unsigned u = pre[i]; u; u &= u - 1)
                c += popcount(suc[countr_zero(u)]);
            for (unsigned u = suc[i]; u; u &= u - 1)
                d += popcount(pre[countr_zero(u)]);
            score[i] = ((a * 16 + 15 - b) * 256 + c) * 256 + d;
            int j = k++;
            while (j && score[i] < score[ord[j - 1]]) {
                ord[j] = ord[j - 1];
                --j;
            }
            ord[j] = i;
        }
        Pos p;
        p.n = k;
        int tr[MAXN]{};
        for (int j = 0; j < k; ++j)
            tr[ord[j]] = 1u << j;
        Key key = k;
        for (int j = 0; j < k; ++j) {
            int x = ord[j];
            for (unsigned u = pre[x]; u; u &= u - 1)
                p.pre[j] |= tr[countr_zero(u)];
            for (unsigned u = suc[x]; u; u &= u - 1)
                p.suc[j] |= tr[countr_zero(u)];
            assert(p.pre[j] < (1u << j));
            key = (key << j) | p.pre[j];
        }
        *this = p;
        return key;
    }
};
struct Action {
    int x, y;
    I a, b, loss;
};
struct Counts {
    I visits = 0, hits = 0, failhits = 0, expanded = 0, legal = 0, proposals = 0, discard = 0,
      ideals = 0;
} stats;
// Reachable ideals only. Count all possible splits from the same survey.
struct Survey {
    I suffix[1 << MAXN]{}, prefix[1 << MAXN]{};
    int list[1 << MAXN], num;
    unsigned next[1 << MAXN];
    I count(Pos const& p, unsigned m, int all) {
        if (suffix[m])
            return suffix[m];
        unsigned u = 0;
        for (unsigned r = all ^ m; r; r &= r - 1) {
            int i = countr_zero(r);
            if (!(p.pre[i] & ~m))
                u |= 1u << i;
        }
        next[m] = u;
        I w = (m == unsigned(all));
        for (unsigned t = u; t; t &= t - 1)
            w += count(p, m | (t & -t), all);
        list[num++] = m;
        return suffix[m] = w;
    }
    int build(Pos const& p, I ways, Action* out) {
        num = 0;
        I w = count(p, 0, (1 << p.n) - 1);
        assert(w == ways);
        I less[MAXN][MAXN]{};
        prefix[0] = 1;
        for (int l = num - 1; l >= 0; --l) {
            int m = list[l];
            for (unsigned t = next[m]; t; t &= t - 1) {
                int x = countr_zero(t);
                unsigned z = m | 1u << x;
                I r = suffix[z] * prefix[m];
                prefix[z] += prefix[m];
                for (unsigned u = p.free(x) & ~m; u; u &= u - 1)
                    less[x][countr_zero(u)] += r;
            }
        }
        stats.ideals += num;
        for (int i = 0; i < num; ++i)
            prefix[list[i]] = suffix[list[i]] = 0;
        int cnt = 0;
        for (int x = 0; x < p.n; ++x) {
            bool skip = false;
            for (int i = 0; i < x; ++i)
                if (p.pre[i] == p.pre[x] && p.suc[i] == p.suc[x]) {
                    skip = true;
                    break;
                }
            if (skip)
                continue;
            for (int y = x + 1; y < p.n; ++y)
                if (p.free(x) >> y & 1) {
                    bool skip2 = false;
                    for (int i = 0; i < y; ++i)
                        if (i != x && p.pre[i] == p.pre[y] && p.suc[i] == p.suc[y]) {
                            skip2 = true;
                            break;
                        }
                    if (skip2)
                        continue;
                    I a = less[x][y], b = less[y][x];
                    assert(a + b == w && a && b);
                    Action q{x, y, a, b, w + base(a) + base(b) - base(w)};
                    if (a < b) {
                        swap(q.x, q.y);
                        swap(q.a, q.b);
                    }
                    out[cnt++] = q;
                }
        }
        stats.legal += cnt;
        return cnt;
    }
} survey;
struct Entry {
    I value = 0;
    int x = -1, y = -1;
    bool solved() const { return x >= 0; }
};

int shorter(int h) { return h < 0 ? -1 : h - 1; }
Key key_with_depth(Key k, int h) {
    if (h < 0)
        return k;
    assert(k < (Key(1) << 70) && h <= 31);
    return k | (Key(h) << 70);
}
template <class Map> struct Program {
    Map const& memo;
    unordered_map<Key, int, Hash> saved;
    ofstream out;
    using Address = Key (*)(Key, int);
    Address address;
    Program(Map const& m, const string& name, Address fn = key_with_depth)
        : memo(m), out(name), address(fn) {
        assert(out);
    }
    void emit(Pos p, int h = -1) {
        Key k = address(p.normalize(), h);
        if (p.n == 0 || saved.contains(k))
            return;
        saved[k] = saved.size() + 1;
        auto e = memo.at(k);
        assert(e.solved());
        constexpr char digits[] = "0123456789abcdef";
        out << digits[e.x] << digits[e.y];
        if (saved.size() % 40 == 0)
            out << '\n';
        emit(p.step(e.x, e.y), shorter(h));
        emit(p.step(e.y, e.x), shorter(h));
    }
    size_t finish(Pos p, int h = -1) {
        emit(p, h);
        if (saved.size() % 40)
            out << '\n';
        out.close();
        assert(out);
        return saved.size();
    }
};
