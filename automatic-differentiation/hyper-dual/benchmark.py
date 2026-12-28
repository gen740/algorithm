"""Measure full four-output forward-over-forward products on CPU."""
import argparse
import csv
import json
import os
import platform
import random
import sys
import time
from importlib.metadata import version
from pathlib import Path
from statistics import median

import numpy as np

import kernel as hd
from formulas import seven_graph


def functional7(xs, scale):
    a, b, c, _, e, f, g, _ = xs
    sx, sy = scale(a, b, c, e, f, g)

    def product(left, right, acc=None):
        r = left @ right
        return r if acc is None else r + acc

    return seven_graph(xs, sx, sy, lambda u, x, v, y: x*u + y*v, product)


def torch_cases(x, audit):
    import torch
    from torch.utils._python_dispatch import TorchDispatchMode

    if os.environ.get("OMP_NUM_THREADS"):
        torch.set_num_threads(int(os.environ["OMP_NUM_THREADS"]))
    if audit is not None:
        audit["torch_threads"] = torch.get_num_threads()
    tensors = tuple(torch.from_numpy(t) for t in x)

    def first(a, e, b, f):
        return torch.func.jvp(torch.matmul, (a, e), (b, f))

    def ad(a, b, c, d, e, f, g, h):
        (p, u), (v, w) = torch.func.jvp(first, (a, e, b, f), (c, g, d, h))
        return p, u, v, w

    def scale(*a):
        mags = [max(abs(v.item()) for v in torch.aminmax(t)) for t in a]
        A, B, C, E, F, G = mags
        return 2.**hd._shift(A, B, E, F), 2.**hd._shift(A, C, E, G)

    methods = {'torch_ad': lambda: ad(*tensors),
               'torch7': lambda: functional7(tensors, scale)}
    if audit is not None:
        class CountMM(TorchDispatchMode):
            def __torch_dispatch__(self, func, types, args=(), kwargs=None):
                if func in (torch.ops.aten.mm.default, torch.ops.aten.bmm.default,
                            torch.ops.aten.addmm.default):
                    counts.append([str(func), [list(t.shape) for t in args if hasattr(t, 'shape')]])
                return func(*args, **(kwargs or {}))

        for method, fn in methods.items():
            counts = []
            with CountMM():
                fn()
            audit[method] = {'calls': len(counts), 'ops': counts}
    return methods


def jax_cases(x, audit):
    import jax
    import jax.numpy as jnp

    jax.config.update('jax_enable_x64', True)
    assert jax.default_backend() == 'cpu'
    arrays = jax.block_until_ready(tuple(jnp.asarray(t) for t in x))

    def first(a, e, b, f):
        return jax.jvp(jnp.matmul, (a, e), (b, f))

    def ad(a, b, c, d, e, f, g, h):
        (p, u), (v, w) = jax.jvp(first, (a, e, b, f), (c, g, d, h))
        return p, u, v, w

    def scale(*a):
        A, B, C, E, F, G = [jnp.max(jnp.abs(t)) for t in a]
        def exponent(b, f):
            def delta(x, y):
                return jnp.where((x > 0) & (y > 0),
                                 jnp.frexp(x)[1] - jnp.frexp(y)[1], 10000)
            t = jnp.minimum(delta(A, b), delta(E, f))
            return jnp.ldexp(jnp.float64(1), jnp.where(t == 10000, 0, t))
        return exponent(B, F), exponent(C, G)

    methods = {}
    for name, op in [('jax_ad', ad), ('jax7', lambda *args: functional7(args, scale))]:
        compiled = jax.jit(op).lower(*arrays).compile()
        if audit is not None:
            lines = [line.split(', metadata=')[0].strip()
                     for line in compiled.as_text().splitlines() if ' dot(' in line]
            audit[name] = {'dot_lines': len(lines), 'hlo': lines,
                           'estimated_flops': compiled.cost_analysis().get('flops')}
        methods[name] = lambda op=compiled: jax.block_until_ready(op(*arrays))
    return methods


def autograd_case(x):
    import autograd as ag
    import autograd.numpy as anp
    first = ag.make_jvp(lambda pair: anp.matmul(*pair))
    second = ag.make_jvp(lambda z: ag.tuple(first(z[0])(z[1])))
    a, b, c, d, e, f, g, h = x

    def run():
        (p, u), (v, w) = second(((a, e), (b, f)))(((c, g), (d, h)))
        return p, u, v, w
    return run


