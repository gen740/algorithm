// Tensor is specified by an isotropic generator matrix with one pair of
// columns per site. Signs never affect the local support counts.
#pragma once
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <string>
#include <vector>

namespace fold {
using W = unsigned;
using Key = std::uint64_t;
constexpr int N = 11;
using Table = std::array<W,N>;
inline W bit(int i) {return 1U<<i;}
inline int pivot(W x) {assert(x);return std::countr_zero(x);}
inline int dot(W x,W y) {return std::popcount(x&y)&1;}
inline W low(W p){return p & (bit(N)-1);}
inline W swap(W p){return (low(p)<<N) | (p>>N);}
inline int symp(W a,W b) {return dot(swap(a),b);}
struct State {
    int n;
    Table x{},z{};
    State(int width, Key key=0) : n(width) {
        assert(n>0 && n<=N);
        for(int i=0;i<n;++i){
            x[i]=bit(i);
            for(int j=i+1;j<n;++j,key>>=1) if(key&1) {
                z[i]|=bit(j);
                z[j]|=bit(i);
            }
        }
        assert(key==0);
    }
    W syndrome(W a) const {
        W y=0;
        for(W u=low(a);u;u&=u-1)y^=z[pivot(u)];
        for(W u=a>>N;u;u&=u-1)y^=x[pivot(u)];
        return y;
    }
    // Conjugation by I-(I+P)(I+Q)/2.
    State reflect(W p,W q,W a,W b) const {
        State t=*this;
        for(int j=0;j<n;++j){
            if(a&bit(j))t.x[j]^=q;
            if(b&bit(j))t.x[j]^=p;
            if(a&bit(j+N))t.z[j]^=q;
            if(b&bit(j+N))t.z[j]^=p;
        }
        return t;
    }
    // Retain the stabilizers commuting with both projectors, then
    // adjoin P and Q in the two vacated rows.
    State restrict(W p,W q,W a,W b) const {
        int i=pivot(p);
        if(q&bit(i)){q^=p;b^=a;}
        int j=pivot(q);
        if(p&bit(j)){p^=q;a^=b;}
        auto change=[=](W w,int k) {
            if(w&bit(i))w^=p;
            if(w&bit(j))w^=q;
            if(a&bit(k))w^=bit(i);
            if(b&bit(k))w^=bit(j);
            return w;
        };
        State t=*this;
        for(int k=0;k<n;++k){
            t.x[k]=change(x[k],k);
            t.z[k]=change(z[k],k+N);
        }
        return t;
    }
    int cut(W side) const {
        Table piv{};
        int r=-std::popcount(side);
        for(W u=side;u;u&=u-1){
            int j=pivot(u);
            for(W v:{x[j],z[j]})while(v){
                W& row=piv[pivot(v)];
                if(row)v^=row;
                else {row=v; ++r; break;}
            }
        }
        return r;
    }
};

struct Frame {
    Table s{},lift{};
    W axes{};
    std::string word(int n)const{
        std::string out;
        for(int j=0;j<n;++j)
            out += (axes&bit(j)) ? ((axes&bit(j+N)) ? 'Y' : 'X') : 'Z';
        return out;
    }
    template<class Visitor> bool grow(const State& g,int rank,int j,int& limit,Visitor& visit){
        if(j==g.n)return visit(*this,rank,limit);
        const W keep=axes;
        W e=bit(j);
        for(W axis:{e<<N,e,e|(e<<N)}){
            W v=axis;
            W p=(v&e?g.z[j]:0)^(v&(e<<N)?g.x[j]:0);
            while(p && s[pivot(p)]) {
                int k=pivot(p);
                p^=s[k];v^=lift[k];
            }
            axes=keep|axis;
            if(!p){
                if(grow(g,rank,j+1,limit,visit))return true;
            }else if(rank<limit){
                int k=pivot(p);
                s[k]=p;lift[k]=v;
                if(grow(g,rank+1,j+1,limit,visit))return true;
                s[k]=lift[k]=0;
            }
            if(rank>limit)break;
        }
        axes=keep;
        return false;
    }
};

inline std::vector<Frame> minimal(const State& g,int& lim) {
    std::vector<Frame> ret;
    auto accept=[&](const Frame& f,int rank,int& cap){
        if(rank<cap){ret.clear();cap=rank;}
        ret.push_back(f);
        return false;
    };
    Frame{}.grow(g,0,0,lim,accept);
    return ret;
}

// On the intersection of the two syndrome spaces, the cross commutator
// is the difference of the two symmetric pairings in graph coordinates.
struct Match {W p{},q{};};
inline Match compatible(const Frame& a,const Frame& b,int n){
    struct Row {
        W residue, first, second;
        void add(const Row& r){
            residue^=r.residue; first^=r.first; second^=r.second;
        }
    };
    std::array<Row,N> extra{},kernel;
    Row diagonal{};
    int dim=0;
    for(int i=0;i<n;++i){
        if(!b.s[i])continue;
        Row r{b.s[i],0,b.lift[i]};
        while(r.residue){
            int j=pivot(r.residue);
            if(a.s[j])r.add({a.s[j],a.lift[j],0});
            else if(extra[j].residue)r.add(extra[j]);
            else {extra[j]=r;break;}
        }
        if(r.residue)continue;
        if(symp(r.first,r.second)){
            if(!diagonal.first){diagonal=r;continue;}
            r.add(diagonal);
        }
        for(int j=0;j<dim;++j)
            if(symp(kernel[j].first,r.second))return {kernel[j].first,r.first};
        kernel[dim++]=r;
    }
    return {};
}

struct Recipe {
    int cost=0;
    W p{},q{};
    std::string a,b;
};
inline Recipe reduce(const State& state,int price) {
    Recipe out;
    int cap=std::bit_width(unsigned(price-1));
    auto small=minimal(state,cap);
    if(small.empty())return out;
    if(int(bit(cap))<price){
        price=int(bit(cap));
        out={price,0,0,small.front().word(state.n),"-"};
    }
    if(cap<2)return out;
    for(const Frame& a:small){
        for(const Frame& b:small){
            if(&a>=&b)continue;
            auto v=compatible(a,b,state.n);
            if(v.p)return {int(bit(cap-1)),v.p,v.q,a.word(state.n),b.word(state.n)};
        }
    }
    int extra=cap+1;
    int count=3*int(bit(cap-2));
    if(count<price){
        auto test=[&](const Frame& b,int rank,int lim){
            if(rank<lim)return false;
            for(const Frame& a:small){
                auto v=compatible(a,b,state.n);
                if(v.p){out={count,v.p,v.q,a.word(state.n),b.word(state.n)};return true;}
            }
            return false;
        };
        Frame{}.grow(state,0,0,extra,test);
    }
    return out;
}

struct Plane {W p,q,a,b;};
// Select one representative per independent pair of frame directions.
template<class Visitor> void planes(const Frame& base,int n,Visitor visit) {
    std::array<W,1<<N> s,v;
    s[0]=v[0]=0;
    int d=1;
    for(int i=0;i<n;++i)if(base.s[i]){
        for(int j=0;j<d;++j){
            s[d+j]=s[j]^base.s[i];
            v[d+j]=v[j]^base.lift[i];
        }
        d*=2;
    }
    for(int i=1;i<d;++i)
        for(int j=i+1;j<d;++j)
            if((i^j)>j)visit(Plane{s[i],s[j],v[i],v[j]});
}

}
