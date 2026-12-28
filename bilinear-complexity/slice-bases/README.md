# Saving products by changing the output basis

[89 improvements](results.md) · [Permutations](permutations.md) · [Prior work](prior-art.md) · [Checks](check.py) · [Lean](../../lean/Proofs/SliceData.lean)

Computing sums and differences before returning to the original coordinates can save products. Among 281 integer coefficient tables, 89 across 35 types improved on the saved baseline and 28 met a rational lower bound.

| ID and task | Saved | New basis | Follow-up |
|---|---:|---:|---|
| 6 union | 21 | 8 | Eight independent outputs |
| 18 XOR | 43 | 8 | Walsh cost, optimal |
| 19 puncture | 29 | 14 | [Padding gives minimum eight](../../convolution/punctured-xor/README.md) |
| 142 gcd | 11 | 5 | Divisor order, optimal |
| 272 permutations | 34 | 10 | [Shared block gives minimum nine](permutations.md) |

## Model and sample

For output $\sum_{ij}T_{ijk}x_i y_j$ count products of rational left and right linear forms in order. Exclude linear maps, runtime and circuit size.

| Development family | Count | Improved | Saved | Best of both | Matched bound |
|---|---:|---:|---:|---:|---:|
| Sets | 87 | 36 | 1,547 | 1,239 | 18 |
| Polynomials and numbers | 62 | 24 | 769 | 683 | 7 |
| Matrices | 83 | 19 | 716 | 643 | 2 |
| Tensors | 49 | 10 | 552 | 507 | 1 |
| **Total** | **281** | **89** | **3,584** | **3,072** | **28** |

The baseline takes the minimum of 33 operations in each of three series. Keep the cheaper option per task. Of 89 improved plans, 43 use integers alone. Related and isomorphic tasks occur. Adding [six interval plans](../../convolution/punctured-xor/README.md) and follow-ups for 19 and 272 gives 90 improvements, 3,055 products and 30 matched bounds. [Task 150](../../convolution/wrap-three/README.md) explains a saved gap without adding a win.

## Method

Fix an axis and form slices $M_i$. Decompose $M(v)=\sum_i v_iM_i$ of rank r into r outer products. Choose independent coefficient vectors, invert the basis and restore axis order. For lengths through six enumerate nonzero ternary vectors modulo sign. At seven through nine use nonzero binary vectors and full sign vectors. From ten use unit vectors. Sort by rank, absolute sum and lexicographic order, greedily retaining independent choices. Choose the cheapest axis. This finite dictionary and unequal search effort preclude an equal-budget learning comparison. It misses shared products across rows and embeddings into larger spaces.

## Evidence

- [Tables](tables.jsonl) store cells as left, right, output and weight with omitted zeros. Integer outer products sum to `scale` times the target. `minor` gives a submatrix and inverse. Interval plans are separate.
- [Baseline](baseline.tsv) has 27,819 entries in operation order as product count / common denominator. Rank by count only. Historical formulas are outside this extract.
- `python3 -E -B -S check.py` recomputes basis independence and rank sums, 18,938 coefficients of improvements, 28 minors and special plans.
- [Slice](../../lean/Proofs/Slice.lean) proves rational lifting and flattening bounds. [SliceData](../../lean/Proofs/SliceData.lean) and [SliceExtra](../../lean/Proofs/SliceExtra.lean) come from [render.py](render.py). `pOk`, `minimum` and `intervalOk` certify plans, minima and integer alternatives. [Lean scope](../../lean/README.md)

Development data, 28 December 2026. Coefficients extracted from finite circuits are checked on independent symbols. Original extraction, arbitrary-precision source semantics, search, learner attribution and generalization remain outside this evidence.