def inputs(size, case, seed):
    rng = np.random.default_rng(seed)
    x = [rng.standard_normal((size, size)) for _ in range(8)]
    if case == 'small':
        for i in (1, 3, 5, 7):
            x[i] *= 2.**-70
    if case == 'rows':
        x[0][:size//2] *= 2.**52
        x[1][size//2:] *= 2.**52
        x[2][:size//2] *= 2.**-42
        x[5] *= 2.**-54
        x[6] *= 2.**-110
    if case == 'inner':
        # Half of the contraction has large primal weights, half large
        # tangent weights but small opposite factors.
        x[0][:, :size//2] *= 2.**54
        x[1][:, size//2:] *= 2.**54
        x[4][size//2:] *= 2.**-54
        x[5] *= 2.**-54
        x[6] *= 2.**-54
    return tuple(x)


def trial(size, case, seed, repeats, audit, writer, methods):
    x = inputs(size, case, seed)
    fns = {'nine': lambda: hd.nine(*x), 'seven': lambda: hd.seven(*x),
           'adaptive': lambda: hd.adaptive(*x)}
    if 'centered' in methods:
        fns['centered'] = lambda: hd.adaptive(*x, centered=True)
    if 'torch' in methods:
        fns.update(torch_cases(x, audit))
    if 'jax' in methods:
        fns.update(jax_cases(x, audit))
    if 'autograd' in methods:
        fns['autograd'] = autograd_case(x)
    if audit is not None:
        audit['tiles'] = list(map(len, hd.partition(x)))
    refs = hd.nine(*x)
    errors = {}
    for name, run in fns.items():
        output = run()
        assert len(output) == 4
        values = []
        for part, ref in zip(output, refs):
            v = np.asarray(part)
            assert v.dtype == np.float64 and v.shape == ref.shape and np.isfinite(v).all()
            for region in (slice(None, size//2), slice(size//2, None)):
                values.append(float(np.max(np.abs(v[region]-ref[region])) /
                                    np.max(np.abs(ref[region]))))
        errors[name] = max(values)
        if name not in ('seven', 'jax7', 'torch7') and errors[name] > 1e-10:
            raise ArithmeticError((case, seed, name, errors[name]))
        del output, part, v
        run()
    del refs, ref
    order = list(fns)
    rand = random.Random(seed + size)
    for rep in range(repeats):
        rand.shuffle(order)
        for index, name in enumerate(order):
            start = time.perf_counter_ns()
            cpu = time.process_time_ns()
            out = fns[name]()
            elapsed = time.perf_counter_ns()-start
            cpu = time.process_time_ns()-cpu
            del out
            writer.writerow([size, case, seed, rep, index, name, elapsed, cpu, errors[name]])


def summarize(path):
    with path.open() as f:
        rows = list(csv.DictReader(f))
    for n, case in dict.fromkeys((r['n'], r['case']) for r in rows):
        subset = [r for r in rows if r['n'] == n and r['case'] == case]
        print(n, case)
        for name in sorted(set(r['method'] for r in subset)):
            series = [r for r in subset if r['method'] == name]
            latency = median(int(r['ns']) for r in series) / 1e6
            cpu = median(int(r['cpu_ns'])/int(r['ns']) for r in series)
            error = max(float(r['error']) for r in series)
            print(f'{name:10} {latency:8.3f} ms    cpu/wall {cpu:.2f}    error {error:.2g}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=Path('run.csv'))
    parser.add_argument('--summary', type=Path)
    parser.add_argument('--methods', nargs='*', default=['torch', 'jax', 'autograd'],
                        choices=['torch', 'jax', 'autograd', 'centered'])
    parser.add_argument('--cases', nargs='+', default=['128:normal', '512:normal',
                        '1024:normal', '1024:small', '1024:rows', '1024:inner'])
    parser.add_argument('--repeats', type=int, default=5)
    parser.add_argument('--seeds', type=int, nargs='+', default=[109, 175, 433])
    args = parser.parse_args()
    if args.summary:
        summarize(args.summary)
        sys.exit()
    meta = {'platform': platform.platform(), 'python': platform.python_version(),
            'versions': {p: version(p) for p in ['numpy'] + [m for m in args.methods if m != 'centered'] +
                         (['jaxlib'] if 'jax' in args.methods else [])},
            'env': {k: os.getenv(k) for k in ('VECLIB_MAXIMUM_THREADS', 'OMP_NUM_THREADS',
                    'OPENBLAS_NUM_THREADS', 'JAX_PLATFORMS', 'XLA_FLAGS')}, 'cases': {}}
    with args.output.open('x') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['n', 'case', 'seed', 'rep', 'order', 'method', 'ns', 'cpu_ns', 'error'])
        for spec in args.cases:
            n, case = spec.split(':')
            assert case in ('normal', 'rows', 'inner', 'small')
            audit = meta['cases'][spec] = {}
            for seed in args.seeds:
                trial(int(n), case, seed, args.repeats, audit, writer, args.methods)
                audit = None
            print('completed', spec, flush=True)
            f.flush()
    args.output.with_suffix('.json').write_text(json.dumps(meta, indent=2)+'\n')
    summarize(args.output)
