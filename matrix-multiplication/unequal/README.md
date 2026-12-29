# 8 by 32 times 32 by 19 in 2,876 ordered products

[Matrix products](../README.md) · [Integer program](program.json.gz) · [Check and evaluate](check.py)

The [program](program.json.gz) multiplies arbitrary matrices with no
division and preserves the order of the factors. The same identity works
over associative rings. The third index in the file runs through the
transpose of the output, so the equivalent sorted format is ⟨8,19,32⟩.

| Construction | Scalar products | Coefficients |
|---|---:|---|
| Entry by entry | 4,864 | Integer |
| [Orly, release 15](https://github.com/avivorly/matmul-explicit-schemes/blob/5409bc96ac7af970e59cacd66c7bc1a17c6e843f/r15/8x19x32-r2916.json) | 2,916 | Rational |
| Unequal blocks and shared forms | 2,876 | Integer, absolute value at most 3 |

## Where the savings come from

Start with the previous 96-product ⟨2,4,15⟩ grid. Split the 8 rows
in two groups of four, the reduction dimension in four groups of eight
and the 19 columns in eleven singles followed by four pairs. Extend
short groups with zeros. For a product with shared left factor, join
the surviving columns of each right factor and its associated output
weights in matching order. This gives one wider multiplication whose
output is sliced before the outer sums. No cross terms connect the
slices. A search chose the grid, orientation, lengths and reuse from
a library of exact decompositions. The rule allowing unequal pieces
and grouping proportional factors was supplied to the search.

The resulting subcalls are 22 products of shape ⟨4,8,5⟩ at 118 each
and two of shape ⟨4,8,6⟩ at 140 each. Their coefficients come from
[Lane Clark's SMRT](https://github.com/lclarko/smrt-fmm-schemes) through
Andrew Perminov's
[118](https://github.com/dronperminov/FastMatrixMultiplication/blob/441aea55ff2aad364cc2cee7e0d1d77012af6bd6/schemes/known/smrt-fmm-schemes/4x5x8_m118_cr405_cn1175_ZT_reduced.json)
and
[140](https://github.com/dronperminov/FastMatrixMultiplication/blob/441aea55ff2aad364cc2cee7e0d1d77012af6bd6/schemes/known/smrt-fmm-schemes/4x6x8_m140_cr470_cn1648_ZT_reduced.json)
files. See [notices](NOTICE.md).

Each term contains three lists of zero-based position and coefficient
pairs for row-major A, B and the transpose of C. For example, term 2000
forms the product of A[3,19] − A[3,27] with the sum of B entries in
column 16 at rows 8, 11, 24 and 27. It subtracts that product from C[3,16]
and adds it to C[3,18]. The unwanted coefficients cancel across terms.

## Comparison and verification

Uneven blocking has precedents in [AlphaTensor](https://doi.org/10.1038/s41586-022-05172-4),
[Chatain Lacelle](https://arxiv.org/abs/2606.13408) and
[Orly's release notes](https://github.com/avivorly/matmul-explicit-schemes/tree/5409bc96ac7af970e59cacd66c7bc1a17c6e843f/r13).
On 2026-12-29 UTC the comparison with the cited explicit formula gave a
saving of 40 products. This is an upper bound. Priority and optimality
are open here. Counting bilinear products omits additions, scaling and
memory costs. No speed or floating point accuracy claim is made.

Run `python3 -EBS matrix-multiplication/unequal/check.py` at repository root.
The standard-library checker verifies 23,658,496 ordered integer
coefficients including all required zeros. It compares the induced linear
operator on the second matrix for each of the 256 left matrix units.
`multiply` implements the actual row-major application. The program has
114,190 nonzero coefficients in its three lists of forms.
