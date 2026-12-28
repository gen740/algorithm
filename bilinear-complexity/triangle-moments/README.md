# Four triangle moments require exactly seven bilinear products

[Subject index](../README.md) · [Exact checker](check.py)

Let $F(u)=\sum_{i=0}^4 f_i u^i$ and $G(v)=\sum_{j=0}^3 g_j v^j$.
Compute all four outputs, $0\le r\le3$, of either map

$$
S_r=\int_0^1\int_0^{1-v} F(u)G(v)(1-u-v)^r\,du\,dv,\qquad
D_r=\int_0^1\int_0^v F(u)G(v)(v-u)^r\,du\,dv.
$$

**Claim.** Each map has bilinear rank seven over both the rationals and the reals.
Count products of a linear form in $f$ with a linear form in $g$, with free
linear pre- and post-processing. The proof below allows arbitrary real forms.
It gives no timing, border rank or unrestricted arithmetic circuit lower bound.

Substitution gives $D(F,G)=S(F,G(1-v))$, an invertible change.
Two applications of [Euler's beta integral](https://dlmf.nist.gov/5.12.E1)
give $S_{ijr}=i!j!r!/(i+j+r+2)!$. Removing invertible diagonal scalings
leaves the rectangular Hankel tensor $H_{ijr}=1/(i+j+r+2)!$.

## Construction

Interpolate the product of two cubics at the seven integers from $-3$ to $3$.
Specifically, let $L_t$ be the Lagrange polynomial for node $t$ and set

$$
p_t=\left(\sum_{i,k} f_i\, i!\,[x^k]L_t(x)/(i+k+2)!\right)
     \left(\sum_j g_j\, j!\, t^j\right),\qquad
S_r=r!\sum_t t^r p_t .
$$

Indeed $\sum_t t^{j+r}L_t(x)=x^{j+r}$ since $j+r\le6$.
For $F=G=1$, the outputs are $1/2,1/6,1/12,1/20$.

## Why six arbitrary real products cannot work

Let $W$ be the span of the five $4\times4$ slices indexed by $i$.
It has dimension five. In the first row and then the last column of each
slice read the seven entries $h_k=1/(i+k+2)!$, $0\le k\le6$.
The first five coordinates are independent since multiplying each row
by $(i+6)!$ gives evaluations at five distinct integers of monic polynomials
of degrees $4,3,2,1,0$. The slice at $i=0$ is itself invertible by the
same argument in size four, scaling row $j$ by $(j+5)!$.

**No rank-one matrix lies in $W$.** A nonzero rank-one Hankel matrix
is proportional to $v(t)v(t)^T$ with $v(t)=(1,t,t^2,t^3)^T$, or to
$e_3e_3^T$ at infinity (zero-based indices). Indeed symmetry makes the
factors proportional and the adjacent minors enforce geometric progression,
with only the last coordinate possible if the first vanishes.
Two annihilators of the seven coordinates of every slice are

$$
(1,-35,560,-5040,25200,-55440,0),\quad
(0,1,-40,720,-7200,39600,-95040).
$$

Their polynomials in ascending order have no common finite root.
Both retain degree modulo 13 and Euclidean division there ends in the
nonzero constant 4. The second excludes infinity. These finite identities
are checked in the script.

**Rigidity of a six-term cover.** If six rank-one matrices span a space
$U$ containing $W$, they must be independent by the preceding paragraph.
Apply the linear displacement
$\Delta(M)_{jk}=M_{j+1,k}-M_{j,k+1}$ for $0\le j,k<3$.
Its kernel consists of Hankel matrices. Since it kills $W$, its image
on $U$ has dimension at most one. If nonzero, its kernel in $U$ is
exactly $W$, so every term has nonzero displacement proportional to
one fixed matrix $C$. Write $x_-,x_+$ for the first and last three
coordinates of $x$. Then

$$
\Delta(xy^T)=x_+y_-^T-x_-y_+^T .
$$

* If $C$ has rank two, every $x_-$ belongs to the same two-dimensional
  column space of $C$. Thus all $x$ lie in one hyperplane, impossible
  since $W$ contains an invertible matrix.
* If $C$ has rank one, either $x_-,x_+$ are dependent or $y_-,y_+$
  are dependent (otherwise the displayed product has rank two).
  In the first case both triples lie on the fixed column line of $C$.
  This determines $x$ up to scale, since overlapping proportional triples
  give $v(t)$ or the endpoint at infinity. In the second case the row
  line likewise fixes $y$ up to scale. Every sum of terms therefore
  has rank at most two, again impossible.

Hence all six matrices must be Hankel.

**Real nodes are impossible.** Choose a degree-six homogeneous polynomial
vanishing at their six real projective nodes by multiplying real linear
factors. Write $q(t)=\sum_{k=0}^6 q_k t^k$ in the finite chart, so an
infinite node gives $q_6=0$. Pairing with each slice gives

$$
\sum_{k=0}^6 q_k/(i+k+2)!=0,\qquad 0\le i\le4.
$$

With $\partial=d/dx$, set $P(x)=\sum_k q_k\partial^{6-k}(x^{12}/12!)$.
The five equations say $P^{(4-i)}(1)=0$. Yet the reversed polynomial
$z^6q(1/z)$ splits into real linear factors and a nonzero scalar.
Applying these differential factors successively to $x^{12}$ leaves a
nonzero real-rooted polynomial whose multiple roots can occur only at zero.
Indeed for a real-rooted polynomial $p$, away from its roots,
$p'/p=\sum_a m_a/(x-a)$ is strictly decreasing on each interval.
Thus the new roots of $(\partial-c)p$ are simple, one in every interior
gap and one in an exterior interval if $c\ne0$, exhausting the degree
after inherited multiplicities drop by one. This contradicts the
multiple root at 1 and completes the lower bound.

## Scope and provenance

A search improved two 12-product incumbents to seven.
The interpolation formula here is an independent reconstruction.
The displacement and real-root argument was derived in follow-up analysis.
Run python3 -B check.py in this directory to verify 160 rational coefficients
and the two annihilators. The general lower-bound argument is a written
proof pending independent review.

Interpolation, the beta integral and apolarity are classical. For related
rank results see [Nie and Ye](https://arxiv.org/abs/1706.03631) and
[Rank Additivity and Comon's Conjecture for Real Hankel Tensors](https://arxiv.org/abs/2611.13823).
The equal-mode results do not immediately settle this rectangular
$5\times4\times4$ instance. Priority for this special case is unverified.
