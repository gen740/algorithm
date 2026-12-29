#include "stabilizer.hpp"
#include <iostream>
#include <fstream>
#include <random>

using namespace fold;

struct Run {
    State g;
    int id,price;
    Key key;
    std::vector<W> sides;
    long long attempts=0,likely=0,priced=0,improved=0;
    Run(int i,int n,Key k,int h):g(n,k),id(i),price(h),key(k){
        for(W s=1;s<bit(n-1);++s) {
            int j=std::popcount(s);
            if(j<n/2-1||j>n-n/2+1)continue;
            sides.push_back(s);
        }
        // Try interleaved balanced cuts before sparse cuts.
        std::stable_sort(sides.begin(),sides.end(),[&](W a,W b){
            return std::popcount(a^(a>>1))>std::popcount(b^(b>>1));
        });
    }

    // Weak lower bound. Early return once the current decomposition
    // cannot be improved at this peak price.
    int floor(const State& y,int goal,int avoid=0)const{
        int floor=1;
        for(W s:sides){
            int v=y.cut(s);
            if(int(bit(v))>floor)floor=int(bit(v));
            if(floor>=goal||floor+avoid>=price)break;
        }
        return floor;
    }

    void emit(const Recipe& r)const{
        std::cout<<'\t'<<r.cost<<'\t'<<r.p<<'\t'<<r.q<<'\t'<<r.a<<'\t'<<r.b;
    }
    void search(){
        int r=g.n;
        auto frames=minimal(g,r);
        int q0=int(bit(r-2)),b0=2*q0;
        int start=price;
        for(auto& f:frames) {
            planes(f,g.n,[&](Plane p){
                ++attempts;
                auto rem=g.reflect(p.p,p.q,p.a,p.b);
                int loB=floor(rem,b0,q0/2);
                if(loB+q0/2>=price)return;
                auto part=g.restrict(p.p,p.q,p.a,p.b);
                int loA=floor(part,q0,loB);
                if(loA+loB>=price)return;
                ++likely;
                Recipe a{q0,0,0,f.word(g.n),"-"};
                if(loA<q0) {
                    Recipe trial=reduce(part,std::min(q0,price-loB));
                    if(trial.cost)a=trial;
                }
                if(a.cost+loB>=price)return;
                ++priced;
                Recipe b=reduce(rem,price-a.cost);
                if(!b.cost)return;
                assert(loA<=a.cost && loB<=b.cost && a.cost+b.cost<price);
                price=a.cost+b.cost;
                ++improved;
                std::cout<<id<<'\t'<<g.n<<'\t'<<key<<'\t'<<start<<'\t'<<price
                         <<'\t'<<attempts<<'\t'<<p.a<<'\t'<<p.b;
                emit(a);emit(b);
                std::cout<<std::endl;
            });
        }
        std::cerr<<id<<'\t'<<g.n<<'\t'<<start<<'\t'<<price<<'\t'<<r<<'\t'
                 <<frames.size()<<'\t'<<attempts<<'\t'<<likely<<'\t'<<priced<<'\t'<<improved<<std::endl;
    }
};

int main(){
    int id,n,lo,hi;
    Key k;
    std::cout<<"id\tn\tkey\tstart\tcost\tstep\tp\tq\tA\tap\taq\ta1\ta2\tB\tbp\tbq\tb1\tb2\n";
    std::cerr<<"id\tn\tstart\tcost\trank\tframes\tplanes\tnot_cut\tpriced\tevents\n";
    while(std::cin>>id>>n>>k>>lo>>hi){
        if(lo<hi){
            Run task(id,n,k,hi);
            task.search();
            assert(task.price>=lo);
        }
    }
    assert(std::cin.eof());
}
