"""Replay discovery on integer terms without block identities or determinant tests."""
from collections import Counter
from statistics import median
from time import process_time_ns

from cubes import candidates, rebuild, schedule
from reblock import coeff, form, pp, plans, as_algorithm
from schedules import choose


def normalize(plan):
    # Neutralize row signs without discarding the scalar on the whole term.
    terms = Counter()
    for value, rows in plan:
        shape = []
        for v in rows:
            sign = 1 if next(x for x in v if x) > 0 else -1
            shape.append(tuple(t*sign for t in v))
            value *= sign
        terms[tuple(shape)] += value
    return terms


def size(choice):
    coefficients, accepted = choice
    return sum(v != 0 for v in coefficients.values()) + sum(c.size() for c in accepted)


def experiment(n, runs=32):
    # Only the input and the post-search comparator below know the target.
    terms = [(coeff(p), form(n, p)) for p in pp(n)]
    start = process_time_ns()
    pool = list(candidates(terms, budget=1000000))
    slots = schedule(terms, pool)
    answer = list(rebuild(terms, slots))
    cpu = process_time_ns() - start
    if normalize(answer) != normalize(plans(n, choose(n))):
        raise ValueError(f"implicit plan disagrees with discovery on {n}")
    if n == 6:
        as_algorithm(n, answer)
    masked = size(schedule(terms, [c for c in pool if not c.fixed]))
    arbitrary = [size(schedule(terms, pool, seed)) for seed in range(runs)]
    overlap = size(schedule(terms, pool, disjoint=False))
    return [n, len(terms), len(pool), len(slots[1]), masked, overlap, len(answer),
            min(arbitrary), median(arbitrary), max(arbitrary), cpu, *arbitrary]


def main():
    runs = 32
    print("n", "original", "cubes", "used", "without_fixed", "allow_overlap",
          "discovered", "random_best", "random_median", "random_worst", "cpu_ns",
          *(f"shuffle_{i}" for i in range(runs)), sep="\t")
    for n in range(5, 10):
        print(*experiment(n, runs), sep="\t", flush=True)


if __name__ == "__main__":
    main()
