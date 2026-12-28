# Fewer swaps at the same size and depth

[Circuits](README.md) · [Probability and bound checks](swaps.py) · [Weighted enumeration](ternary.cc)

For a uniform permutation of 100 distinct values count only exchanges. Relabeling saves about 127 or 144 swaps on average. All comparisons still execute, so implementations that always write both outputs may see no benefit.

| Size / depth | Original mean | New mean | Reduction | Input labels |
|---|---:|---:|---:|---|
| 1,025 / 28 | 461.063353 | [334.159304](perm1025.json) | 27.52% | [Permutation](perm1025.perm) |
| 1,029 / 26 | 476.288791 | [332.324897](perm1029.json) | 30.23% | [Permutation](perm1029.perm) |

Compare [Dobbelaere's mean](https://bertdobbelaere.github.io/sorting_networks_avgswaps.html) and [worst case](https://bertdobbelaere.github.io/sorting_networks_maxswaps.html). Optimality here is confined to relabelings of each circuit.

## Preserving order

Assign physical labels to logical wires. Compare the indicated physical pair in increasing order and sort their labels as well. With labels 7 and 2, wire 2 receives the smaller value and becomes the first logical wire's label. The network sorts its labels, so final physical and logical indices agree. The checker verifies every gate, permutation, final label and depth.

## Avoiding 100! trials

Mark each value in turn. Encode smaller values as 0, the mark as 1 and larger values as 2. Counting only (1,0) counts each exchange once. With $k$ smaller values there are $100\binom{99}{k}$ configurations. A sorted column of height $h$ with $z$ zeros carries weight $\binom hz$, multiplied by $h-z$ if marked. Count after the first twelve column pairs with local ranks, then after column sorting with global ranks. Check the total weight for each $k$.

## Matching lower bound

A reversed label order changes exchange probability $p$ to $1-p$. Summing the cheaper orientation gives $B$. Trace those choices backward from sorted column labels. An inverted post-comparison pair forces at least one change along its paths. Let $\delta$ be the smallest extra cost $|2p-1|$ there. Four disjoint columns contribute independently.

| Depth | B | Conflict index from zero | δ | Attained B + 4δ |
|---|---:|---:|---:|---:|
| 28 | 333.756601378 | 75 | 0.100675590 | 334.159304 |
| 26 | 332.168217103 | 39 | 0.039169854 | 332.324897 |

The checker compares exact fractions. Arbitrary redesign remains open.

## Replay

Use Clang or GCC with 128-bit integers and assertions enabled.

```sh
python3 -E -B -S check.py
work=$(mktemp -d)
c++ -std=c++20 -O3 ternary.cc -o "$work/ternary"
python3 -E -B -S swaps.py "$work/ternary"
```
