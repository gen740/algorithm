"""Validate the saved records and print paired comparisons, using the stdlib."""
from collections import defaultdict
from itertools import product
from pathlib import Path
from statistics import median
import csv

here = Path(__file__).resolve().parent
cases = {
    'cpu': {
        'cubic': 'direct table7',
        'taylor': 'direct table7',
        'affine': 'direct7 scaled5',
        'triple': 'direct27 nested21 shared16',
        'multicomplex': 'repeat27 state12 complex4',
        'fir': 'direct16 packed grouped table7',
        'fir_ad': 'direct112 packed112 packed80 only_ad80 only_fir49 both35 reverse35',
    },
    'shared': {'same_inputs': 'separate17 grid9 rational8'},
    'jet': {'jax': 'jet10 jit7'},
}

for file, tasks in cases.items():
    seeds = (728, 89, 1000) if file == 'jet' else (477, 1038, 1995)
    sizes = (256, 768) if file == 'jet' else (256, 512, 768)
    data, order = defaultdict(dict), defaultdict(set)
    with (here / (file+'.csv')).open() as records:
        for r in csv.DictReader(records):
            key = r['case'], int(r['size'])
            pair = int(r['seed']), int(r['rep'])
            name = r['method']
            assert name in tasks[key[0]].split()
            assert pair not in data[key, name] and int(r['ns']) > 0
            assert 0 <= float(r['error']) <= 1e-10
            if file == 'jet':
                assert int(r['dots']) == {'jet10': 10, 'jit7': 7}[name]
            data[key, name][pair] = int(r['ns'])/1e6
            order[key, pair].add(int(r['order']))
    assert set(key for key, _ in data) == set(product(tasks, sizes))
    for task, size in product(tasks, sizes):
        methods = tasks[task].split()
        key = task, size
        base = data[key, methods[0]]
        print(task, size)
        for method in methods:
            times = data[key, method]
            assert set(times) == set(product(seeds, range(3)))
            assert all(order[key, p] == set(range(len(methods))) for p in times)
            wins = sum(t < base[p] for p, t in times.items())
            print(f'  {method:<13} {median(times.values()):8.3f} ms  {wins}/9 vs first')
        if task == 'fir_ad':
            wins = sum(t < data[key, 'only_fir49'][p] for p, t in data[key, 'both35'].items())
            print(f'  both35 vs only_fir49: {wins}/9')
