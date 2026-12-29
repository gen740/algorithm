"""Rational ordered coefficient checks for the linked trace tensor upper bounds."""
from fractions import Fraction as Q
from itertools import product

def check(mu, kappa):
    n = 3*len(mu)+1
    def basis(i):
        return [Q(i == j) for j in range(n)]
    e = basis(0)
    def add(x,y):
        return [a+b for a,b in zip(x,y)]
    def sub(x,y):
        return [a-b for a,b in zip(x,y)]
    terms = []
    target = {}
    def accumulate(table, weight, x,y,z):
        def sparse(v):
            return [(i,a) for i,a in enumerate(v) if a]
        for (i,a),(j,b),(k,c) in product(sparse(x),sparse(y),sparse(z)):
            key = (i,j,k)
            table[key] = table.get(key,0) + weight*a*b*c
    for i,w in enumerate(mu):
        h,b,c = (basis(3*i+j) for j in (1,2,3))
        a,d = add(e,h),sub(e,h)
        mat = [[a,b],[c,d]]
        for j,k,l in product(range(2),repeat=3):
            accumulate(target,Q(w,2),mat[j][k],mat[k][l],mat[l][j])
        # Strassen P2 to P7. The third form pairs with the output via tr(PZ)/2.
        for x,y,z in [
            (add(c,d),a,sub(b,d)),
            (a,sub(b,d),add(c,d)),
            (d,sub(c,a),add(a,b)),
            (add(a,b),d,sub(c,a)),
            (sub(c,a),add(a,b),d),
            (sub(b,d),add(c,d),a),
        ]:
            terms.append((Q(w,2),x,y,z))
    accumulate(target,kappa-sum(mu),e,e,e)
    if kappa+3*sum(mu):
        terms.append((kappa+3*sum(mu),e,e,e))
    got = {}
    for term in terms:
        accumulate(got,*term)
    assert all(got.get(key,0)==target.get(key,0) for key in product(range(n),repeat=3))
    print(f'm={len(mu)}, mu={mu}, kappa={kappa}, terms={len(terms)}, verified {n**3} coefficients')

if __name__=='__main__':
    for m in range(1,7):
        check([1]*m,1)
        check([1]*m,-3*m)
    for weights in ([2,-2],[Q(1,3),Q(-3,4),7]):
        for k in dict.fromkeys([0,sum(weights),-3*sum(weights)]):
            check(weights,k)
