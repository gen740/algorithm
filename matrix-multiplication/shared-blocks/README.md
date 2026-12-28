# Rectangular products with a shared left factor

[Matrix index](../README.md) · [All 44 constructions](records.tsv) · [Comparison](comparison.tsv) · [Sources and terms](NOTICE.md)

For 42 shapes, these ordered bilinear formulas use fewer products than the minimum rational count in the cited December 2026 comparison. Six shapes also occur in the [earlier archive](../catalogue/records.csv), with higher counts there. Two shapes have both an integer implementation and a shorter rational one. Count one multiplication of a left linear form by a right linear form. Linear arithmetic is free. Priority, optimality and runtime gains remain open.

| Shape | Published comparison | Integer here | Rational here |
|---|---:|---:|---:|
| 4×6×17 | 298 | 295 | |
| 11×14×16 | 1,520 | 1,517 | 1,494 |
| 13×14×16 | 1,796 | | 1,771 |
| 11×14×20 | 1,896 | 1,872 | |

## Factor the computation

Start from a parent of shape (m,k,n). Replace its entries by blocks of shapes (a,b), (b,1), and (a,1) on the output. The new shape is (ma,kb,n). Whenever g products have proportional left forms, absorb their scalar ratios into their right forms, concatenate those right columns, and multiply the common block by the b-by-g matrix once. Scatter the resulting g columns using the parent output vectors. Each group therefore costs a scheme of shape (a,b,g). Dimensions can be permuted by permuting the three factors of the trace tensor, transposing on reflections. This gives identities in ordered coefficients without assuming the entries commute.

For 11×14×16, the 2×4×11 parent has 71 products. With a=7, b=4 they form one pair and 23 triples. The count is 45 + 23 × 63 = 1,494. The integer alternative pays 64 per triple. Search chose the parents and groupings within a human-designed composition rule.

## Verify

Run from this folder with Python 3.10+ and a writable cache directory.

```sh
python3 -E -B -S check.py ./cache --fetch
python3 -E -B -S check.py ./cache
```

The first run downloads four public JSON tables listed in [children.tsv](children.tsv) and checks their normalized SHA-256. The second is offline. The fifth source (child13) was used when deriving a stored parent. Use a temporary cache outside the repository to keep the checkout clean.

* **Z**. The compressed JSON files in [integer](integer/) give complete formulas. Decompress one to use [certify.apply](certify.py). The checker verifies hashes and expands every ordered coefficient, including implicit zeros.
* **Q**. The [recipes](recipes.json) list a parent key and a partition of its zero-based products. The checker expands all parents and child tables exactly, verifies proportionality, complete coverage and dimensions, and adds the proven block costs. This is a compositional certificate. The SHA-256, denominator, height and nonzero counts in the records refer to the original expanded orientation. Its coefficients were rechecked before archiving. Different equivalent orientations can have different hashes.

In sparse JSON each term consists of three lists of zero-based index and integer weight pairs, in row-major A, B and transposed-output order. Divide once by the common denominator. The integer programs need no division. In records.tsv, public is the smallest sourced upper bound and before also includes earlier local and elementary derived bounds. The calls field uses axis.width.cost*count. Shape count collapses coefficient variants. No claim of 42 independent research advances is intended.
