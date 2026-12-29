# Ordinary rank of four outputs for eight integral rules in two formats

[Subject index](../README.md) · [Verifier](check.py) · [Curve coefficients](curves.json)

**Classification.** Each map takes two independent coefficient vectors for
$F,G$ and returns four numbers indexed by $k=0,1,2,3$. In format S the
exponents are $(0,1,3,4)$ and $(0,1,2)$. In format D they are $0$ through
$4$ and $0$ through $3$. Entries in each rank column are in the order
$\mathbb Q,\mathbb R,\mathbb C$. Count products of arbitrary linear forms
on opposite inputs with free linear operations. The integrals define rational
coefficients, even when evaluated on complex inputs by linear extension.

| Rule | Output $k$ | S | D |
|---|---|---|---|
| Moments | $\int_{-1}^1 t^kFG\,dt$ | 6,5,5 | 7,6,6 |
| Relaxation | $\int_0^1 t^k(F'+F)(G-G')\,dt$ | 6,5,5 | 7,6,6 |
| Transport | $F(1)G(1)-\int_0^1(t^k)'FG\,dt$ | 6,5,5 | 7,6,6 |
| Iterated | $\int_{0\le u\le v\le1}(v-u)^kF(u)G(v)\,du\,dv$ | 6,6,5 | 7,7,6 |
| Simplex | $\int_{u,v\ge0,\ u+v\le1}(1-u-v)^kF(u)G(v)\,du\,dv$ | 6,6,5 | 7,7,6 |
| Laplace | $\int_0^\infty t^k e^{-t}FG\,dt$ | 6,5,5 | 7,6,6 |
| Normal | $\mathbb E[T^kF(T)G(T)]$ for a standard normal $T$ | 6,5,5 | 7,6,6 |
| Cosine | $\mathbb E[\cos(kT)F(\cos T)G(\cos T)]$ for uniform $T$ on a period | 6,5,5 | 7,6,6 |

The iterated rule equals the simplex rule with $G(v)$ replaced by $G(1-v)$.
This involution preserves the input space in both formats. We prove one
classification, without counting 16 independent discoveries. In particular,
[the earlier triangle note](../triangle-moments/README.md) already proves
the two D triangle entries over the rationals and reals.

## Coefficients and orientation

Write $i,j$ for exponents of $F,G$ and $n=i+j+k$. In table order the
coefficients are

1. $(1+(-1)^n)/(n+1)$,
2. $1/(n+1)+(i-j)/n-ij/(n-1)$, omitting zero numerators,
3. $1-k/n$, taking $k/n=0$ at $k=0$,
4. $i!k!/((i+k+1)!(n+2))$,
5. $i!j!k!/(n+2)!$,
6. $n!$,
7. $n!/(2^{n/2}(n/2)!)$ for even $n$, zero otherwise,
8. $2^{-i-j}\binom{i+j}{n/2}$ for even $n$, zero otherwise.

These follow by monomial integration, the beta integral, integration by
parts and expansion of cosine into two exponentials. Use zero for binomial
coefficients out of range. Skip the iterated rule by reflection.

The matrix space $S$ spanned by the following $m$ slices has dimension
$m=4$ or $5$. The reuse of the letter S for a format is confined to labels.
For D, fix $i$, with row $j$ and column $k$. For S transport and cosine,
fix $k$, with row $i$ and column $j$. For other S rules fix $i$, with row
$k$ and column $j$. All matrices in the data are flattened row by row.
A decomposition with $r$ products is equivalent to covering $S$ by the
span of $r$ rank-one matrices. This remains true after permuting the
axes, since ordinary rank is invariant under that permutation.

## A necessary space at the lower bound

Except in S transport, write $M(x)$ for the vector of all two-row,
two-column minors, and $P(x,y)=M(x+y)-M(x)-M(y)$. For the slice basis
$s_i$, the vectors $P(s_i,s_j)$ with $i\le j$ are independent by exact
elimination. Write $U$ for their span. Thus $S$ has no nonzero point
with $M=0$ and we need at least $m+1$ products.

