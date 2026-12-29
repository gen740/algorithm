# Inserting one letter into a pair and summing over rotations

[Bilinear complexity](../README.md) · [Implementation](cyclic.py) · [Integer schedules](plans.json) · [Independent check](check.py) · [Manifest](SHA256SUMS)

An ordered pair has weight $A_{ij}$ and a single letter has weight $x_k$. Insert the letter in each of the three slots of the pair. Give each resulting word weight $A_{ij}x_k$, then add weights within each class of cyclic rotations. **Keep multiplicities and distinguish reversal.** For example, inserting 2 into 01 produces 201, 021 and 012. Two belong to the class of 012 and one to the class of 021. This convention also gives three copies when every letter is the same.

We count products of a linear form in $A$ and a linear form in $x$ over a field of characteristic zero. Linear maps, including divisions by constants, are free. The result concerns ordinary bilinear rank.

| Letters | Outputs | Direct products | Symmetric part | Orientation part | Exact minimum |
|---:|---:|---:|---:|---:|---:|
| 2 | 4 | 8 | 4 | 0 | **4** |
| 3 | 11 | 27 | 10 | 3 | **13** |
| 4 | 24 | 64 | 20 | 9 | **29** |

The direct method computes $A_{ij}x_k$ once per ordered triple and reuses it for the three insertions. The table compares costs for the same map. It does not report a speed measurement or a historical record.

## The 13 products

Use the ten evaluations of the homogeneous cubic

$$ F(t)=\left(\sum_{i,j} A_{ij}t_i t_j\right)\left(\sum_k x_k t_k\right) $$

at the following points. Each evaluation uses one product.

* The three coordinate vectors $e_i$.
* Both $e_i+e_j$ and $e_i-e_j$ for each of the three pairs $i<j$.
* The vector $e_0+e_1+e_2$.

The last three products are

$$ (A_{01}-A_{10})x_2,\qquad (A_{12}-A_{21})x_0,\qquad (A_{20}-A_{02})x_1. $$

Write $D_{012}$ for their sum. The ten evaluations determine the total weight for each **multiset** of letters, ignoring order. The three products determine how to split the weight of the multiset containing three distinct letters between its two orientations.

### Read out the coefficients

Let $C_{ijk}$ be the coefficient of the monomial $t_i t_j t_k$ in $F$, so the order of its subscripts is immaterial. Put $s_i=F(e_i)$ and $p_{ij}^{\pm}=F(e_i\pm e_j)$ for $i<j$. Then

$$
\begin{aligned}
 C_{iii}&=s_i,\\
 C_{iij}&=(p_{ij}^{+}-p_{ij}^{-})/2-s_j,\\
 C_{ijj}&=(p_{ij}^{+}+p_{ij}^{-})/2-s_i,\\
 C_{ijk}&=F(e_i+e_j+e_k)-p_{ij}^{+}-p_{ik}^{+}-p_{jk}^{+}+s_i+s_j+s_k
 \quad(i<j<k).
\end{aligned}
$$

The last line is inclusion-exclusion. Each ordered triple contributes three times to its multiset. With a repeated letter there is just one cyclic class, so its output is $3C_{ijk}$. For distinct letters $i<j<k$, put $K_{ij}=A_{ij}-A_{ji}$. The two outputs satisfy

$$
\begin{aligned}
 Y_{ijk}+Y_{ikj}&=3C_{ijk},\\
 Y_{ijk}-Y_{ikj}&=D_{ijk}=K_{ij}x_k+K_{jk}x_i+K_{ki}x_j.
\end{aligned}
$$

Indeed, each ordered pair contributes twice to one orientation and once to the other. Reversing the pair exchanges the two counts. Thus $Y_{012}=(3C_{012}+D_{012})/2$ and $Y_{021}=(3C_{012}-D_{012})/2$. The entire three-letter schedule can return twice the answer with integer coefficients.

## Why 12 cannot suffice

For $n$ letters, the same evaluations use $m=\binom{n+2}{3}$ products, one per singleton, two per pair and one per triple. The $m$ multiset totals $3C_{ijk}$ are linearly independent as bilinear forms because each has nonempty support disjoint from the others. They all vanish on skew-symmetric $A$.

A possible saving would be to share some products between these totals and the orientation differences. The following elimination rules it out.

