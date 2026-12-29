# Sorting networks at 23 widths

[Home](../README.md) · [25 archived points](best.csv) · [3 additional arrays](grid/README.md) · [Circuits and proofs](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/README.md)

A comparator sends the smaller value to the lower wire. Size counts all comparators, depth measures the longest dependency chain and swaps count actual exchanges.

| Question | Result | Evidence |
|---|---|---|
| [Fixed depth](shallow/README.md) | Save 8, 3 and 1 at widths 35, 36 and 49 | All inputs. No proper subsequence works at 36 or 49 |
| [Size versus depth at 100](100-input/README.md) | 1,025 / 28 and 1,029 / 26 | 35 reachable states. Minimum 97 for the fixed prefix |
| [Expected swaps](100-input/swaps.md) | Down 27.52% and 30.23% | Exact over input relabelings for uniform distinct permutations |
| [Grid placements](grid/README.md) | 3,103 / 38 at 224 and 3,629 / 36 or 3,649 / 35 at 256 | Same-depth savings of 34, 22 and 6. Exact binary checks |
| [Repeated components](large/README.md) | 20 networks across 17 widths from 112 to 524,288 | Composition and byte comparison. Largest saves 1,566 and 3 |

Keep both sides of a tradeoff in the [snapshot](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/best.csv). The two relabelings duplicate existing points. Of the 25 snapshot points, 22 improve at least one metric without losing on the other. Three increase depth. Current worldwide standings are unknown.

## Verification

Thresholding commutes with min and max. Any adjacent inversion survives a threshold at its lower value. Binary correctness thus suffices for any linear order. Every comparator preserves multiplicities.

For five smaller networks the [checker](rup.py) creates six clauses per comparator, three per adjacent inversion indicator and one requiring an inversion. Positive LRAT hints derive the empty clause by RUP. For the three additional arrays see [grid verification](grid/README.md#exact-verification). For the twenty large snapshot entries see [composition assumptions](large/README.md#why-composition-works). [Lean](../lean/Proofs/Order.lean) verifies sorting and conservation at 35, 36, 49 and both 100-input variants. [Formal scope](../lean/README.md)

## Comparisons

| Source | Scope |
|---|---|
| [Van Voorhis](https://doi.org/10.1145/1500175.1500347) · [SortForge](https://github.com/sortforge/sortforge/blob/ee56ffc54d3c01e831dd446a7a3c6887c7933ec9/records/sorting/README.md) | Grid merging, terminal edits and periodic joins. 1,035 / 32 at 100 and 2,529 / 37 at 192 |
| [Young Merge](https://doi.org/10.5281/zenodo.25304469) · [Large constructions](https://github.com/Syed-ghaffar/young-merge/blob/49c62d67e1736aeb998a0eb6917d4d989a1a2550/series/README.md) | Sorted rows and columns. The 4×4 minimum assumes this domain |
| [Akiba, Smaller](https://hexagonmath.org/2612.05751v1) · [Data](https://github.com/iwiwi/algorithm-proofs/tree/6d4b5eb6c1ba0f9a880652b9c4fa7b3c0e65b14e/02-Smaller-sorting-networks-for-23-input-sizes) | Table 1 at 100 and above. Lemmas 3.1 and 5.1 underlie terminal edits and recursive composition |
| [Akiba, Shallower](https://hexagonmath.org/2612.05752v1) · [Pursley](https://doi.org/10.5281/zenodo.25575446) · [Dobbelaere](https://bertdobbelaere.github.io/sorting_networks_extended.html) | Prior depths 15 and 18. Compare size at equal depth |
| [Certified RAT](https://arxiv.org/abs/1612.02353) · [Harder](https://arxiv.org/abs/2012.04400) | Proof format and global minima at 11 and 12. Our lower bounds restrict prefixes or deletions |

Both Hexagon preprints dated 22 December 2026 disclose AI involvement. These results combine dedicated searches and reconstructions. Attribution to one method would be unwarranted.

Run `python3 -E -B -S check.py` at repository root for five small proofs, three grid proofs and twenty report checks. [Large proof replay](large/README.md#replay) · [Exact swap calculations](100-input/swaps.md#replay)
