"""Cross-check the catalogue and measured reports. Use --replay for fresh proofs."""
import argparse
import csv
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
REV = "e4dcf9d383fa8b8c2617cef35877a8901678762f"
# Akiba, Smaller sorting networks ..., v1, Table 1, This work.
BASE = {
    112: (1197, 31), 192: (2527, 40), 200: (2698, 40), 208: (2820, 42),
    240: (3379, 42), 761: (16052, 60), 768: (16163, 60), 1024: (23035, 61),
    1536: (39653, 73), 2048: (55917, 75), 3072: (95171, 91), 4096: (133119, 90),
    16384: (731731, 119), 32768: (1683915, 138), 131072: (8715151, 165),
    262144: (19616373, 193), 524288: (43850475, 215),
}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def table(rows):
    for (n, count, depth), path in sorted(rows.items()):
        c, d = BASE[n]
        url = f"https://github.com/gen740/sort/blob/{REV}/networks/{path}"
        yield (f"| {n:,} | {c:,} / {d} | [{count:,} / {depth}]({url}) "
               f"| {c-count:,} | {depth-d:+d} |")


def check():
    with (ROOT.parent / 'best.csv').open() as f:
        rows = {(int(r['inputs']), int(r['comparators']), int(r['depth'])): r['circuit']
                for r in csv.DictReader(f)}
    small = {(35, 226, 15), (36, 240, 15), (49, 374, 18), (100, 1025, 28), (100, 1029, 26)}
    require(len(rows) == 25 and small <= rows.keys(), "missing points")
    large = {k: v for k, v in rows.items() if k not in small}
    require({k[0] for k in large} == BASE.keys(), "missing width")
    for n, s, d in rows:
        require(not any(i == n and j <= s and k <= d and (j, k) != (s, d)
                        for i, j, k in rows), "dominated point")
    seen = set()
    for filename in ['dec24.json', 'dec26.json']:
        for item in json.loads((ROOT / filename).read_text())['circuits']:
            key = (item.get('n', item.get('inputs')), item.get('size', item.get('comparators')),
                   item['depth'])
            require(key not in seen and key in large, "unexpected point")
            require(Path(large[key]).name == item.get('file', item.get('name')), "file")
            require(re.fullmatch('[0-9a-f]{64}', item['sha256_decoded']), "digest")
            seen.add(key)
    require(seen == large.keys(), "missing replay data")
    require('\n'.join(table(large)) in (ROOT / 'README.md').read_text(), "stale table")
    print("25 points at 21 widths, 20 large report entries checked (metadata only)")


def replay(repo):
    def run(*args):
        return subprocess.check_output(args, cwd=repo, text=True).strip()
    require(run('git', 'rev-parse', 'HEAD') == REV, "wrong sort revision")
    require(not run('git', 'status', '--porcelain'), "use a clean checkout")
    require((repo / 'networks/best.csv').read_bytes() == (ROOT.parent / 'best.csv').read_bytes(),
            "catalogue mismatch")
    for name, script, args in [
        ('dec24', 'networks/verify.py', ['--json', '761', '1536', '16384', '32768', '131072']),
        ('dec26', 'networks/updates/2026-12-26/compositional/certify.py', []),
    ]:
        actual = json.loads(run(sys.executable, '-E', '-B', '-S', script, *args))
        require(actual == json.loads((ROOT / (name + '.json')).read_text()), name)
    print("20 large proofs replayed, checks and decoded hashes match")


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--replay', type=Path, metavar='SORT_CHECKOUT')
    args = p.parse_args()
    check()
    if args.replay:
        replay(args.replay)
