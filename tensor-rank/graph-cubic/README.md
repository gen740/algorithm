# When do edges force an extra product?

Let $G$ be a finite simple bipartite graph with $n$ vertices and $m$ edges. Use symmetric matrices with a free diagonal and one free off-diagonal entry per undirected edge. On three such matrices take

$$
T_G(A,B,C)=\operatorname{tr}(ABC).
$$

**Theorem.** Over $\mathbb Q$, $\mathbb R$ and $\mathbb C$,

$$
R(T_G)\ge n+2m,\qquad
R(T_G)=n+2m\ \Longleftrightarrow\ G\text{ is a matching with possible isolated vertices}.
$$

Consequently two edges sharing even one vertex force at least $n+2m+1$ products. The four-cycle attains this stronger bound. Its **ordinary tensor rank is exactly 13**.

A product here multiplies a linear form in $A$ by a linear form in $B$ and contributes to any number of output coordinates paired with $C$. Linear operations are free. The problem asks for those output coordinates, not the entire unrestricted matrix product. Rank-one terms may have three different factors. We make no assertion about border rank.

## Why a cubic suffices

Cyclic shifts and transposition make this trilinear form symmetric. Write $p_u$ for diagonal entries and $f_i$ for edges. There are no triangles, so a closed three-step walk either stays on a vertex or traverses an edge twice and a loop once. Hence

$$
T_G(X,X,X)=\sum_u p_u^3+3\sum_{i=uv}(p_u+p_v)f_i^2.
$$

Polarization recovers the full tensor. A weighted cube $wL^3$ gives the single term $(wL)\otimes L\otimes L$ over the same field, even if $w$ has no rational cube root.

* [Proof of the criterion](proof.md) including the lower bound for arbitrary products.
* [Thirteen weighted cubes](cycle.md) with an integer identity and a rational family.
* [Prior work and scope](prior-art.md).

## Verification

From the repository root, run with Python 3.10 or later.

```sh
shasum -a 256 -c tensor-rank/graph-cubic/SHA256SUMS
python3 -EBS tensor-rank/graph-cubic/check.py
```

[The checker](check.py) builds the ordered coefficients from the matrix units. It checks the compact identity, the rational family on an interpolation grid and an extra fractional input, a deliberately reversed sign, and all 119 labelled matchings on one through six vertices. The lower bound is a written proof.

The starting four-cycle upper bound came from an archived computation. A structural search identified the graph in different coordinates. The matching obstruction and the derivation of the family are mathematical arguments supplied separately. They are not evidence of a learned prover.

[Code license](../../LICENSES/Apache-2.0.txt) · [Notes license](../../LICENSES/CC-BY-4.0.txt)
