"""Reproduce the integer dimension checks and read the stored Taylor plans.

No package imports outside the Python standard library and these local files.
"""

from itertools import product
from math import comb

import cuts
import support_bound
import verify


def require(statement):
    if not statement:
        raise ValueError("check failed")


def main():
    verify.main()
    for n in (1, 2, 3, 4):
        C = comb(n + 2, 3)
        W = comb(n + 1, 2)
        require(cuts.shadow(n) == [support_bound.growing(i) for i in range(W + 1)])
        proof, work = cuts.obstruction(n)
        print("cubic", n, cuts.shadow(n), proof, work)
        if n == 4:
            require(proof == (0, 0, ((10, 10, 20),)))
            continue
        require(proof is None)
        for k, e in product(range(C), repeat=2):
            if k + e < C:
                require(next(support_bound.feasible(n, k, e), None) is None)
    print("Both finite tests passed")


if __name__ == "__main__":
    main()
