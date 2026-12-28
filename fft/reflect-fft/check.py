"""Regenerate four 1,024-point circuits and check their entire DFT matrices."""
import csv
import io
from pathlib import Path
import subprocess
import sys

from reflect.matrix import check

if not __debug__:
    raise SystemExit("Run without -O. The exact checker uses assertions.")

root = Path(__file__).resolve().parent


def row(path, **keys):
    with path.open() as f:
        found, = (r for r in csv.DictReader(f) if all(r[k] == v for k, v in keys.items()))
    return int(found['add']), int(found['fma']), int(found['total' if 'total' in found else 'ops'])


def verify(method, kind, command, expected):
    raw = subprocess.check_output([sys.executable, '-E', '-B', '-S', *command, '--slp'],
                                  cwd=root, encoding='ascii')
    header, body = raw.split('\n', 1)
    # Real Diamond emits the original subset of ABFMA, with no D constants.
    version = 1 if (method, kind) == ('Diamond', 'real') else 3
    assert header == f'ABFMA {version} 1024 {kind}'
    if version == 1:
        assert all(line.startswith(('C ', 'F ', 'Y ')) for line in body.splitlines())
    stream = io.StringIO(f'ABFMA 3 1024 {kind}\n' + body)
    n, total, _, size = check(stream)
    assert n == 1024 and size == (4194304 if kind == 'complex' else 1050624)
    adds = sum(line.startswith('F ') and line.split()[-1] == '0' for line in body.splitlines())
    assert (adds, total - adds, total) == expected
    print(method, kind, total, 'operations,', size, 'exact coefficients', flush=True)


for kind in ('real', 'complex'):
    diamond = row(root.parent / 'partial-walsh' / f'diamond_{kind}8.csv', n='1024')
    verify('Diamond', kind, ['bridge/diamond_emit.py', '10', '--tree',
                             '--real' if kind == 'real' else '--rot'], diamond)
    short = row(root / 'reflect/reference.csv', n='1024', kind=kind, policy='short')
    verify('Reflect', kind, ['-m', 'reflect', '1024'] + (['--real'] if kind == 'real' else []), short)
