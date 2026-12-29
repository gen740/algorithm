// Find compatible diagonal filters by matching their action on a tensor.
// Search uses binary linear algebra. The independent verifier uses only
// coefficient arithmetic in the Gaussian integers.
#include <array>
#include <bit>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
using Mask = unsigned;
constexpr int capacity = 11;  // graphs in a single word
using Table = std::array<Mask,capacity>;
int parity(Mask a) {return std::popcount(a) & 1;}

struct Frame {
    Table syndromes{}, flips{};
    std::string axes;
    int pairing(Mask x, Mask y) const {
        int bit = 0;
        while (y) {
            int i = std::countr_zero(y);
            if (!syndromes[i]) throw std::logic_error("outside the frame");
            y ^= syndromes[i];
            bit ^= parity(x & flips[i]);
        }
        return bit;
    }
};

struct Row {
    Mask residue, common, difference;
    void add(const Row& o) {
        residue ^= o.residue;
        common ^= o.common;
        difference ^= o.difference;
    }
};

struct Pair { Mask p{}, q{}; };

// Row-reduce a second basis modulo the first. A dependence gives a
// common syndrome x, together with the difference of the two lifts.
// On the intersection, x -> D(x,x) is a linear form. Remove one
// pivot to restrict D to its alternating part.
Pair compatible(int n, const Frame& a, const Frame& b) {
    std::array<Row,capacity> extra{}, kernel;
    Row diagonal{};
    int dim = 0;
    for (int i=0; i<n; ++i) {
        if (!b.syndromes[i]) continue;
        Row r{b.syndromes[i], 0, b.flips[i]};
        while (r.residue) {
            int j = std::countr_zero(r.residue);
            if (a.syndromes[j]) {
                r.add({a.syndromes[j], a.syndromes[j], a.flips[j]});
            } else if (extra[j].residue) {
                r.add(extra[j]);
            } else {
                extra[j] = r;
                break;
            }
        }
        if (r.residue) continue;
        if (parity(r.common & r.difference)) {
            if (!diagonal.common) {
                diagonal = r;
                continue;
            }
            r.add(diagonal);
        }
        for (int j=0; j<dim; ++j)
            if (parity(kernel[j].common & r.difference))
                return {kernel[j].common, r.common};
        kernel[dim++] = r;
    }
    return {};
}

struct Search {
    Table graph{};
    int n, cap;
    Frame current;
    bool real_only;
    std::array<std::vector<Frame>,capacity+1> frames;
    void visit(int j, int rank) {
        if (j==n) {
            frames[rank].push_back(current);
            return;
        }
        for (char label : {'Z','X','Y'}) {
            if (real_only && label=='Y') continue;
            Mask x = label=='Z' ? 0 : Mask(1)<<j;
            Mask p = (x ? graph[j] : 0) ^ (label=='X' ? 0 : Mask(1)<<j);
            while (p) {
                int k = std::countr_zero(p);
                if (!current.syndromes[k]) break;
                p ^= current.syndromes[k];
                x ^= current.flips[k];
            }
            current.axes[j] = label;
            if (!p) {
                visit(j+1,rank);
            } else if (rank<cap) {
                int k = std::countr_zero(p);
                current.syndromes[k] = p;
                current.flips[k] = x;
                visit(j+1,rank+1);
                current.syndromes[k] = current.flips[k] = 0;
            }
        }
    }
    void solve(int id, int size, uint64_t key, int lo, int hi, bool real) {
        real_only = real;
        n = size;
        if (n<2 || n>capacity || lo>hi || lo<1)
            throw std::invalid_argument("bad problem");
        int k = 0;
        for (int i=0; i<n; ++i) for (int j=i+1; j<n; ++j)
            if (key>>(k++)&1) {
                graph[i] |= Mask(1)<<j;
                graph[j] |= Mask(1)<<i;
            }
        if (key>>k) throw std::invalid_argument("bad key");
        current.axes.resize(n);
        cap = real ? n : std::min(n, int(std::bit_width(unsigned(hi-1)))+1);
        visit(0,0);
        int r=0;
        while (r<=cap && frames[r].empty()) ++r;
        if (r>cap) throw std::logic_error("upper bound not attained in one basis");
        int cost = 1<<r;
        uint64_t calls = 0, valid = 0;
        std::string a=frames[r][0].axes, b="-";
        Mask p=0,q=0;
        int alpha=0,beta=0,gamma=0;
        for (int y=std::max(r,2); y<=cap; ++y) {
            for (int x=std::max(r,2); x<=y; ++x) {
                int c=(1<<(x-2))+(1<<(y-2));
                if (c>=cost) break;
                for (const auto& f:frames[x]) {
                    for (const auto& h:frames[y]) {
                        if (x==y && &f>=&h) continue;
                        ++calls;
                        Pair hit=compatible(n,f,h);
                        if (!hit.p) continue;
                        if (++valid==1) {
                            a=f.axes; b=h.axes;
                            p=hit.p; q=hit.q; cost=c;
                            alpha=f.pairing(p,p);
                            beta=f.pairing(q,q);
                            gamma=(alpha+beta+2*f.pairing(p,q))%4;
                        }
                    }
                }
            }
        }
        if (cost<lo) throw std::logic_error("violates the lower bound");
        std::cout<<id<<'\t'<<n<<'\t'<<key<<'\t'<<lo<<'\t'<<hi<<'\t'<<(1<<r)
                 <<'\t'<<frames[r].size()<<'\t'<<calls<<'\t'<<valid<<'\t'
                 <<a<<'\t'<<b<<'\t'<<p<<'\t'<<q<<'\t'<<alpha<<'\t'<<beta
                 <<'\t'<<gamma<<'\t'<<cost<<'\n';
    }
};
}

int main(int argc,char** argv) {
    bool real = argc==2 && std::string(argv[1])=="--real";
    if (argc!=1 && !real) throw std::invalid_argument("expected --real or no arguments");
    int id,n,lo,hi;
    uint64_t k;
    std::cout<<"id\tn\tkey\tlo\thi\tsingle\tminima\tcalls\tvalid\tfirst\tsecond\tp\tq\ta\tb\tc\tcost\n";
    while (std::cin>>id>>n>>k>>lo>>hi) Search{}.solve(id,n,k,lo,hi,real);
    if (!std::cin.eof()) throw std::invalid_argument("invalid input");
}
