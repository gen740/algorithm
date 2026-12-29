"""Replay the generators, including coefficients that must vanish."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import coefficients
import finite
import sedenion
import tower

SPECIAL = {3:24, 4:86, 5:237, 6:705, 7:1803}


def formula(k):
    return (45*k - (69 if k%2 else 74)) * (1 << k) // 16 + 6


def main(limit):
    if not 3 <= limit <= 7:
        raise ValueError("expected a level from 3 through 7")
    for k in range(3, 65):
        if tower.count(k) != formula(k):
            raise ValueError(("schedule count", k))
    coefficients.verify(Path(__file__).with_name('oct24.tsv'), coefficients.oct_table(), 24)
    with TemporaryDirectory() as tmp:
        out = Path(tmp)/'certificate.tsv'
        table = {(0,0):(1,0)}
        for k in range(1, limit+1):
            table = coefficients.double(table)
            if k < 3:
                continue
            for schedule,count in [(tower.schedule(k),formula(k)),
                                   (finite.standard_basis(finite.finite(k)),SPECIAL[k])]:
                sedenion.write(schedule, out)
                coefficients.verify(out, table, count)
            if k == 5:
                rows = out.read_text().splitlines()
                row = rows[1].split('\t')
                row[0] = ' '.join(str(-int(x)) for x in row[0].split())
                rows[1] = '\t'.join(row)
                out.write_text('\n'.join(rows)+'\n')
                try:
                    coefficients.verify(out,table,SPECIAL[k])
                except ValueError as exc:
                    if 'instead of' not in str(exc):
                        raise
                    print("Negative control rejected",exc)
                else:
                    raise ValueError("missed sign error")


if __name__ == '__main__':
    main(7 if len(sys.argv) == 1 else int(sys.argv[1]))
