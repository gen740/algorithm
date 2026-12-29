# A paired-product proof for alternating matrix slices

[Known results](../README.md) · [Exact checker](check.py) · [Public manifest](SHA256SUMS)

Let K be a field of characteristic different from two. Give an arbitrary
n by n alternating matrix A one independent input aᵢⱼ for each i < j.
Consider the ordered bilinear complexity of (A,x) ↦ Ax. Computing all
coordinates of u ∧ v has the same rank by permuting the three ports.
The following argument gives the exact count

    R = n(n−1)/2 + n − 1.

The [Ye–Lim preprint, §15, Theorem 15.3](https://arxiv.org/pdf/1601.00292#page=31)
prints n²−n−⌈(n−1)/2⌉+1 as an upper bound. For n = 3 use Proposition 15.2
instead, which gives five. Here the comparison starts at n = 4.
**Known optimum.** [Fawzi et al., Figure 4b](https://doi.org/10.1038/s41586-022-05172-4)
already give the displayed count for general n. [Liu, Theorem 6.1](https://hexagonmath.org/pdf/2611.01113v1#page=5)
proves the matching lower bound over every field. The calculation below
reproduces the optimum when 2 is invertible. For example, 135 products
at n = 16 match the known optimum. We count no new record at any width.

## Upper bound

For each desired output uᵢ(x)vᵢ(y) − vᵢ(x)uᵢ(y) define the rank-one matrix
Pᵢ = (uᵢ−vᵢ)(uᵢ+vᵢ)ᵀ. Write Dᵢ = uᵢuᵢᵀ − vᵢvᵢᵀ. The desired slice is
Pᵢ−Dᵢ. Select a basis among the Dᵢ. Only for those pivots, also compute
Pᵢᵀ. These pairs recover all basis vectors as (Pᵢ+Pᵢᵀ)/2.
If m outputs are requested this uses at most m + dim span{Dᵢ} products.
All coefficient solving is exact and done before the resulting algorithm
receives x and y.

Take the requested pairs to be the endpoints eᵢ,eⱼ of the edges of a
graph on n vertices. Then Dᵢⱼ = Eᵢᵢ − Eⱼⱼ, of span dimension n−c where c
is the number of connected components. A spanning forest realizes the
pivots. On the complete graph, m = n(n−1)/2 and c = 1. For a general
support this is an upper bound. The full-graph lower bound below does
not automatically apply to missing edges.

## Lower bound

Let L be the span of the r rank-one matrices uᵢvᵢᵀ obtained from any
algorithm by leaving the matrix-input port free. L contains the whole
alternating subspace of dimension m. The kernel of the map
S(M) = M + Mᵀ on L is precisely that subspace. Put h = dim S(L).
Then r ≥ dim L = m+h.

Suppose h ≤ n−2. Choose h of the rank-one generators with S-images
forming a basis of S(L). Take any nonzero x annihilating the h selected
left vectors under transpose. For each selected generator M, xᵀS(M)x
vanishes, so it vanishes for every M in L. On each original rank-one
generator uvᵀ this says 2(xᵀu)(vᵀx) = 0. Thus either Mx = 0 or Mᵀx = 0.
In the latter case Mx = S(M)x. Consequently Lx ⊆ S(L)x and dim Lx ≤ h.

But the vectors Ax with A alternating span the (n−1)-dimensional space
annihilated by xᵀ. For example, choose p with xₚ ≠ 0. The n−1 independent
vectors eᵢxₚ − eₚxᵢ for i ≠ p are all of this form. This contradicts
h ≤ n−2. No positivity or non-isotropic-vector assumption is used.

## Reproduction and scope

Run `python3 -BS check.py` in this directory. The [standalone generator](check.py)
uses the star at vertex 0 as a spanning tree. For i,j other than 0 the
correction is Dᵢⱼ = D₀ⱼ − D₀ᵢ. Each sparse triple (a,b,c) contributes
(aᵀx)(bᵀy)c to **twice** the exterior product. Divide the sum by two.
To compute Az instead, contract c with the independent entries Aᵢⱼ,
contract b with z, and use a as the output vector. This follows from
xᵀAz = ∑ Aᵢⱼ(xᵢzⱼ − xⱼzᵢ) over i < j.

The check expands the integer identity in every ordered coordinate at
sizes 2 through 20 and rejects a corrupted coefficient. The lower bound
here is a written argument. The table compares against a historical
bound to illustrate the savings already achieved in the literature.

| n | Ye–Lim upper bound | Known optimum reproduced here |
|---:|---:|---:|
| 4 | 11 | 9 |
| 5 | 19 | 14 |
| 10 | 86 | 54 |
| 16 | 233 | 135 |
| 20 | 371 | 209 |

For related literature see [Ye and Lim, journal version, Theorem 12](https://www.stat.uchicago.edu/~lekheng/work/struct.pdf#page=43).
Equivalent formulations include computing all two-column minors of a
two-row matrix and spanning the entire alternating matrix space by
rank-one matrices. The port permutation above explains why the exterior
product theorem settles the matrix–vector question.

The shared correction is a hand-designed construction. Multiplications
by constants and additions are free. The result concerns ordered rank
over K, with no claim about border rank, machine cycles, unrestricted
arithmetic complexity or characteristic two.
