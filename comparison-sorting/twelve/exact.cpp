// SPDX-License-Identifier: Apache-2.0
#include "state.hpp"
// 16 bytes per slot, enough to retain the complete state key and height.
// A full table is a hard stop. No eviction or probabilistic equality.
struct Dense {
    struct Slot {
        uint64_t lo, hi;
    };
    uint64_t mask;
    Slot* slots;
    uint64_t used = 0;
    void init(int n) {
        int bits = n <= 8 ? 16 : n <= 10 ? 21 : n == 11 ? 24 : 27;
        mask = (uint64_t(1) << bits) - 1;
        slots = static_cast<Slot*>(calloc(mask + 1, sizeof(Slot)));
        if (!slots)
            throw bad_alloc();
    }
    ~Dense() { std::free(slots); }
    Slot& lookup(Key k) const {
        uint64_t i = Hash{}(k)&mask;
        uint64_t lo = k;
        uint64_t hi = k >> 64;
        assert(k && hi < 4096);
        for (;;) {
            auto& a = slots[i];
            if (a.hi == 0 || (a.lo == lo && (a.hi & 4095) == hi))
                return a;
            i = (i + 1) & mask;
        }
    }
    bool get(Key k, Entry& e) const {
        auto& s = lookup(k);
        if (s.hi == 0)
            return false;
        e.value = s.hi >> 20;
        e.x = int((s.hi >> 12) & 15) - 1;
        e.y = int((s.hi >> 16) & 15) - 1;
        return true;
    }
    void put(Key k, Entry e) {
        auto& s = lookup(k);
        if (!s.hi) {
            if (++used > mask * 7 / 8)
                throw runtime_error("state table full");
            if (used % 5000000 == 0)
                cerr << "memo " << used << " candidates " << stats.proposals << " CPU "
                     << double(clock()) / CLOCKS_PER_SEC << endl;
        }
        s.lo = k;
        e.value = min<I>(e.value, UINT32_MAX);
        s.hi = (k >> 64) | (uint64_t(e.x + 1) << 12) | (uint64_t(e.y + 1) << 16) |
               (uint64_t(e.value) << 20);
        assert(e.value < (1LL << 44) && s.hi != 0);
    }
    Entry at(Key k) const {
        Entry out;
        if (!get(k, out))
            throw runtime_error("missing memo");
        return out;
    }
    size_t size() const { return used; }
} memo;
I solve(Pos p, I w, I cap, int h) {
    ++stats.visits;
    if (w == 1)
        return 0;
    if (h >= 0 && w > (I(1) << h))
        return INF;
    Key k = key_with_depth(p.normalize(), h);
    Entry prev;
    I proved = 0;
    if (memo.get(k, prev)) {
        if (prev.solved()) {
            ++stats.hits;
            return prev.value;
        }
        proved = prev.value;
        if (proved > cap) {
            ++stats.failhits;
            return proved;
        }
    }
    ++stats.expanded;
    Action options[MAXN * (MAXN - 1) / 2];
    int cnt = survey.build(p, w, options);
    sort(options, options + cnt, [](auto const& a, auto const& b) {
        return tie(a.loss, a.a, a.x, a.y) < tie(b.loss, b.a, b.x, b.y);
    });
    Entry res;
    I limit = cap, lb = INF;
    for (int i = 0; i < cnt; ++i) {
        auto& q = options[i];
        if (h >= 0 && q.a > (I(1) << (h - 1))) {
            ++stats.discard;
            continue;
        }
        if (q.loss > limit) {
            lb = min(lb, q.loss);
            ++stats.discard;
            continue;
        }
        ++stats.proposals;
        I a = solve(p.step(q.x, q.y), q.a, limit - q.loss, shorter(h));
        I b = 0;
        if (a + q.loss <= limit)
            b = solve(p.step(q.y, q.x), q.b, limit - q.loss - a, shorter(h));
        I val = q.loss + a + b;
        lb = min(lb, val);
        if (val <= limit) {
            res = {val, q.x, q.y};
            if (val == proved)
                break;
            limit = val - 1;
        }
    }
    assert(lb >= proved);
    res.value = lb;
    memo.put(k, res);
    return lb;
}

int main(int argc, char** argv) {
    if (argc != 6)
        return 2;
    int n = atoi(argv[1]);
    I cap = atoll(argv[2]);
    int height = atoi(argv[3]);
    assert(n > 1 && n <= 12 && height >= -1 && height <= 31 && cap >= 0 && cap < UINT32_MAX);
    memo.init(n);
    I w = 1;
    for (int i = 2; i <= n; ++i)
        w *= i;
    Pos p;
    p.n = n;
    clock_t start = clock();
    I value = solve(p, w, cap, height);
    size_t size = 0;
    if (value <= cap)
        size = Program(memo, argv[4]).finish(p, height);
    ofstream hints(argv[5], ios::binary);
    for (unsigned i = 0; i <= memo.mask; ++i) {
        auto& slot = memo.slots[i];
        if (!slot.hi)
            continue;
        Key key = slot.lo | (Key(slot.hi & 4095) << 64);
        uint32_t gap = slot.hi >> 20;
        if (gap > 0) {
            hints.write(reinterpret_cast<const char*>(&key), 16);
            hints.write(reinterpret_cast<const char*>(&gap), 4);
        }
    }
    hints.close();
    assert(hints);
    cout << n << " height " << height << " cap " << cap << " gap " << value << " lower "
         << base(w) + value << " entries " << memo.size() << " visits " << stats.visits
         << " exact_hits " << stats.hits << " neg_hits " << stats.failhits << " opened "
         << stats.expanded << " pairs " << stats.legal << " proposals " << stats.proposals
         << " skip " << stats.discard << " ideals " << stats.ideals << " cert " << size << " CPU "
         << double(clock() - start) / CLOCKS_PER_SEC << endl;
    return value <= cap ? 0 : 1;
}
