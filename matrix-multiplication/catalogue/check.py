"""Expand every output over ordered input pairs with exact integer coefficients."""
from collections import Counter
from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parent


def require(condition, failure):
    if not condition:
        raise ValueError(failure)


def inspect_program(path, *, ternary=True):
    """Independent expansion of a straight-line program over ordered monomials.
    Registers start at 1. Only ordinary positive register references are valid.
    """
    lines=iter(Path(path).read_text().splitlines())
    a,b,c=map(int,next(lines).split())
    require(min(a,b,c)>0,'dimension')
    regs=[None]+[('A',{i:1}) for i in range(a*b)]+[('B',{i:1}) for i in range(b*c)]
    operands={}
    products=[]
    counts=Counter()
    for line in lines:
        op,*xy=line.split()
        inds=list(map(int,xy))
        require(all(0<i<len(regs) for i in inds),'invalid wire')
        if op=='=':
            require(len(inds)==a*c and not list(lines),'outputs')
            outputs=inds
            break
        require(len(inds)==2 and op in ('+','-','*'),'binary gate')
        operands[len(regs)]=inds
        (p,x),(q,y)=map(regs.__getitem__,inds)
        if op=='*':
            require((p,q)==('A','B'),'unordered product')
            require(x and y and (not ternary or all(abs(v)==1 for z in (x,y) for v in z.values())),'nonternary U/V')
            products.append((x,y))
            regs.append(('C',{len(products)-1:1}))
            counts['*']+=1
        else:
            require(p==q,'mixed linear gate')
            t=x.copy()
            for i,v in y.items():
                t[i]=t.get(i,0)+(v if op=='+' else -v)
                if not t[i]:del t[i]
            regs.append((p,t))
            counts[p]+=1
    else:
        raise ValueError('missing outputs')
    active=set(outputs)
    for i in reversed(range(a*b+b*c+1,len(regs))):
        require(i in active,'dead gate')
        active.update(operands[i])
    for pos,k in enumerate(outputs):
        i,j=divmod(pos,c)
        p,g=regs[k]
        require(p=='C' and (not ternary or all(abs(w)==1 for w in g.values())),'nonternary W')
        terms=Counter()
        for t,w in g.items():
            x,y=products[t]
            for ia,u in x.items():
                for ib,v in y.items():
                    terms[ia,ib]+=u*v*w
        ideal={(i*b+j0,j0*c+j):1 for j0 in range(b)}
        require({k:v for k,v in terms.items() if v}==ideal,('wrong coefficient',pos))
    r=counts['*']
    adds=tuple(counts[p] for p in 'ABC')
    return (a,b,c),r,adds,(a*b*c)**2


def path_for(key):
    if key == "2x7x13":
        return "../2x7x13/2x7x13.slp"
    return f"circuits/{key}.slp"


def row(r):
    key = r['shape']
    title = key.replace('x', '×')
    prior = ' / '.join(r['prior_'+k] for k in ('ternary', 'integer', 'rational'))
    label = 'ternary' if r['domain'] == 'ternary' else 'integer'
    return (f"| [{title}]({path_for(key)}) | {prior} | {label} | **{r['products']}** | "
            f"{r['total_add']} | {r['operations']} |")


def check():
    totals = Counter()
    seen = set()
    table = (ROOT / 'README.md').read_text().splitlines()
    with (ROOT / "records.csv").open() as f:
        for r in csv.DictReader(f):
            key = r['shape']
            require(key not in seen and row(r) in table, key)
            seen.add(key)
            small = r['domain'] == 'ternary'
            require(small or r['domain'] == 'integer', key)
            dims, m, adds, n = inspect_program(ROOT / path_for(key), ternary=small)
            require(key == 'x'.join(map(str, dims)), key)
            fields = ('products','left','right','output','total_add','operations','coefficients')
            require((m, *adds, sum(adds), m+sum(adds), n) == tuple(int(r[k]) for k in fields), key)
            require(m < int(r['prior_'+r['domain']]), key)
            totals['coefficients'] += n
            totals[r['group']] += 1
            if r['group'] == 'primary':
                totals['ternary'] += small
                totals['integer'] += m < int(r['prior_integer'])
                totals['rational'] += m < int(r['prior_rational'])
    require(totals == Counter(primary=55, derived=19, ternary=52, integer=30, rational=7,
                              coefficients=139329390), totals)
    print(len(seen), "ordered polynomial identities checked", dict(totals))


if __name__ == '__main__':
    check()
