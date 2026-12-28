# Sorting 100 values in 28 or 26 layers

[All 25 networks](../README.md) · [Fewer swaps](swaps.md) · [Checks](check.py) · [Lean](../../lean/README.md)

Four additional comparators shorten the longest dependency chain by two. Timing depends on the implementation.

| Circuit | Comparators | Layers | Change from Akiba |
|---|---:|---:|---|
| [SortForge](https://github.com/sortforge/sortforge/blob/ee56ffc54d3c01e831dd446a7a3c6887c7933ec9/records/sorting/README.md) | 1,035 | 32 | Earlier |
| [Akiba, Table 1](https://hexagonmath.org/2612.05751v1) · [Data](https://github.com/iwiwi/algorithm-proofs/blob/6d4b5eb6c1ba0f9a880652b9c4fa7b3c0e65b14e/02-Smaller-sorting-networks-for-23-input-sizes/networks/small/Sort_100_1031_32.json) | 1,031 | 32 | Baseline |
| [28 layers](Sort_100_1025_28.u32le.xz) | **1,025** | 28 | −6 and −4 |
| [26 layers](Sort_100_1029_26.json) | 1,029 | **26** | −2 and −6 |

## One extra comparator per column

![Four columns, two parity grids and a 97-comparator join](construction.svg)

1. Sort four columns of 25 in parallel using [130 comparators in 15 layers](https://bertdobbelaere.github.io/sorting_networks_extended.html) or [131 in 13](https://bertdobbelaere.github.io/sorting_networks.html#N25L131D13) per column.
2. Sort the 52 odd positions with 215 comparators and the 48 even positions with 193, numbering from one.
3. Each column contributes at most one extra zero to the odd side. The imbalance of at most four permits a 97-comparator join.

Both suffixes have the same 505 gates (215 + 193 + 97) in the same order. Each gate updates both depths to one plus their maximum. [Construction](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/reproduce.py) · [Wiring](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/network.svg)

The 28-layer construction uses the [13-row merger](https://github.com/sortforge/sortforge/blob/ee56ffc54d3c01e831dd446a7a3c6887c7933ec9/records/sorting/M4_C4_13_150_8.json) and 85 gates from [SortForge's 96-input design](https://github.com/sortforge/sortforge/blob/ee56ffc54d3c01e831dd446a7a3c6887c7933ec9/records/sorting/Sort_96_959_28.json). Group every fourth row of the even grid into four 3×4 mergers. SAT selected 12 gates for each group subject to arrival times. The total is $12\cdot5+4\cdot12+85=193$.

## Correctness

| Layers | Variables | Initial clauses | Derivations |
|---|---:|---:|---:|
| 28 | 2,249 | 6,448 | [50,779](proofs/S100.lrat.gz) |
| 26 | 2,257 | 6,472 | [50,693](proofs/Sort_100_1029_26.lrat.gz) |

The [checker](../rup.py) refutes an adjacent inversion by LRAT. Lean checks the [28-layer](../../lean/Proofs/Sort100.lean) and [26-layer](../../lean/Proofs/Sort100D26.lean) circuits and proves [sorting and conservation](../../lean/Proofs/Order.lean) over any linear order.

Independently, twelve disjoint initial pairs give 00, 01 or 11 each, plus one free bit. Check $2\cdot3^{12}=1,062,882$ column states, then $26^4=456,976$ sorted-column counts for the suffix. The [zero-one principle](../README.md#verification) lifts this to arbitrary values.

Each three-bit column of a small merger can be 000, 001, 011 or 111. Sorting the rows collapses 256 combinations to **35 reachable states** out of 4,096 possible binary patterns. [verify_cells](check.py) extracts all four mergers. Each succeeds on those states despite failures outside them.

## A conditional minimum of 97

Fix the first 928 or 932 gates and send the smaller value to the lower index. [verify_join](check.py) constructs 97 inputs from column zero counts. Leading zeros and trailing ones cannot move. Inside the remaining interval each input has a boundary across which a comparator must carry a zero. The 97 sets of possible wire pairs are disjoint. The actual join hits each exactly once. Changing the prefix leaves global size and depth open.

## Replay

Run `python3 -E -B -S check.py` here for wiring, depth, LRAT, enumeration and the suffix bound. The [reader](circuits.py) decodes little-endian unsigned 32-bit pairs from XZ or the JSON `nw` field. [Source archive](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/README.md)

<details>
<summary>Optional one-gate deletion tests</summary>

Ones only at zero-based positions 95 and 99 leave 1,0 at 97,98 if the last gate is removed. `python3 -E -B -S check.py --deletions` checks all 2,054 individual witnesses for [28 layers](Sort_100_1025_28.witnesses) and [26 layers](Sort_100_1029_26.witnesses). Simultaneous deletions and rewiring are outside this test.

</details>

<details>
<summary>Notices for reused SorterHunter and SortForge components</summary>

```text
MIT License

Copyright (c) 2017 bertdobbelaere
Copyright (c) 2026 totomanov

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

</details>
