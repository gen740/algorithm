// SPDX-License-Identifier: Apache-2.0
// Untrusted certificate emitter. The Lean checker does not need any of the
// canonicalization choices, extension counts or search invariants to be correct.
#include "../relation.hpp"
#include <string>
using namespace average_sort;
using namespace std;
namespace {
struct Mix {
    size_t operator()(Word x) const {
        x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;
        x=(x^(x>>27))*0x94d049bb133111ebULL;
        return x^(x>>31);
    }
};
struct Entry { uint32_t gap = 0, id = 0; };
struct Summary { uint32_t w, c; };
struct Ref { uint32_t id; Word forward, backward; };
unordered_map<Word,Entry,Mix> indexByKey;
vector<Summary> saved{{1,0}};
ofstream streamOut;
constexpr Word mask = (Word(1)<<59)-1;
Word key(Word k, int h) { return k | (Word(h)<<59); }
Word baseCost(Word w) { int d = bit_width(w-1); return (d+1)*w - (Word(1)<<d); }
void writeBytes(Code x, unsigned n) {
    char a[16];
    for (unsigned i=0;i<n;i++,x>>=8) a[i]=char(x);
    demand(!x);
    streamOut.write(a,n);
}
void output(Ref r) {
    writeBytes(r.id,4); writeBytes(r.forward,6); writeBytes(r.backward,6);
}
uint32_t build(Word k, int h);
struct Split {
    Route r;
    Word k;
    int h;
    int map[N]{};
    Ref ref(bool credit) const {
        int budget = 0;
        if (credit && h > 0) {
            auto it=indexByKey.find(key(k,h));
            if (it != indexByKey.end() && it->second.gap) budget=h;
        }
        Word f=Word(r.flip)<<44,b=(Word(1)<<44)-1;
        for(int z=0; z<r.size; ++z) {
            int x=map[r.to_child[z]];
            f |= Word(x)<<(4*z);
            b ^= Word(15^z)<<(4*x);
        }
        return {build(k,budget),f,b};
    }
};
// Move the endpoints to the first vertices with identical neighbourhoods.
// Lean checks the resulting links separately for every original pair.
Split descend(const State& u,int i,int j,int h) {
    Split out{};
    for(int x=0;x<u.n;x++) out.map[x]=x;
    auto rep = [&](int x,int except) {
        for(int r=0;r<u.n;r++)
            if(r!=except && u.higher[x]==u.higher[r] && u.lower[x]==u.lower[r]) return r;
        throw runtime_error("missing representative");
    };
    int a=rep(i,-1), b=rep(j,a);
    swap(out.map[a],out.map[i]);
    for(int z=0;z<u.n;z++) if(out.map[z]==j){swap(out.map[b],out.map[z]);break;}
    out.k=child(u,a,b,&out.r);
    out.h=h-1;
    return out;
}
uint32_t build(Word k,int h){
    if (!k) return 0;
    auto& row=indexByKey[key(k,h)];
    if(row.id) return row.id;
    State u=parse(k);
    bool strong=row.gap>0;
    Ref sides[110];
    int count=0;
    Word w=0, c=0;
    int first=0;
    for(int j=1;j<u.n;j++)for(int i=0;i<j;i++){
        if (u.higher[i]>>j&1) continue;
        auto left=descend(u,i,j,h), right=descend(u,j,i,h);
        auto l=left.ref(false), r=right.ref(false);
        Word a=saved[l.id].w, b=saved[r.id].w;
        if(!count){
            first=16*i+j;
            w=a+b;
            if(strong)c=min<Word>(UINT32_MAX,baseCost(w)+row.gap);
        }
        demand(w==a+b);
        if(strong && max(a,b)<=(Word(1)<<(h-1)) && w+baseCost(a)+baseCost(b)<c) {
            auto sum=[&] {return w+max<Word>(baseCost(a),saved[l.id].c)+max<Word>(baseCost(b),saved[r.id].c);};
            if(a>=b) l=left.ref(true);
            else r=right.ref(true);
            if(sum()<c){
                if(a<b) l=left.ref(true);
                else r=right.ref(true);
            }
            demand(sum()>=c);
        }
        sides[count++]=l; sides[count++]=r;
        if(!strong) goto emit;
    }
emit:
    demand(count>0 && w<=39916800 && saved.size()<UINT32_MAX);
    Code bits=0;
    for(int j=0;j<u.n;j++)for(int i=0;i<j;i++)
        bits |= Code((u.higher[i]>>j)&1) << (j*(j-1)/2+i);
    writeBytes(u.n,1); writeBytes(bits,16); writeBytes(w,4); writeBytes(h,1);
    writeBytes(c,4); writeBytes(first,1); writeBytes(count/2,1);
    for(int i=0;i<count;i++)output(sides[i]);
    row.id=saved.size();
    saved.push_back({uint32_t(w),uint32_t(c)});
    if(row.id%1000000==0)cerr<<row.id<<" nodes, "<<streamOut.tellp()<<" bytes\n";
    return row.id;
}
}
int main(int argc,char** argv) {
    if(argc!=5)return 2;
    int n=stoi(argv[1]),h=stoi(argv[2]);
    demand(2<=n && n<=N && 0<h && h<=31);
    ifstream in(argv[3],ios::binary);
    demand(bool(in));
    streamOut.open(argv[4],ios::binary);
    streamOut.exceptions(ios::badbit|ios::failbit);
    Code input; uint32_t gap;
    if(n==11) indexByKey.reserve(10000000);
    while(in.read((char*)&input,16) && in.read((char*)&gap,4)){
        int d=input>>70;
        demand(d>0 && d<=31 && (input & ((Code(1)<<70)-1))<=mask);
        indexByKey[key(Word(input)&mask,d)].gap=gap;
    }
    Start root(n);
    uint32_t id=build(root.key,h);
    streamOut.close();
    cout<<"nodes "<<id<<" w "<<saved[id].w<<" c "<<saved[id].c<<"\n";
}
