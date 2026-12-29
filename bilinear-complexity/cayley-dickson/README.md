# Two levels of Cayley–Dickson multiplication at once

[Study index](../../README.md) · [Fixed sizes](finite.py) · [Uniform generator](tower.py) · [Structure recovery](recovery.md) · [Verifier](coefficients.py)

Let $N=2^n$. Start from the reals with identity conjugation and double in the order

$$ (a,b)(c,d)=(ac-\bar d b,\;da+b\bar c),\qquad \overline{(a,b)}=(\bar a,-b). $$

We count products of two input-dependent linear forms. Coefficients are rational. The counts exclude additions, scaling and the cost of finding the forms. They give upper bounds over the rationals and reals. No timing, stability, minimum or priority claim is made for the full maps.

| N | Lemley comparison | Repeated doubling from 24 | Uniform construction | Fixed-size construction | Common denominator of fixed-size output |
|---:|---:|---:|---:|---:|---:|
| 16 | 160 | 96 | 112 | **86** | 2,400 |
| 32 | 454 | 384 | 318 | **237** | 16,761,600 |
| 64 | 1,186 | 1,536 | 790 | **705** | 33,523,200 |
| 128 | 2,938 | 6,144 | 1,974 | **1,803** | 67,046,400 |

The uniform comparison is $(36n-69)2^{n-3}+10$, given for the algebra itself in the [discussion on p. 11](https://arxiv.org/pdf/2611.39853#page=11) citing [Lemley, Theorem A.5](https://arxiv.org/abs/2609.11588v5). The loop algebra in the first paper also has a separate term of $N$ products. Quasilinear multiplication was already known. Our uniform schedule has the same asymptotic order in bilinear products, with leading coefficient $45/16$ versus $36/8$ for that comparison. This 37.5% difference concerns only the leading term of those two bounds. Other algorithms or newer bounds may improve the comparison.

## How the fixed sizes work

Write $T(x,y,z)=\operatorname{Re}((xy)z)$. Conjugating the third vector of each term converts a decomposition of $T$ to an ordinary multiplication algorithm. The third column in a saved schedule already includes that change.

* [Sixteen components](sedenion.py). Project each imaginary pair to its first component, sum and difference, with weights $2,-1/2,-1/2$. The scalar maps depend on the port and appear in `projected`. In the first octonion subcall use $(ux)(yu)=(u(xy))u$ with $u=1+e_4$ in the indicated octonion basis. This kills two terms after projection. The corrections in `defect` use two terms per imaginary component and two scalar terms. The count is $22+24+24+14+2=86$. The octonion identity is used only in the inner calculation.
* [Two more levels](finite.py). For each imaginary index of an $m$-component child, group the four entries as $x,y,z,w$. Set $p=x-w$, $q=y+z$, $r=x+w$, $s=y-z$. The six projections are $p,p+q,p-q,r,r+s,r-s$, with weights $1,-1/4,-1/4$ twice. On the scalar indices, use three different lists of maps, one per port. For terms with just one scalar port, reuse the six product directions and fit four more per port and imaginary index. For the scalar-only remainder, the eight quaternion terms and six subtracted projections initially cost fourteen products. Sharing row and column directions across slices reduces that to the nine terms in `REMAINDER`. This changes the 32-component count from 242 to 237.

The resulting upper bound is $6 B(m)+12(m-1)+9$ for these lifts. The 64-component construction starts from 86, the 128-component construction from 237. A search using exact linear recovery chose the corrections and shared directions. The projection family, use of the remainder, and recursion were designed by the researchers. The numerical maps are included, so running a search is unnecessary to reproduce the formulas.

## One schedule for every level

Let $\Omega_n$ be the restriction of $T$ to three imaginary arguments. In exterior notation each wedge of three linear forms denotes their alternating determinant on the three arguments. One doubling splits the imaginary arguments into two imaginary halves $x,y$ and the scalar $b$ of the second half. Expanding the product above gives the average of the two pullbacks of $\Omega_{n-1}$ under $x\pm i y$, plus $\sum_j b\wedge x_j\wedge y_j$. The average retains exactly the terms with zero or two second halves, with opposite signs.

Apply this twice over $\mathbb Q(i)$. The four children use $x+i\tau y+i\sigma z-\sigma\tau w$ with independent signs $\sigma,\tau$ and weight $1/4$. Write $a,b,c$ for the three other scalar coordinates. The remaining terms are $-a\wedge b\wedge c$ plus, at each imaginary index, $a\wedge M_1+b\wedge M_2+c\wedge M_3$, where

$$M_1=x\wedge y-z\wedge w,\qquad M_2=x\wedge z+y\wedge w,\qquad M_3=-x\wedge w+y\wedge z.$$

Three decomposable two-forms suffice:

$$M_1\pm iM_2=(x\mp iw)\wedge(y\pm iz),\qquad M_1+iM_3=(x-iz)\wedge(y-iw).$$

Wedge them on the left with $(a+ic\mp ib)/2$ and $-ic$, respectively, and sum. Each determinant takes five products by the explicit `DET2` identity in [tower.py](tower.py). Thus the complex product count inside the recursion is

$$C_1=0,\quad C_2=5,\quad C_n=4C_{n-2}+15(2^{n-2}-1)+5\quad(n\ge3).$$

At the real root only one conjugate child is needed. A real part of a complex triple product costs three real bilinear products. The remaining terms form $m-1$ quaternion triples with the same two scalar coordinates, where $m=2^{n-1}$. In each eight-term quaternion formula keep seven terms and combine the repeated scalar terms. The scalar plane was counted $m-1$ times. Subtract $m-2$ copies using the identity for its trilinear form
$2a^{\otimes3}-((a+b)^{\otimes3}+(a-b)^{\otimes3})/2$.
This leaves three common terms, as implemented in `root`. Substitution gives, for $n\ge3$,

$$ B(2^n) \le 3C_{n-1}+7(2^{n-1}-1)+3
= (45n-e)2^n/16+6,\qquad e=74\text{ for even }n,\quad e=69\text{ for odd }n. $$

This is a derivation by expansion and induction. The full coefficient tests below cover only the indicated finite sizes.

## Reproduction

From this directory with Python 3.13+ and the standard library:

```sh
python3 -EBS check.py
python3 -EBS finite.py 5 /tmp/finite32.tsv
python3 -EBS coefficients.py 5 /tmp/finite32.tsv 237
python3 -EBS tower.py 5 /tmp/uniform32.tsv
python3 -EBS coefficients.py 5 /tmp/uniform32.tsv 318
```

The argument 5 means $2^5$ components. Each TSV row contains three vectors of integers and a positive divisor. Multiply the dot products with the first two vectors and accumulate this scalar times the third vector divided by the divisor. [check.py](check.py) constructs both schedules from 8 through 128 components and checks every coefficient against an independent doubling table. It also reverses one factor of the 237-term formula and requires rejection. The full check at 128 components touches 2,097,152 coefficients per schedule. Passing `5` to the checker stops at 32.

[oct24.tsv](oct24.tsv) records the mathematical coefficients of Bo Chen's [octonion entry](https://github.com/bochencs/opb-p7-tensor-rank-l4/blob/ac3d722cd420d3e909f460ceb7ae23178cfe00d7/submission/decomp.json) with output denominators cleared separately in each term. All 24 rows agree with that entry (Git blob `869b58cca2495a29a8bbef8c54a92767b159229e`). The data are credited to their author and excluded from the original-material license. See also the [public verification](https://github.com/OpenRSI-Foundation/physics-commons/issues/992) and [another 24-product construction](https://openrsi.foundation/openrsi-physics/discoveries/D16/). The eight-coordinate basis uses oriented triples 124, 235, 346, 457, 561, 672, 713. The signed change in `standard_basis` puts each eight-coordinate block into the recursive order before verification.
