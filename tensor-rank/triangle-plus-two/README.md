# A six-variable cubic with ordinary ranks nine, nine and eight

[Home](../../README.md) · [Exact verifier](check.py) · [Prior work](#comparison-and-provenance)

In coordinates $h,x,y,z,u,v$ let brackets sum the **distinct ordered**
permutations of a tensor product, and write $a^3$ for $a^{\otimes3}$. Set

$$
 T=h^3+[hxx]+[hyy]+[hzz]+[huu]+[hvv]+[xyz].
$$

**Theorem.** Its ordinary tensor rank over $\mathbb Q,\mathbb R,\mathbb C$
is $9,9,8$ respectively. In fact every eight-term decomposition over
$\mathbb C$ must devote four terms to the same four lines described below.
There is no symmetry assumption on the three factors. The corresponding
cubic is $h^3+3h(x^2+y^2+z^2+u^2+v^2)+6xyz$.

## Constructions

Averaging the four cubes of $h+sx+ty+stz$ over $s,t=\pm1$ leaves
$R=[huu]+[hvv]$ to be supplied. For $D(w)=(h+w)^3+(h-w)^3$ use

$$
 R=\tfrac12(D(u)+D(v))-2h^3=\tfrac12(D(u)-D(iv)),\qquad i^2=-1 .
$$

The two resulting costs are nine and eight. The two parts share $h$.
Adding their separate lower bounds without further evidence would leave
open the possibility of saving terms by mixing them.

## Necessary conditions on every pair at eight terms

For three linear functionals $a,b,c$ on the last axis let $A,B,C$ be
the corresponding matrix slices and put

$$
 K=\begin{pmatrix}0&A&B\\-A&0&C\\-B&-C&0\end{pmatrix}.
$$

For $p\otimes q\otimes r$ this becomes $L(r)\otimes pq^T$, where $L$
is the same skew array on $a(r),b(r),c(r)$. Its rank is at most two.
A single rank-16 probe proves the lower bound eight. At equality, all
eight column spaces must sum directly to the image of $K$. For each
term, each column of $L(r)\otimes p$ must therefore be orthogonal to
the left kernel. These are linear equations on $pr^T$.

Take $a$ to read $h$ alone. Each string in the next table sums the
indicated coordinates with coefficient one. Every probe has rank 16.
The last column is the dimension of the solution space inside all
$6\times6$ matrices after imposing all probes up to that row.

| $b$ | $c$ | Dimension |
|---|---|---:|
| xyu | xzv | 30 |
| xyu | xuv | 25 |
| xyu | yzv | 21 |
| xyu | yuv | 20 |
| xyu | zuv | 17 |
| xyv | xzu | 14 |
| xyv | xuv | 12 |
| xyv | yzu | 11 |
| xzu | xuv | 10 |

Rational elimination in [check.py](check.py) proves these finite assertions
and verifies ten independent solutions. Together they give exactly

$$
 \begin{pmatrix}
 a&b&c&d&e&f\\
 b&m&d&c&0&0\\
 c&d&m&b&0&0\\
 d&c&b&m&0&0\\
 e&0&0&0&g&j\\
 f&0&0&0&j&k
 \end{pmatrix}
$$

using fresh letters for the entries. All calculations persist over
the reals and complex numbers by extension of scalars. Since $T$ is
symmetric, swapping its first two axes gives these same constraints on
$qr^T$. Both matrices are symmetric, so $p,q,r$ are parallel. We may
now write scalar multiples of cubes, without taking any cube roots.

## The four forced terms

For a direction $(H,X,Y,Z,U,V)$ with at least one of $X,Y,Z$ nonzero
we obtain $X^2=Y^2=Z^2\ne0$, $U=V=0$ and
$HX=YZ,\ HY=XZ,\ HZ=XY$. These imply $H^2=X^2$. Normalizing $H=1$
leaves precisely the four lines in the construction. At $hxx,hhx,hhy,hhz$
the required values are $1,0,0,0$, and all other directions have zero
entries there. The four sign characters $1,s,t,st$ thus require total
weight $1/4$ on each line. This leaves at most four cubes in $h,u,v$
to give $R$. Its complex symmetric rank is at least four already by
the rank-eight lower bound for $T$ and the four-term first part.
Hence no sign line can occur twice in eight terms.

## Why four real cubes fail

Suppose at most four real cubes, with real scalar weights, give $R$.
Projection onto $u,v$ gives zero. Cubes of at most four different
projective lines in that plane are independent by the Vandermonde
determinant in a chart containing them. Every nonzero projected line
therefore occurs at least twice. The $h$ slice restricted to that plane
is the identity of rank two, so two independent lines must occur.
There are two terms on each and no pure $h$ term.

Scale the projections on each line to the same vector $w$. Cancellation
on the plane gives a pair
$\alpha((s h+w)^3-(t h+w)^3)$. In the identity slice its coefficient
of $ww^T$ is $\alpha(s-t)>0$ by congruence with the two independent
columns. The $hhu,hhv$ entries vanish, so independence also gives
$\alpha(s^2-t^2)=0$ separately on each line. Thus $t=-s$ and each
pair contributes $2\alpha s^3>0$ at $hhh$. The required entry is zero,
a contradiction. This also excludes a rational eight-term program.

## Comparison and provenance

- The remainder is the known *imaginary triangle*. Its diagonal polynomial is $3h(u^2+v^2)$, a real line and two conjugate lines. [Banchi, `6.4, Theorem 6.2](https://arxiv.org/pdf/1409.8447#page=13) gives real Waring rank five. In his coordinates take $h=x+y+z$ and diagonalize the positive quadratic on its complementary plane. See also [Carlini, Guo and Ventura, Remark 5.4](https://arxiv.org/pdf/1512.04905#page=9). The positivity argument is included for completeness.
- [Li's preprint](https://arxiv.org/abs/2610.14002) gives equality of the real ordinary and symmetric ranks for excess at most three. It would apply here, since the $h$ slice is the identity and the upper bound is nine. Equality of the two minima alone would not locate the four forced lines. The calculation above uses neither that theorem nor an additivity conjecture.
- [Koszul flattenings](https://arxiv.org/pdf/1501.00090#page=12) are standard. We checked the full form and its presentation as a diagonal cubic on four independent coordinates plus a linear combination of those coordinates times $u^2+v^2$. We found no earlier matching rank and forced-line statement for this coupled tensor. Priority is uncertain.

The rational construction predates the lower-bound analysis. The
equality test and interpretation were designed with human and LLM
assistance. This verifier uses a different set of projections from
the development search. Run `python3 -EBS tensor-rank/triangle-plus-two/check.py`
at the repository root. It checks the two constructions on all 216
ordered coefficients using integer arithmetic, and the projection
claims by rational elimination. The deductions about all decompositions
are written proofs. No claim concerns border rank or execution speed.
