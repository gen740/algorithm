# A one-dimensional extension with an unbounded saving

[Subject index](../README.md) · [Exact checks](check.py) · [Literature](#comparison-and-provenance)

Over $\mathbb Q$ write a bilinear map as a tensor $T=\sum_j a_j\otimes b_j\otimes c_j$.
For a matrix space $L$ let $r_L(T)$ be the least number of terms when
each $a_j b_j^T$ belongs to $L$. All output columns $c_j$ are free.
Equivalently, cover the output slices by the span of rank-one matrices from $L$.
Write $R(T)$ for the unrestricted ordinary rank.

**Theorem.** For every $b\ge1$ there is a tensor with three dimensions
$3b+1$ and a $7b$-dimensional space $L$ spanned by an initial program's
input products. For a rank-one matrix $H$ outside $L$,

$$
 r_L(T)=7b,\qquad r_{L+\langle H\rangle}(T)=R(T)=4b+\delta .
$$

Here $\delta=1$ is possible for all $b$ and $\delta=0$ for every $b\ge2$.
Thus the absolute saving is unbounded. For example $b=4$ allows **28 to 16**.
The old space need not admit even one saving. Simply appending $H$ to the
old list of allowed atoms saves nothing, since the target lies in $L$.
The extension lets us use *all* rank-one points of the larger space.

## Family

Share a coordinate $h$ among $b$ triples $(x_i,y_i,z_i)$ of otherwise
distinct coordinates. Brackets denote a sum over distinct ordered permutations,
and cubes are tensor cubes. Suppress the block index inside the sum. Choose
nonzero rational $w_i,q_i$ with $q_i^2\ne1$ and $s=\sum w_i\ne0$. Set

$$
 T=\sum_i w_i\left(h^3+[hxx]+[hyy]+[hzz]+q_i^{-1}[xyz]\right),
 \quad c=\sum_i w_i(1-q_i^2),\qquad \delta=\mathbf1_{c\ne0}.
$$

Choose $(w_i,q_i)=(1,2)$ everywhere for $\delta=1$.
For $\delta=0$ replace just the last pair by $(4(b-1),1/2)$.

## Before the extension

Let $v_e=h+e_1 x+e_2 y+e_3 z$ for signs $e\in\{-1,1\}^3$,
$\chi_e=e_1e_2e_3$. Let $L$ be spanned over all blocks by $P_e=v_e v_e^T$.
The block tensor is $\sum_e w(1+\chi_e/q)v_e^3/8$ by sign averaging.
The entries of $P_e$ run through the seven sign characters of degree at most
two. They are independent as functions, so the sole matrix relation up to
scale is $\sum_e\chi_e P_e=0$. It eliminates any one product by changing
the output vectors.

Within each block the span is the space of symmetric matrices with all
four diagonal entries equal. The block spaces sum directly, since their
private diagonals determine their contributions to the shared diagonal.
In particular $H=hh^T$ is outside. A rank-one matrix in $L$ is symmetric
and hence proportional to $u u^T$. Products between private coordinates
of different blocks vanish, so $u$ uses at most one block besides $h$.
Equal diagonal entries there force precisely the sign lines above.
This argument does not assume symmetric algorithms.

By directness one must represent each block separately. On its eight
lines all representations have output vectors
$w(1+\chi_e/q)v_e/8+\chi_e a$ for a common vector $a$. Two such vectors
cannot vanish simultaneously, since the two original vectors are nonzero
and nonparallel. Exactly seven per block are necessary and sufficient.

## After the extension

In each block put $u_{rt}=q h+r x+t y+rt z$ for $r,t=\pm1$. Then

$$
 T=\sum_i\frac{w_i}{4q_i}\sum_{r,t=\pm1}u_{rt}^3 + c h^3 .
$$

Indeed, only the constant sign character survives the average. Each block
gives $w q^2$ at $hhh$, $w$ for each repeated private letter paired with $h$,
and $w/q$ on each ordering of $xyz$. Subtracting $(q^2-1)H$
from $u_{rt}u_{rt}^T$ gives equal diagonals within the block.
This accounts for every input product, including the final correction.

## Why no unrestricted algorithm does better

Use the $h$ slice $A$ and the sums $X,Z$ of the $x_i,z_i$ slices.
Then $A=\operatorname{diag}(s,w_1,w_1,w_1,\ldots)$ is invertible.
A product contributes a skew $3\times3$ matrix tensored with a rank-one
matrix to

$$
 K=\begin{pmatrix}0&A&X\\-A&0&Z\\-X&-Z&0\end{pmatrix},
$$

so contributes rank at most two. Eliminating the upper left two block
rows and columns leaves, up to sign, $XA^{-1}Z-ZA^{-1}X$.
The $h,y_i$ contributions cancel. The $x_i,z_j$ block is
$C=ww^T/s-\operatorname{diag}(w_i/q_i^2)$, accompanied by its negative
transpose and zeros elsewhere. A null vector satisfies
$v_i=q_i^2(w^Tv)/s$. The nullity is one precisely when
$\sum_i w_iq_i^2=s$, otherwise zero. Thus
$\operatorname{rank} K/2=3b+1+\operatorname{rank}C=4b+\delta$.

## Same tensor, another initial span

The same $7b$ starting cost can lead to a different restricted optimum
$6b+1$. In each block take the four cubes of $h+r x+(t/q)y+rt z$
with coefficient $w/4$ for $r,t=\pm1$, then $m[hyy]$ for
$m=w(1-q^{-2})\ne0$. Expansion gives the original block. Call the
input matrix space $L'$. It includes the three separate positions
$hy^T,yh^T,yy^T$ in each block. We claim

$$
 r_{L'}(T)=6b+1,\qquad r_{L'+\langle H\rangle}(T)=4b+\delta.
$$

To classify rank-one points multiply each $y$ coordinate by its $q$ on
the two input axes. The four resulting sign squares span blocks

$$
 \begin{pmatrix}
 a&d&e&f\\d&a&f&e\\e&f&a&d\\f&e&d&a
 \end{pmatrix}
$$

in order $h,x,y,z$, with the three sparse positions free to change.
Contributions at $hh$ add across blocks. The seven parameters per
block are independent, as $a,d,e,f$ can be read from private entries.
In particular $H$ lies outside $L'$.

For a rank-one matrix the $x,z$ minor gives $e^2=a^2$. If every $a$
vanishes, the shared diagonal is zero, and the $h,x$ and $h,z$ minors
also force $d=f=0$. Only sparse positions remain. Otherwise the nonzero
$x$ diagonal in an active block and vanishing cross entries confine both
factors to that block and $h$. Now $d^2=f^2=a^2$ and $e=df/a$.
The row and column through $x$ determine all entries, including those
at the three free positions. This is one of the original four dense
directions after undoing the scaling.

All $4b$ dense matrices are independent modulo the sparse positions.
Their output coefficients are forced by the given expansion. It remains
to span the slices of $\sum_i m_i[h y_i y_i]$ with sparse products.
Project these products onto the common row and common column, omitting
the diagonal. A sparse product has zero $hh$ entry, so its projection
is confined to just one side. But each side must cover $b$ independent
directions, read from the $y_i$ slices. The projected span therefore
has dimension at least $2b$. The $h$ slice is nonzero in the kernel,
so at least $2b+1$ sparse products are necessary. They suffice by the
following identity, in which all products are ordered:

$$
 \sum_i m_i\big((h+y_i)\otimes y_i\otimes(h+y_i)
       +y_i\otimes(h-y_i)\otimes y_i\big)
       -h\otimes\Big(\sum_i m_i y_i\Big)\otimes h .
$$

Finally, the new squares from the extension above, after subtracting
$(q^2-1)H$ and scaling the $y$ coordinates, have
$(a,d,e,f)=(1,qr,t,qrt)$ away from the free positions.
Thus the same one-dimensional extension again attains the unrestricted
lower bound. The sparse part resembles the small Coppersmith–Winograd
tensor. The count $2b+1$ here is for the prescribed sparse matrix
space, with no claim of a new unrestricted rank for that part.

## Comparison and provenance

- [Buczyński and Landsberg](https://arxiv.org/abs/0909.4262) develop subspace rank. [Johnston, Lovitz and Vijayaraghavan](https://arxiv.org/abs/2212.03851) study finding points in linear sections. [Nakatsukasa, Soma and Uschmajew](https://arxiv.org/abs/1503.08601) seek a low-rank basis for a given space. Our objective covers a fixed smaller target inside two different ambient spaces.
- [Kauers and Moosbauer](https://arxiv.org/abs/2212.01175) search over multiplication schemes. The [Plus operation, Definition 4.1](https://arxiv.org/pdf/2312.16960#page=3) temporarily increases the length. A length increase of one and a one-dimensional extension of the allowed span are different conditions. No path length in a flip graph is asserted.
- The commutator bound is classical, see [Landsberg and Manivel](https://arxiv.org/abs/math/0601097). The claim under review is the simultaneous exact price comparison for this explicit family. We found no matching result in the above work. Priority remains open.

A development search on an earlier sign program motivated the example.
Codex designed the family and proof. The search recovered the saving on
small instances without block labels. No claim about autonomous theorem
discovery, average running time or real-world performance is intended.

Run `python3 -EBS bilinear-complexity/one-direction/check.py` at the repository root.
The standalone checker constructs the tensor from the definition, checks
all six-line subsets per block, both span dimensions, the full ordered
expansion and the skew matrix rank for ten cases through $b=5$.
The checker also expands the second initial program and its $6b+1$ construction and verifies membership in the corresponding spaces.
The general proofs are written mathematics.
