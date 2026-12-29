// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "relation.hpp"
#include <functional>
#include <numeric>
#include <iterator>
#include <string>

namespace average_sort {
// The sorting program is a sequence of comparison pairs. On the first
// visit to a state, consume two hex digits, then visit the < and > branches
// in that order. The original key names are supplied through Route.
struct Digest {
    Word leaves = 1, length = 0;
    int low = 0, high = 0;
};
struct Index {
    size_t operator()(Code k) const {
        Word x = k ^ (k >> 64) * 0x9e3779b97f4a7c15ULL;
        x = (x ^ (x >> 29)) * 0xd6e8feb86659fd93ULL;
        return x ^ (x >> 33);
    }
};
class Sorter {
    struct Node {
        Digest digest;
        int x = -1, y = -1;
        Route path[2];
    };
    std::vector<Node> nodes{{}};
    int n;
    Start first;
    using Names = std::array<uint8_t, N>;

    template <class T, class Less>
    int run(int id, int size, const T& keys, Names& names, Less& less, bool reverse) const {
        if (!id)
            return 0;
        const auto& node = nodes[id];
        // This is the sole comparison of input keys at this node.
        int branch = (!less(keys[names[node.x]], keys[names[node.y]])) ^ reverse;
        const auto& r = node.path[branch];
        Names sub{};
        for (int i = 0; i < r.size; ++i)
            sub[i] = names[r.to_child[i]];
        int cost = run(r.next, r.size, keys, sub, less, reverse ^ r.flip);
        Names out{};
        for (int i = 0, j = 0; i < size; ++i) {
            if (r.to_result[i] < N)
                out[i] = names[r.to_result[i]];
            else {
                out[i] = sub[r.flip ? r.size - 1 - j : j];
                ++j;
            }
        }
        names = out;
        return cost + 1;
    }

public:
    Sorter(int size, const std::string& path, int height = -1) : n(size), first(n, 0) {
        demand(n >= 2 && n <= N && height >= -1 && height <= 63);
        std::ifstream source(path);
        std::unordered_map<Code, int, Index> saved;
        auto digit = [&] {
            char c;
            demand(bool(source >> c));
            if (c >= '0' && c <= '9')
                return c - '0';
            demand('a' <= c && c <= 'f');
            return c - 'a' + 10;
        };
        auto prove = [&](auto& self, Code key, int h) -> int {
            if (!key)
                return 0;
            demand(h != 0);
            Code address = h >= 0 ? (key | (Code(h) << 110)) : key;
            auto prev = saved.find(address);
            if (prev != saved.end())
                return prev->second;
            auto u = parse(key);
            Node v;
            v.x = digit();
            v.y = digit();
            demand(v.x < u.n && v.y < u.n && v.x != v.y);
            demand(!((u.higher[v.x] | u.lower[v.x]) >> v.y & 1));
            for (int side : {0, 1}) {
                auto& r = v.path[side];
                auto childKey = side ? child(u, v.y, v.x, &r) : child(u, v.x, v.y, &r);
                r.next = self(self, childKey, h - 1);
            }
            auto a = nodes[v.path[0].next].digest;
            auto b = nodes[v.path[1].next].digest;
            v.digest = {a.leaves + b.leaves, a.leaves + b.leaves + a.length + b.length,
                        1 + std::min(a.low, b.low), 1 + std::max(a.high, b.high)};
            int id = int(nodes.size());
            nodes.push_back(v);
            saved.emplace(address, id);
            return id;
        };
        int root = prove(prove, first.key, height);
        source >> std::ws;
        demand(source.eof() && root == int(nodes.size()) - 1 && digest().leaves == first.ways);
    }
    Digest digest() const { return nodes.back().digest; }
    size_t states() const { return nodes.size() - 1; }
    // Propagate all incoming path counts by depth. The same state may be
    // reached at different depths, and each such arrival must be charged.
    std::vector<Word> profile() const {
        const auto d = digest();
        std::vector<Word> now(nodes.size()), next(now.size()), result(d.high + 1);
        now.back() = 1;
        Word w = 0, length = 0;
        for (int depth = 0; depth <= d.high; ++depth) {
            result[depth] = now[0];
            w += now[0];
            length += now[0] * depth;
            std::fill(next.begin(), next.end(), 0);
            for (size_t i = 1; i < now.size(); ++i)
                if (now[i])
                    for (auto& route : nodes[i].path)
                        next[route.next] += now[i];
            now.swap(next);
        }
        demand(w == d.leaves && length == d.length);
        return result;
    }
    // Distinct keys. First n indices of the result are in ascending order.
    template <class T, class Less = std::less<>>
    std::pair<Names, int> order(const T& keys, Less less = {}) const {
        demand(int(std::size(keys)) == n);
        Names x{};
        std::iota(x.begin(), x.end(), 0);
        int cost = run(int(nodes.size()) - 1, n, keys, x, less, false);
        return {x, cost};
    }
};
} // namespace average_sort
