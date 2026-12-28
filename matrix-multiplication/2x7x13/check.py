"""Expand into ordered monomials. Register zero is deliberately absent."""
from pathlib import Path

lines = Path(__file__).with_name("2x7x13.slp").read_text().splitlines()
m, k, n = map(int, lines[0].split())
assert (m, k, n) == (2, 7, 13)
a, b = m*k, k*n
regs = [None] + [{(i,): 1} for i in range(a+b)]
products = 0
for line in lines[1:-1]:
    op, i, j = line.split()
    assert 0 < int(i) < len(regs) and 0 < int(j) < len(regs)
    left, right = regs[int(i)], regs[int(j)]
    if op == '*':
        assert all(len(x) == 1 and x[0] < a for x in left)
        assert all(len(y) == 1 and a <= y[0] for y in right)
        out = {x+y: u*v for x, u in left.items() for y, v in right.items()}
        products += 1
    else:
        assert op in ('+', '-')
        out = left.copy()
        for term, coeff in right.items():
            out[term] = out.get(term, 0) + (coeff if op == '+' else -coeff)
    regs.append({t: v for t, v in out.items() if v})
eq, *outputs = lines[-1].split()
assert eq == '=' and len(outputs) == m*n
for pos, reg in enumerate(map(int, outputs)):
    i, j = divmod(pos, n)
    assert reg > 0 and regs[reg] == {(i*k+t, a+t*n+j): 1 for t in range(k)}
assert products == 138 and len(lines)-2-products == 724
print("2x7x13, 138 products, 724 additions/subtractions, 33124 coefficients")
