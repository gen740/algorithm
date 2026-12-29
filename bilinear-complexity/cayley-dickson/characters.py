"""Identify a signed XOR product up to a diagonal output change.

The returned triples (v, w, scale) stand for (v.x) (v.y) w / scale.
"""
from itertools import product


def decompose(h, signs):
    d = len(h)
    if d == 0 or 0 not in h or len(set(h)) != d or any(x^y not in h for x,y in product(h,repeat=2)):
        return ()
    raw = {(x,y):1-2*bit for (x,y),bit in zip(product(h,repeat=2), signs, strict=True)}
    out = {x: raw[0,x] for x in h}
    # Invert multiplication by the zeroth basis vector on the output.
    z = {(x,y):s*out[x^y] for (x,y),s in raw.items()}
    if any(z[x,y] != z[y,x] for x,y in z):
        return ()
    if any(z[x,y]*z[x^y,t] != z[y,t]*z[x,y^t] for x,y,t in product(h,repeat=3)):
        return ()

    # Multiply independent generators squaring to +1, remembering each sign.
    unit = {0:(0,1)}
    for x in h:
        if x not in unit and z[x,x] == 1:
            mask = len(unit)
            unit.update({x^y:(mask | code, s*z[x,y]) for y,(code,s) in unit.items()})
    m = len(unit)
    imag = next((x for x in h if z[x,x] == -1),None)
    if (1 if imag is None else 2)*m != d:
        raise ValueError("invalid square character")

    terms = []
    for r in range(m):
        real = {x: s*(-1)**((r&code).bit_count()%2) for x,(code,s) in unit.items()}
        R = tuple(real.get(x,0) for x in h)
        if imag is None:
            terms.append((R,tuple(x*out[i] for i,x in zip(h,R)),m))
            continue
        J = tuple(real.get(x^imag,0)*z[imag,x^imag] for x in h)
        for v,p,q in [(R,1,-1),(J,-1,-1),(tuple(x+y for x,y in zip(R,J)),0,1)]:
            w = tuple(out[i]*(p*x+q*y) for i,x,y in zip(h,R,J))
            terms.append((v,w,m))

    # Include every zero coefficient, after undoing the output map.
    for i,x in enumerate(h):
        for j,y in enumerate(h):
            result = [0]*d
            for v,w,_ in terms:
                c = v[i]*v[j]
                if c:
                    for k,a in enumerate(w):
                        result[k] += c*a
            if result != [m*raw[x,y] if x^y == k else 0 for k in h]:
                raise ValueError("character formula failed")
    return tuple(terms)
