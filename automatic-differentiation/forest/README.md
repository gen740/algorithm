# Exact product counts for mixed derivatives on forests

[Differentiation](../README.md) · [14 comparisons](comparison.tsv) · [Generator](forest.py) · [Checker](check.py) · [Lean cases](../../lean/Proofs/ForestData.lean)

For four directions, request the value, all first derivatives and pairs 12, 23 and 34. With full inputs direct expansion costs 21 matrix products. **Seventeen suffice and sixteen cannot work** in the whole-matrix bilinear model. The same tensors occur in subset and divisor problems.

## The rule

Use a simple undirected graph on $d$ directions with edge set $E$ of requested pairs and $z$ isolated vertices. Present second-order inputs have independent masks $L,R\subseteq E$. Missing entries vanish. Over a field of characteristic other than two the minimum for a forest is

$$
1+d+2|E|+z+|L|+|R|.
$$

Each product takes a linear combination on the left times one on the right. Linear maps and reuse are free. An edge joining two isolates costs nothing extra when both new second-order inputs vanish. A triangle with full masks gives 16 by this formula but [14 suffice and are optimal](../mixed-jets/README.md).

## Construction and proof

Compute the constant and the following two products per edge.

$$
P_{ij}^{\pm}=(A_i\pm A_j)(B_i\pm B_j)
$$

Half the difference recovers the cross terms. Add a diagonal product for each isolated vertex. Choose a basis among the directions used. For each basis vector $w$, subtract the constant and the known $A_wB_w$ from $(A_0+A_w)(B_0+B_w)$ to recover a first derivative. Invert the basis and add the available second-order inputs times the opposite constant. [ForestUpper.upper](../../lean/Proofs/ForestUpper.lean) also works for cycles.

[Forest.lower](../../lean/Proofs/Forest.lean) uses [slice substitution](https://arxiv.org/abs/1504.03732) over any field. Remove left edge and isolated inputs, right edge inputs, then the constant and first outputs. The remaining first-by-first block has two entries per edge. At a leaf, eliminating its row preserves its column pivot because the diagonal vanishes. Eliminate the column, discard the edge and repeat. Lean assumes a `Peel` order. The paper explains the graph argument.

## Reinterpreting [saved tables](../../bilinear-complexity/slice-bases/tables.jsonl)

Deletion maps swap the left and output axes. The checker swaps the factors back.

| ID | Structure | Previous → new per case | Minimum |
|---|---|---:|---|
| 1, 34 | Triangle | 19 → 14 | [Complete pairs](../mixed-jets/README.md) |
| 2, 35 | Four-vertex path | 21 → 17 | Forest |
| 3, 36 | Four-vertex star | 21 → 17 | Forest |
| 4, 37 | Two disjoint edges | 17 → 13 | Forest |
| 5, 38 | Edge and two isolates | 13 → 11 | Forest |
| 132 | Divisors with one diagonal and one pair | 12 → 10 | [Partial diagonal](../higher-jets/README.md) |
| 133 | Divisors on a three-vertex path | 15 → 12 | Forest |
| 136 | Coprime divisors, edge and isolate | 11 → 9 | Forest |
| 137 | Coprime divisors, edge and three isolates | 15 → 13 | Forest |
| **14** | **4,661 coefficients** | **235 → 188** | **47 fewer (20%)** |

`python3 -E -B -S check.py` verifies rational coefficients. [ForestData](../../lean/Proofs/ForestData.lean) certifies 14 upper bounds (`pOk`) and 11 matching forest minima (`min`). The other three need the correspondences above. The [baseline](comparison.tsv) records the best counts from the earlier experiment. These retrospective selections from 281 tables include axis permutations. They cannot estimate out-of-sample transfer.

For the full path, [Bläser's bound in Zuiddam, Theorem 4](https://arxiv.org/abs/1504.05597) gives 15 or 14 at parameters 1 and 2. [Simultaneous Waring rank](https://arxiv.org/abs/1711.00089) requires shared forms. Priority of this forest formula remains open.
