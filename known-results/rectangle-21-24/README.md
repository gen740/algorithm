# A 21 by 24 incidence matrix with 212 entries and no full three by three

[Known results](../README.md) · [Public manifest](SHA256SUMS) · [Two witnesses](certificates.jsonl) · [Verification](check.py) · [Construction](cert.py) · [Studies](../../README.md)

**Known lower bound.** [InfinitySpeed reported 212 on 8 December 2026](https://github.com/jasondavies/zarankiewicz-numbers/issues/2). Our two witnesses attain that count. They illustrate different constructions and give no improvement to the published bound.

Place as many ones as possible in a binary matrix subject to every three rows having at most two ones in common. Row and column indices can be arbitrary. In graph terms the two parts of a bipartite graph have sizes 21 and 24, and the graph must contain no complete bipartite graph on three vertices in each part.

| Construction | Number of ones | Scope |
|---|---:|---|
| [J. Davies, bounds under investigation](https://github.com/jasondavies/zarankiewicz-numbers/tree/7c38abbb38916daac5fc681665ef39b7759e0b0e#bounds-under-investigation) | 210 | Upper bound 216 in the same table |
| [InfinitySpeed, 8 December 2026](https://github.com/InfinitySpeed/mathematical-results/blob/5b1a28e5b0b60f8f10580ac816f27fc506158641/graph-theory/extremal-graphs/zarankiewicz/21x24/witness.txt) | 212 | Direct 21 × 24 witness |
| [Son Le, 19 December 2026](https://github.com/jasondavies/zarankiewicz-numbers/issues/4) | 212 | Delete one row of weight nine from 221 ones in 22 × 24 |
| Best size restriction of [pinetail-a, 9 December 2026](https://github.com/daniel-munro/leaps-in-bounds/blob/b0333cc50e76c1795e3cf5c1f4a346a21facd3b9/certificates/zarankiewicz/zarankiewicz-25-3-lower-252.yml) | 211 | Calculated here, both orientations |
| Restrictions plus simultaneous edits | 212 | Two further examples |

## A short construction

Take the 25 by 25 matrix with 252 ones found by Antigravity and submitted by pinetail-a. Number rows from the top and columns **from the right**, starting at zero. Delete rows 8, 20, 22 and 23, together with column 12. In the original coordinates add (0,16), (24,0) and (24,9) to the remaining 209 entries. This yields the second row degree distribution below. The executable check identifies the witness up to row order.

There are 72 choices attaining **211** by restriction, counting tied choices and both orientations. None allows even one more entry without another change. All 25 choices for the omitted column are inexpensive to check by sorting row weights. An inverse construction begins with prospective insertions, finds all pairs of rows conflicting with each, and searches for deletions hitting each pair. It must finally check whether the insertions interfere with each other. The direct search repaired multiple complete rows at once and generated both rows of the table below. Inverse search recovered a solution from the same donor. The search operators and the preservation of suboptimal restrictions were human and model design choices. Search chose the specific combinatorial edits.

## Comparing the examples

The columns below count rows at each weight. For the 22 × 24 source, deleting row 3, 13, 17 or 21 (numbered from one) yields the same histogram in all four cases.

| 21 × 24 witness | Weight 8 | Weight 9 | Weight 10 | Weight 11 |
|---|---:|---:|---:|---:|
| InfinitySpeed | 1 | 2 | 12 | 6 |
| Son Le, after one deletion | 0 | 3 | 13 | 5 |
| Archived example 1 | 0 | 1 | 17 | 3 |
| Archived example 2 | 0 | 6 | 7 | 8 |

Row weights survive independent row and column permutations. Each archived example is inequivalent to the other and to the five examples compared above. This test makes no classification claim about other matrices with 212 ones. The cited table supplies the upper bound of 216. The exact maximum remains outside this check.

## Check

Run `python3 -BS check.py` with the standard library. Each row is stored as a nonnegative 24-bit integer. The checker sums the ones, checks all 1,330 triples of rows and all 2,024 triples of columns and verifies the distinct degree sequences. The files contain the derived incidence vectors. The `ref` strings identify search trials and have no role in verification.

Optionally pass the linked public `zarankiewicz-25-3-lower-252.yml` to the same command. It checks its SHA-256, validates the donor, enumerates the restrictions and replays the three insertions. No third-party program is executed.
