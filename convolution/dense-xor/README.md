# Deleting coordinates from XOR convolution

[Convolution](../README.md) · [Single puncture](../punctured-xor/README.md) · [Finite certificates](check.py) · [Lean scope](../../lean/Proofs/Dense.lean)

Delete any five of sixteen coordinates from each input and from the output. The three masks may differ and may remove zero. **Sixteen products are still necessary and sufficient**, even for complex border rank.

Let $A,B,C$ be retained subsets of $\mathbb F_2^d$, with $a,b,c$ omissions from $N=2^d$. Compute $\sum_{i\in A,j\in B,\ i\oplus j=k}x_i y_j$ for $k\in C$ with free linear maps.

| Guarantee | Condition | Argument |
|---|---|---|
| Ordinary rank N over rationals, reals and complex numbers | $a+b+c<N$ | [Lovitz–Petrov splitting theorem](https://arxiv.org/abs/2103.15633) |
| Complex border rank N | $a<N$ and $a+3\max(b,c)\le N$ up to axis permutation | [Skew flattening](https://arxiv.org/abs/2411.14344) and [matroid union](https://kostochk.web.illinois.edu/math583/matroids3.pdf) |
| Complex border rank N | At most five holes per axis at 16, two at 8 | Orbit reduction and exact finite checks |

## Why the positions can vary

The normalized Walsh submatrix on $m$ rows and $s$ columns has squared Frobenius norm $ms/N$ and operator norm at most one. Its rank is at least $ms/N$. Apply this to each connected part of the Walsh decomposition minus a competing sum. With $s$ Walsh terms and $r$ competing terms, the sum of factor dimensions exceeds $2s$ and is at most $s+r+1$. Thus $r\ge s$. At equality in the deletion threshold two axes restricted to one index-two subgroup need only $N/2$ products.

For limits of decompositions, project one axis onto three coordinates and replace each projected vector by

$$
K(x_t)=\begin{pmatrix}0&r_t&-q_t\\-r_t&0&p_t\\ q_t&-p_t&0\end{pmatrix}.
$$

Each product contributes rank at most two. For $U_B$ the transpose of the omitted Walsh rows, full column rank of the following matrix and its C analogue, with all projected vectors nonzero, gives rank $2N$.

$$
D_B=[\operatorname{diag}(p)U_B\quad\operatorname{diag}(q)U_B\quad\operatorname{diag}(r)U_B].
$$

Factor $K(x_t)=u_tv_t^\top-v_tu_t^\top$ with $u_t,v_t$ spanning the plane perpendicular to $x_t$. Tensor each retained Walsh column on B with each of these two vectors. A dependency among the resulting $2N$ columns gives a vector perpendicular to $x_t$ at each frequency. Each of the three coordinate sequences lies in the kernel of the retained Walsh rows, the column space of $U_B$. Orthogonality gives precisely the system with matrix $D_B$ on the three coefficient vectors. Full column rank forces them all to vanish. Repeat for C. The flattening factors as a full-column-rank matrix times a full-row-rank matrix and has rank $2N$. The bound persists for border rank because the rank upper bound on a sum is closed under limits.

### Choosing the projection

Suppose $a+3b\le N$. On a column set $S$ the norm estimate gives ranks at least $a|S|/N$ and $b|S|/N$ for the omitted rows on A and B. Choose one column basis for A and three for B, all disjoint. By [matroid union, Theorem 16](https://kostochk.web.illinois.edu/math583/matroids3.pdf#page=8) the union rank is at least

$$
\min_S \bigl(N-|S|+(a+3b)|S|/N\bigr)=a+3b.
$$

Assign $(p_t,q_t,r_t)$ the three unit vectors on the three bases for B respectively, and zero elsewhere. Adjust only the basis for A to make each sequence orthogonal to the omitted A rows. The selected rows of $D_B$ give an invertible block diagonal minor. Repeat independently for C. Each selected determinant is a nonzero polynomial on the same parameter space, as is each $p_t$ when A is nonempty. Their product is nonzero. Over an infinite field one choice satisfies every condition.

### Five omissions at length 16

Five holes of affine dimension four form an affine basis with representative 0,1,2,4,8. In dimension three the three remaining points in the eight-point space are affinely independent, giving representative 0,1,2,3,4. Lower dimensions cannot hold five points. Apply the same linear transformation on all axes and translate both inputs by the same vector to preserve XOR. All masks on the other axes are tested. Fewer omissions follow by restricting further. For each type one projection works for every one of 4,368 masks on either other axis. At length 8 there are 28 masks. `python3 -E -B -S check.py` verifies 8,764 ranks modulo 1,000,003. Nonzero minors lift to integers.

[Dense.lean](../../lean/Proofs/Dense.lean) covers the Walsh upper bound and conditional dimension, skew factorization and rank implications. Splitting, norm estimates, matroid union, the application of one-sided inverses, limits, orbit reduction and finite tests remain outside the complete formal chain. Compare [Blomenhofer–Lovitz, Theorem 4.4](https://arxiv.org/pdf/2608.21562#page=13) on Kruskal rank. Hole counts alone need not imply independence for every short column set. Priority is open.