At equality their matrices are independent and can be rescaled to
$v+t_i$ with $t_i\in S$, since their span $W$ has dimension one more
than $S$ and none belong to $S$. Differences $t_i-t_j$ span $S$.
Subtracting the equations $M(v+t_i)=M(v+t_j)=0$ gives
$P(v,t_i-t_j)\in U$. This forces

$$
 W\subseteq E=\{x:P(x,s_i)\in U\text{ for all }i\}.
$$

The verifier computes $E$ from scratch by pairing with the annihilator
of $U$. In each case $\dim E=m+2$.

For S transport use the three matrices $A,B,C$ indexed by $j$ with
rows $i$ and columns $k$. The following matrix has rank ten.

$$
 K=\begin{pmatrix}0&A&B\\-A&0&C\\-B&-C&0\end{pmatrix}.
$$

A contribution $x\otimes y\otimes z$ gives $L(y)\otimes xz^T$, where
$L$ is the same skew array with entries $y_0,y_1,y_2$. This costs at
most two in matrix rank, so at least five terms are necessary. At five
the column spaces sum directly to the image of $K$. Therefore each
column of $L(y)\otimes x$ lies in that image. Testing against the left
kernel gives linear conditions on $xy^T$ leaving a six-dimensional
space $E$ containing $W$.

## From arbitrary products to a binary form

For each remaining rule the data give matrices $C_0,\ldots,C_d$
spanning a space $H$ with dimension $d+1$. Here $d=m+1$ and $H=E$,
except in D transport where $d=5$ and $H$ is a hyperplane of $E$.
Put

$$
 V(s,t)=\sum_{\ell=0}^d C_\ell s^{d-\ell}t^\ell.
$$

All its minors vanish at $(1,t)$ for $t=0,\ldots,2d$, hence identically.
Conversely, the minors in coordinates of $H$ span $d(d-1)/2$ independent
quadratics by elimination. This is exactly the kernel dimension on
substituting $a_\ell=s^{d-\ell}t^\ell$ into quadratics, since all $2d+1$
monomials occur. All the relations $a_0a_{j+1}=a_1a_j$ and
$a_j^2=a_{j-1}a_{j+1}$ therefore hold at every rank-one point of $H$.
This gives a geometric progression if $a_0\ne0$ and only the last point
otherwise. It also gives a rational parameter for every rational point.

For D transport, $H$ consists of the matrices in $E$ with first column
zero. Let $p,g$ have every row equal to $(1,0,-1,-2)$ and $(0,1,2,3)$
respectively. We verify $E=H+\langle p\rangle$ and $g\in H$.
A product in $E$ outside $H$ has a constant nonzero first column, so
all rows coincide. Subtracting the first row from the others has rank
five on $E$, leaving exactly the plane spanned by $p,g$. At equality
one or two of the six products lie outside $H$ because $S$ has nonzero
first columns. If two, they span that plane, so $g$ together with the
other four products spans $W\cap H$. If one, the five remaining products
already do so. In either case $\dim(S\cap H)=4$ since all five original
first columns are the same nonzero vector.

Thus in every case $W\cap H$ would be a hyperplane of $H$ spanned by
$d$ distinct curve points, containing $S\cap H$ of dimension $d-1$.
Its annihilating form must be in the two-dimensional nullspace of the
required rows in curve coordinates. This pencil must have a member with
$d$ distinct projective roots in the field. For $H=E$ the converse also
holds by Vandermonde independence. For a rational upper bound in all
cases, take $V(1,t)$ at the $d+1$ integers $0,\ldots,d$, adding $p$
in D transport. The verifier solves for and reconstructs every slice.

## Tests on the pencil

