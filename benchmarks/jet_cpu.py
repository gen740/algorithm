"""Optional CPU JIT comparison for the first four Taylor coefficients."""
import csv
import random
import sys
import time

import jax
import jax.numpy as jp
from jax.experimental.jet import jet
import numpy as np
from products import cubic, schedule

jax.config.update("jax_enable_x64", True)


def standard(a, b):
    head, tail = jet(jp.matmul, (a[0], b[0]), (a[1:], b[1:]), factorial_scaled=False)
    return [head, *tail]


def make(n, seed):
    g = np.random.default_rng(seed)
    return [[jp.asarray(g.standard_normal((n, n))) for _ in range(4)] for _ in range(2)]


def fast():
    return schedule(cubic(), lambda a, b: a@b, cast=float, outputs=4)


def main():
    order = random.Random(95)
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow('case size seed rep order method ns error dots'.split())
    for n in (256, 768):
        fns = {k: jax.jit(fn).lower(*make(n, 103)).compile()
               for k, fn in [('jet10', standard), ('jit7', fast())]}
        dots = {k: sum(" dot(" in l for l in fn.as_text().splitlines())
                for k, fn in fns.items()}
        for seed in (728, 89, 1000):
            args = jax.block_until_ready(make(n, seed))
            ref, result = jax.block_until_ready([fn(*args) for fn in fns.values()])
            errors = [float(np.max(np.abs(np.asarray(x)-np.asarray(y)))/np.max(np.abs(x)))
                      for x, y in zip(ref, result)]
            assert len(ref) == len(result) == 4 and all(e < 1.e-10 for e in errors)
            del ref, result
            names = list(fns)
            for rep in range(3):
                order.shuffle(names)
                for i, name in enumerate(names):
                    start = time.perf_counter_ns()
                    value = jax.block_until_ready(fns[name](*args))
                    ns = time.perf_counter_ns()-start
                    del value
                    writer.writerow(['jax', n, seed, rep, i, name, ns,
                                     max(errors) if name == 'jit7' else 0, dots[name]])


if __name__ == '__main__':
    main()
