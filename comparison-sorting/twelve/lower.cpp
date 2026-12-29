// SPDX-License-Identifier: Apache-2.0
// Check every hint used, from leaves to root.
#include "relation.hpp"
#include <map>
using namespace average_sort;

struct Claim {
    Word lo;
    uint16_t hi;
    bool verified;
    uint32_t excess;
};
struct TableOfClaims {
    std::vector<Claim> rows;
    void init(size_t count) { rows.resize(std::bit_ceil(count * 5 / 4 + 2)); }
    Claim& lookup(Code k) {
        demand(k < (Code(1) << 75));
        Word x = Word(k) ^ (Word(k >> 64) * 0x243f6a8885a308d3ULL);
        x = (x ^ (x >> 32)) * 0xd6e8feb86659fd93ULL;
        size_t i = (x ^ (x >> 32)) & (rows.size() - 1);
        while (rows[i].excess && (rows[i].lo != Word(k) || rows[i].hi != Word(k >> 64)))
            i = (i + 1) & (rows.size() - 1);
        return rows[i];
    }
    void add(Code k, uint32_t cost) {
        auto& row = lookup(k);
        demand(!row.excess && cost);
        row = Claim{Word(k), uint16_t(k >> 64), false, cost};
    }
} claims;
Word nodes = 0, edges = 0, reads = 0;
Word minimum(Word w) {
    Word t = 1, depth = 0;
    while (t * 2 <= w) {
        t *= 2;
        ++depth;
    }
    return w * depth + 2 * (w - t);
}
using Table = std::array<std::array<Word, N>, N>;
// Examine maximal elements, in descending order of the unknown keys.
// Each placement uniquely fixes all comparisons with remaining vertices.
struct Extensions {
    Word ways[1 << N]{}, reach[1 << N]{};
    int order[1 << N]{}, used;
    Word visit(State const& u, Mask rem) {
        if (ways[rem])
            return ways[rem];
        Word r = !rem;
        for (Mask z = rem; z; z &= z - 1)
            if (!(rem & u.higher[countr_zero(z)]))
                r += visit(u, rem ^ (z & -z));
        order[used++] = rem;
        return ways[rem] = r;
    }
    void fill(State const& u, Word expected, Table& cnt) {
        used = 0;
        const Mask rem = (1u << u.n) - 1;
        demand(visit(u, rem) == expected);
        reach[rem] = 1;
        for (int k = used - 1; k >= 0; --k) {
            Mask s = order[k];
            for (Mask z = s; z; z &= z - 1) {
                int j = countr_zero(z);
                if (s & u.higher[j])
                    continue;
                Mask t = s ^ (1u << j);
                reach[t] += reach[s];
                for (Mask w = t; w; w &= w - 1)
                    cnt[countr_zero(w)][j] += reach[s] * ways[t];
            }
        }
        demand(reach[0] == expected);
        for (int k = 0; k < used; ++k)
            reach[order[k]] = ways[order[k]] = 0;
    }
} ext;
template <class F> void choices(const State& u, Word w, F action) {
    Table cnt{};
    ext.fill(u, w, cnt);
    int considered = 0;
    int group[N]{};
    Mask covered[N]{};
    for (int i = 0; i < u.n; ++i) {
        group[i] = i;
        for (int j = 0; j < i; ++j)
            if (u.higher[j] == u.higher[i] && u.lower[j] == u.lower[i]) {
                group[i] = j;
                break;
            }
    }
    for (int i = 0; i < u.n; ++i)
        for (int j = i + 1; j < u.n; ++j) {
            if (u.higher[i] >> j & 1)
                continue;
            // A pair with an interchangeable earlier endpoint is covered by
            // the same transposition applied to the remaining comparisons.
            int aclass = group[i], bclass = group[j];
            if (covered[aclass] >> bclass & 1)
                continue;
            covered[aclass] |= 1u << bclass;
            covered[bclass] |= 1u << aclass;
            ++considered;
            Word a = cnt[i][j], b = cnt[j][i];
            demand(a && b && a + b == w);

            if (a < b)
                action(j, i, b, a);
            else
                action(i, j, a, b);
        }
    demand(considered > 0);
}
Word verify(Code key, Word w, int h) {
    if (w == 1)
        return 0;
    if (h >= 0) {
        if (w > (Word(1) << h))
            return UINT32_MAX;
        demand(h > 0);
        key |= Code(h) << 70;
    }
    ++reads;
    if (!key)
        return 0;
    Claim& c = claims.lookup(key);
    if (!c.excess)
        return 0;
    if (c.verified)
        return c.excess;
    ++nodes;
    State u = parse(key & ((Code(1) << 70) - 1));
    choices(u, w, [&](int i, int j, Word a, Word b) {
        ++edges;
        Word need = minimum(w) + c.excess;
        Word given = w + minimum(a) + minimum(b);
        if (given < need)
            given += verify(child(u, i, j), a, h - 1);
        if (given < need)
            given += verify(child(u, j, i), b, h - 1);
        demand(given >= need);
    });
    c.verified = true;
    return c.excess;
}

