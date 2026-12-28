"""Check arithmetic counts only. Does not verify a DFT implementation."""
import csv
from pathlib import Path

for kind, expected in [('complex', (25488, 23120)), ('real', (11722, 10826))]:
    with Path(__file__).with_name(f'diamond_{kind}8.csv').open() as f:
        rows = [{k: int(x) for k, x in r.items()} for r in csv.DictReader(f)]
    assert [r['n'] for r in rows] == [2**m for m in range(1, 17)]
    for r in rows:
        n = r['n']
        m = n.bit_length()-1
        assert r['total'] == r['fma'] + r['add']
        if kind == 'real' and m >= 3:
            assert 12*r['total'] == (15*m-23)*n + 2*(27+(-1)**m) - 12*max(0, 3*m-14)
        if n == 1024:
            assert (r['initial'], r['total']) == expected
            print(kind, n, expected)