* Clear denominators separately on a basis $A,B$ and divide out contents.
  For each prime below, all $p+1$ combinations in the projective line
  reduce to nonzero forms, none completely split even allowing repeated
  roots. The verifier strips factors at infinity and every affine root
  with multiplicity. A splitting over the rationals would survive reduction
  after choosing coprime pencil parameters and primitive integral linear
  factors by Gauss's lemma. This rules out $m+1$ rational products.

| Format | Moments | Relaxation | Transport | Simplex | Laplace | Normal | Cosine |
|---|---:|---:|---:|---:|---:|---:|---:|
| S | 11 | 11 | 17 | 3 | 7 | 7 | 7 |
| D | 11 | 11 | 11 | 11 | 7 | 7 | 3 |

* For $H=E$, kill the last coefficient in the pencil. The resulting
  polynomial has degree $d-1$ on $(1,t)$, with one simple root at
  infinity. Its Sturm chain ends in a nonzero constant. Thus all roots
  are distinct over the complex numbers. The variation difference at
  the two infinities is $d-1$ except on the simplex maps.
* On the two simplex pencils exclude **all** real splittings. Use the
  sum of the discriminants of two quadratic derivatives. For S take
  $\partial_t^2(\partial_s+c\partial_t)$ for $c=3,7$. For D take
  $(\partial_s+c\partial_t)^4$ for $c=-1,17$. On $xA+yB$ this sum
  $ax^2+bxy+cy^2$ satisfies $a<0$ and $4ac>b^2$ by direct arithmetic.
  A product of real linear forms stays real split or becomes zero under
  any real directional derivative, by choosing coordinates and applying
  Rolle's theorem including repeated roots. Its two discriminants could
  not have negative sum.
* In D transport take the endpoint product and five more products at the
  roots of $1-30t+210t^2-560t^3+630t^4-252t^5$. This polynomial has five
  distinct real roots and integrates to zero against $1,t,\ldots,t^4$
  on $[0,1]$. Divide each integrand of degree at most nine by it.
  Only the remainder of degree at most four matters, and its five values
  are obtained from the same five products by multiplying by known
  derivative values. Interpolation gives the three integrals.

## Comparison and provenance

- [Gaussian quadrature](https://dlmf.nist.gov/3.5#v) explains many of the real constructions. In D relaxation the derivative changes are invertible on the dense inputs. Cosine outputs use a Chebyshev basis. We do not claim these changes or the real quadrature upper bounds.
- [Sawa and Uchida](https://arxiv.org/abs/1802.00605) and [Matsumura](https://arxiv.org/abs/2205.00464) study arithmetic obstructions to quadrature. A restriction to evaluation nodes alone would leave open the possibility of cheaper unrelated forms. The necessity argument above is important here.
- [Nie and Ye](https://arxiv.org/abs/1706.03631) treat Hankel tensor ranks, including generic results. See also [real Hankel tensors](https://arxiv.org/abs/2611.13823) and [simultaneous binary forms](https://arxiv.org/abs/2611.32267). Several of our inputs are rectangular or omit a power. A theorem for equal dimensions or a prescribed binary decomposition requires a further reduction to apply. The [Koszul flattening method](https://arxiv.org/pdf/1501.00090#page=12) and the rational normal curve equations are established tools.
- The scope of the candidate contribution is the table for arbitrary bilinear algorithms, with the previously proved entries identified above. We found no matching classification in the sources checked. Equivalent formulations may exist. No priority, running time or border rank claim is made.

Development search supplied the curve data. The restrictions and proof
were composed with human and LLM assistance. No trained policy is needed
to reproduce the ranks. Run `python3 -EBS bilinear-complexity/moment-ranks/check.py`
from the repository root. The verifier regenerates all 1,024 ordered
coefficients, checks the two reflections and performs the finite steps
of the proof by rational arithmetic. It does not rely on saved lower
bounds or an external solver. The general deductions above are written
mathematics.