// A zero excess fixes the shape counts, but a balanced binary tree
// need not be implementable by comparisons. Test feasibility separately.
struct Index {
    size_t operator()(Code k) const {
        Word x = (k >> 64) ^ (Word(k) * 0x9e3779b97f4a7c15ULL);
        return x ^ (x >> 31);
    }
};
std::unordered_map<Code, bool, Index> reachable;
Word examined = 0;
bool fits(Code key, Word w) {
    if (w == 1)
        return true;
    if (auto it = reachable.find(key); it != reachable.end())
        return it->second;
    auto& c = claims.lookup(key);
    if (c.verified && c.excess)
        return false;
    State u = parse(key);
    std::vector<std::tuple<Word, int, int>> options;
    choices(u, w, [&](int i, int j, Word a, Word b) {
        if (w + minimum(a) + minimum(b) == minimum(w))
            options.emplace_back(a, i, j);
    });
    std::sort(options.begin(), options.end());
    bool found = false;
    for (auto [a, i, j] : options) {
        ++examined;
        if (fits(child(u, i, j), a) && fits(child(u, j, i), w - a)) {
            found = true;
            break;
        }
    }
    reachable.emplace(key, found);
    return found;
}

// Bounds on the number of leaves at each depth for *any* tree matching
// the verified lower bound. Do not assume that every possible tie is
// attainable, or that extrema at different depths can all occur at once.
struct Range {
    static constexpr int capacity = 12 * 11 / 2 + 1;
    std::array<Word, capacity> lo{}, hi{};
    // plus[k] says that exactly one more than the minimum number
    // of leaves at this depth is possible, at the same optimal mean.
    std::array<bool, capacity> plus{};
    bool possible = false;
};
std::map<Code, Range> memo;
Range envelope(Code key, Word w, Word gap) {
    Range out;
    if (!gap) {
        // Equality with the unrestricted binary tree bound forces a
        // particular two-level depth histogram (one level for powers of 2).
        int h = std::bit_width(w - 1);
        out.possible = fits(key, w);
        out.lo[h] = out.hi[h] = 2 * w - (Word(1) << h);
        if (h)
            out.lo[h - 1] = out.hi[h - 1] = (Word(1) << h) - w;
        return out;
    }
    if (auto it = memo.find(key); it != memo.end())
        return it->second;
    auto& claim = claims.lookup(key);
    demand(claim.verified && claim.excess == gap);
    State u = parse(key);
    choices(u, w, [&](int i, int j, Word a, Word b) {
        Word need = minimum(w) + gap;
        Word given = w + minimum(a) + minimum(b);
        Word x = 0, y = 0;
        Code left = 0, right = 0;
        auto known = [&](Code k) -> Word {
            if (!k)
                return 0;
            auto& c = claims.lookup(k);
            return c.verified ? c.excess : 0;
        };
        // Every positive term came from an independently checked
        // inequality in verify. Using extra verified terms is safe.
        if (given <= need) {
            left = child(u, i, j);
            x = known(left);
            given += x;
        }
        if (given <= need) {
            right = child(u, j, i);
            y = known(right);
            given += y;
        }
        demand(given >= need);
        if (given != need)
            return;
        Range l = envelope(left, a, x), r = envelope(right, b, y);
        if (!l.possible || !r.possible)
            return;
        for (int k = 1; k < Range::capacity; ++k) {
            Word lo = l.lo[k - 1] + r.lo[k - 1];
            // For a fixed comparison the two counts add. Among
            // alternative comparisons take the union, tracking just
            // the minimum and membership of its immediate successor.
            const bool next = l.plus[k - 1] || r.plus[k - 1];
            if (!out.possible || lo < out.lo[k]) {
                out.plus[k] = next || (out.possible && out.lo[k] == lo + 1);
                out.lo[k] = lo;
            } else if (lo == out.lo[k]) {
                out.plus[k] = out.plus[k] || next;
            } else if (lo == out.lo[k] + 1) {
                out.plus[k] = true;
            }
            out.hi[k] = std::max(out.hi[k], l.hi[k - 1] + r.hi[k - 1]);
        }
        out.possible = true;
    });
    memo.emplace(key, out);
    return out;
}
int main(int argc, char** argv) try {
    if (argc < 4 || argc > 6)
        return 2;
    int height = argc >= 5 ? std::atoi(argv[4]) : -1;
    demand(height >= -1 && height <= 31);
    auto start = std::clock();
    int n = std::atoi(argv[1]);
    demand(2 <= n && n <= 12);
    Word total = std::strtoull(argv[2], nullptr, 10);
    std::ifstream in(argv[3], std::ios::binary);
    demand(bool(in));
    in.seekg(0, std::ios::end);
    size_t count = in.tellg();
    demand(count % 20 == 0 && count <= size_t(1 << 27) * 20);
    count /= 20;
    claims.init(count);
    in.seekg(0);
    Code key;
    uint32_t gap;
    while (in.read(reinterpret_cast<char*>(&key), 16)) {
        demand(bool(in.read(reinterpret_cast<char*>(&gap), 4)));
        claims.add(key, gap);
    }
    demand(in.eof() && !in.gcount());
    Start first(n, argc == 6 ? std::atoi(argv[5]) : 0);
    Word lower = minimum(first.ways) + verify(first.key, first.ways, height);
    demand(lower >= total);
    if (height == -1 && lower == total && argc != 6) {
        auto d = envelope(first.key, first.ways, lower - minimum(first.ways));
        demand(d.possible);
        if (n == 12)
            std::cout << "attains_min27_plus_one " << d.plus[27] << "\n";
        std::cout << "ranges";
        for (int i = 0; i < Range::capacity; ++i)
            if (d.hi[i])
                std::cout << " " << i << "=" << d.lo[i] << "," << d.hi[i];
        std::cout << " states " << memo.size() << " feasibility " << reachable.size()
                  << " zero_checks " << examined << "\n";
    }
    std::cout << "n " << n << " height " << height << " lower " << lower << " entries " << count
              << " verified " << nodes << " comparisons " << edges << " reads " << reads << " CPU "
              << double(std::clock() - start) / CLOCKS_PER_SEC << '\n';
} catch (std::exception const& error) {
    std::cerr << error.what() << '\n';
    return 1;
}
