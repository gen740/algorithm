# Exact minimum criterion for weighted truncated convolution

[Index](../README.md) · [18 cases](stress.tsv) · [Separation](../../lean/Proofs/Triangle.lean) · [Bounds](../../lean/Proofs/Interpolation.lean)

Permuting the same weights can change rank. At length four, weights 121 on degree two and 1331 on degree three permit seven products. Changing 121 to 112 breaks separability. [Lean](../../lean/Proofs/Stress.lean) tests the criterion. Ruling out every other seven-product plan also needs the [written lower bound](#length-four-lower-bound).

The experiment permuted each derivative's coefficient multiset. Two cases reused the seven-product plan. The remaining sixteen require eight by the follow-up argument below, pending independent review.

## Criterion

Over the rationals, reals or complex numbers take $n\ge1$ and nonzero weights.

$$
C_k=\sum_{i+j=k}w_{ij}a_i b_j,\qquad 0\le k<n.
$$

The following are equivalent for ordinary bilinear rank R.

1. $R=2n-1$.
2. $w_{ij}=x_i y_j z_{i+j}$ with nonzero factors.
3. For $i,j\ge1,i+j<n$, the ratios $r_{ij}=w_{ij}w_{i-1,j-1}/(w_{i-1,j}w_{i,j-1})$ depend only on $i+j$.
4. The complex border rank is n.

Compare adjacent ratios along each diagonal. Cancellation gives equality of the alternating triple products around a hexagon. There are $(n-2)(n-3)/2$ tests for $n\ge3$. A single change breaking separability gives exact rank $2n$ and border rank $n+1$ by a one-term correction. This covers every failure at length four. Multiple failures need not add independent penalties. Zero weights require another analysis.

## Separation and construction

Factorization implies the ratios. Conversely take $z_0=z_1=1$ and $z_k=r_{1,k-1}z_{k-1}^2/z_{k-2}$. Dividing by $z_{i+j}$ kills adjacent minors. Propagating the boundary gives $x_i y_j$. Length one is immediate. Interpolate ordinary products at $2n-1$ points and truncate.

## Propagating a lower bound

Reverse the output so that $i+j+k=n-1$. To remove the face $k=0$, eliminate a product involving $a_{n-1}$ by substitution. Only the top output's column at $b_0$ changes. Eliminate $b_{n-1}$ using the surviving $a_0$ pivot. Dropping the top output leaves length $n-1$ intact. Thus $R_n\ge R_{n-1}+2$, giving $2n-1$ from length one.

Each violation is the six permutations of $(0,1,2)$ translated by $(u,v,w)$ with sum $n-4$. Strip the corresponding faces on each axis. A length-four lower bound of eight gives $8+2(n-4)=2n$.

## Length-four lower bound

Normalize the first row and column and $w_{11}$ to one by scaling rows, columns and degrees. A violation is $w_{12}=A\ne B=w_{21}$. Assume seven products. Eliminate $a_3,b_3$ as above but keep the altered top output. The space V spanned by at most five rank-one matrices contains

$$
E_{00},\quad E_{01}+E_{10},\quad E_{02}+E_{11}+E_{20},\quad
A E_{12}+B E_{21}+H.
$$

H is supported on row or column zero. In the bottom-right 2×2 projection the last two images span a plane with determinant $-ABt^2$ for coefficient t of the fourth. Only one rank-one direction lies in this plane. A rank-one generated image therefore needs dimension at least three. The first two matrices lie in the kernel. Hence V has dimension five, image three and kernel exactly those two.

If every $M_{22}$ vanished, entries 11,12,21 would be independent coordinates on the image. Both $M_{02}$ and $M_{20}$ would equal $M_{11}$ plus fixed linear combinations of $M_{12},M_{21}$. For rank one either row two or column two vanishes. The former forces $M_{11}$ proportional to $M_{12}$ and $M_{21}=0$, the latter the opposite. Two lines cannot span the image.

Choose a fifth matrix G with $G_{22}=1,G_{11}=0$ by subtracting the third. If a rank-one M has $M_{22}=0$, the bottom determinant forces $t=0$. Then $M_{02}=M_{20}=M_{11}$ and one zero row or column forces $M_{11}=0$. The kernel has only the rank-one direction $E_{00}$.

Otherwise normalize $M=(x_0,x_1,1)^\top(y_0,y_1,1)$. For fixed constants and fourth coefficient t we get

$$
x_1=At+P,\quad y_1=Bt+Q,\quad
x_0=x_1y_1+ut+a,\quad y_0=x_1y_1+vt+b.
$$

Subtract positions 10 and 01 to obtain $x_1y_0-x_0y_1=ct+d$. The cubic coefficient is $AB(A-B)\ne0$. At most three t values occur, each fixing M. Including $E_{00}$ gives at most four directions in dimension five, a contradiction.

Eight suffice by taking four diagonal products and $(a_i+w_{ji}a_j)(b_i+w_{ij}b_j)$ at pairs 01,02,03,12, subtracting known diagonal terms.

## Border rank

In the separable case evaluate modulo $X^n=\varepsilon$ at n distinct complex roots and let $\varepsilon$ tend to zero. Independent outputs give the lower bound. Conversely normalize the boundaries so $e_0$ is a unit. If border rank is n, approximating unit slices remain invertible nearby. Right multiplication by their inverses gives commuting simultaneously diagonalizable left slices. Commutation survives the limit. The weighted shift $L_1$ is cyclic on $e_0$. Each commuting $L_i$ takes $e_0$ to $e_i$ and must be proportional to $L_1^i$. The power basis recovers ordinary truncated multiplication, forcing separation.

## Prior work and verification

[Gharahi and Lysikov](https://arxiv.org/abs/2211.00652) cover persistent tensors and uniform triangles. [Landsberg and Michałek](https://arxiv.org/abs/1504.03732) explain commutation, which alone cannot exclude ordinary rank $2n-1$. [Josefsson](https://hexagonmath.org/2612.04416v1) treats the exterior algebra of rank eight. Our failing product is nonassociative since the two bracketings of three copies of $e_1$ give $Be_3$ and $Ae_3$. A unital isotope $f(x)g(y)$ of a finite-dimensional associative unital algebra with new unit u has invertible $f(u),g(u)$ and product $xg(u)^{-1}f(u)^{-1}y$, which is associative. Priority of the hexagon characterization is open.

`python3 -E -B -S check.py` verifies ordered basis upper bounds for the eighteen tables from [stress.tsv](stress.tsv) and enumerates normalized sign examples of lengths 4–6. The accepted count records reuse only. A separate check at $A=1,B=2$ over three elements inspects 27 boundary corrections times 121 extensions to dimension five. The 169 projective rank-one matrices span at most four dimensions per case. In 27 cases seven directions span only three. These checks support the written proof without replacing it.