1. Suppose an algorithm uses $r$ products. Express the $m$ totals and all the differences as linear combinations of those products. The $m$ rows for the totals have rank $m$. Choose $m$ product columns forming an invertible minor in these rows.
2. From each difference subtract a linear combination of the totals so its coefficients vanish in all chosen columns. All modified differences together now use at most $r-m$ products.
3. Restrict to $A=K/2$ for an arbitrary skew-symmetric $K$. The totals vanish, so the modified differences are the original $D_{ijk}$. Their map is the exterior product of a two-vector with a vector.

Consequently, with $V$ the letter space and $R$ denoting ordinary bilinear rank,

$$
R(Y)=\binom{n+2}{3}+R\bigl(\Lambda^2 V\times V\xrightarrow{\ \wedge\ }\Lambda^3 V\bigr).
$$

The upper bound follows by computing the two parts separately. The lower bound above uses the vanishing of the totals on the restricted inputs. It needs no general assumption about tensor rank additivity.

For three letters $D_{012}$ is the dot product of the three independent coordinates $(K_{12},K_{20},K_{01})$ with $x$. Its matrix has rank three. This proves $r\ge10+3=13$. For two letters there are no orientation differences.

## Four letters in 29 products

The symmetric part now needs 20 products. For $i\ne j$ let $k<l$ be the complementary pair in $\{0,1,2,3\}$ and define

$$ B_{ij}=\operatorname{sgn}(i,j,k,l)K_{kl},\qquad B_{ii}=0. $$

This is an invertible signed relabeling of the six independent skew entries. The $i$th entry of $Bx$ equals $(-1)^i D_{jkl}$ for the ascending triple complementary to $i$. The [known minimum for alternating matrix times vector](../../known-results/exterior/README.md) gives $6+4-1=9$ products. Hence the minimum here is $20+9=29$.

For an explicit schedule, put $d_j=\sum_{k=1}^3 B_{jk}$ for $1\le j\le3$. Compute

$$
\begin{aligned}
 q_{ij}&=B_{ij}(x_i+x_j) && (1\le i<j\le3),\\
 u_j&=(B_{0j}+d_j)(x_0+x_j),&
 v_j&=(-B_{0j}+d_j)(x_0-x_j).
\end{aligned}
$$

Then $2(Bx)_0=\sum_{j=1}^3(u_j+v_j)$ since the $d_j$ sum to zero. For $1\le j\le3$,

$$ 2(Bx)_j=v_j-u_j+2\sum_{k>j}q_{jk}-2\sum_{1\le k<j}q_{kj}. $$

## Reproduction

Run `python3 -EBS check.py` in this directory. The checker builds the definition by inserting a letter and grouping rotations. It compares every coefficient, including zeroes, checks the output split and exercises the rational evaluator. It also rejects a deliberately corrupted output coefficient at each size. The expected counts are 32, 297 and 1,536 coefficients for two, three and four letters. This checks the constructions. The lower bound is a written proof.

```python
from cyclic import shuffle

a = [[0, 1, 0], [0, 0, 0], [0, 0, 0]]
y = shuffle(a, [0, 0, 1])
assert y[0, 1, 2] == 2 and y[0, 2, 1] == 1
```

Each row of `products` in [plans.json](plans.json) contains three integer vectors $a,b,c$. Add $c(a^\top\operatorname{vec}(A))(b^\top x)$ to the output accumulator, then divide the final vector by `scale`. The matrix is flattened row by row. The scales for two, three and four letters are 2, 2 and 4. The output order is `words`, using the least rotation of each word. Run `python3 -EBS cyclic.py` to print the schedules. From the repository root run `shasum -a 256 -c bilinear-complexity/cyclic-shuffle/SHA256SUMS`.

## Origin and related work

A search on a development problem reduced a saved three-letter solution from 14 products to 13. It reused intermediate products from an unsuccessful numerical search and completed the remaining equation with a hand-designed rule. The short formulas above, the lower-bound argument and the four-letter extension were derived afterwards. The 14-product starting point was internal. The search result alone does not demonstrate a benefit from learning.

Here the operation is an ordinary word shuffle followed by projection onto rotations, with the left pair still ordered. The [literature on cyclic shuffle compatibility](https://doi.org/10.1007/s00026-023-00669-9) studies statistics on cyclic permutations. The alternating kernel uses the known result of [Fawzi et al., Figure 4b](https://doi.org/10.1038/s41586-022-05172-4) and [Liu, Theorem 6.1](https://hexagonmath.org/pdf/2611.01113v1#page=5). Interpolation and elimination are standard techniques. We make no claim of priority for the resulting ranks.
