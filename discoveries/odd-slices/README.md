# A candidate one-term improvement for odd cubic formats

For odd $n\ge5$ over $\mathbb C$ the following argument gives the uniform
ordinary CP rank bound $n(n+1)/2-1$ for format $n\times n\times n$.
It is a human proof proposal. It uses the pair-of-slices method of
[Atkinson–Stephens as presented by Sumi, Miyazaki and Sakata,
Theorem 3.4](https://arxiv.org/pdf/0806.4048#page=6).
The proposed change leaves one diagonal direction unused. The proof
requires an algebraically closed field of characteristic zero.
This is not a bound on generic rank alone.

## The omitted direction

Let $S$ be the span of the matrix slices. If in any mode a nonzero
linear functional annihilates the tensor, it fits in format
$(n-1)\times n\times n$. The cited Theorem 3.4(1) with $p=n$ applies
directly, giving $n-1+n(n-1)/2$. Hence assume every mode has full
dimension. In particular $\dim S=n$ and neither side has a common kernel.

Choose a nonzero $M\in S$ of rank at most $n-2$. This is possible since
the projective space of $S$ has dimension $n-1\ge4$ and matrices of
corank at least two form a projective variety of codimension four.
The dimension follows by writing a rank-$r$ matrix as the product of
full-rank factors of sizes $n\times r$ and $r\times n$ modulo the
$r^2$-dimensional change of basis. Nonemptiness follows by the
[projective intersection theorem](https://www.jmilne.org/math/CourseNotes/AG.pdf#page=156).

Take nonzero $u$ in the left kernel and $v$ in the right kernel of M.
We seek one of two situations.

* The functional $T\mapsto uTv$ on S is nonzero.
* For some column q and row p the two functionals $T\mapsto uTq$
  and $T\mapsto pTv$ are linearly independent on S, and $pMq\ne0$.

In the second case it suffices to find linearly independent functionals.
Independence and $pMq\ne0$ are two nonempty Zariski open conditions on
the affine space of (p,q), hence hold simultaneously.

Suppose neither situation occurs for any choice of u,v. For fixed u
the subspace of functionals $uTq$ as q varies is nonzero by the absence
of a common left kernel. Similarly that of $pTv$ is nonzero. Since no
two chosen one from each are independent, both subspaces equal the same
line. Fixing u and then fixing v shows that this line is independent
of both u and v. Its kernel in S is a hyperplane that annihilates the
entire right kernel of M and has image in the image of M. Those $n-1$
slices fit into $(n-2)\times(n-2)$ matrices. Pair them, reserving the
$n-2$ diagonal units shared across all pairs. A generic diagonal addition
to each slice makes each pencil regular with simple spectrum, by the same
lemma below using **all** diagonal positions and the constant top
coefficient. Restoring the one remaining slice costs at most n terms.
The total is at most $(n-2)(1+(n-1)/2)+n=n(n+1)/2-1$.

## Generic shifts for a pair

In either desired situation take row and column bases with last row u
and last column v that put M in rank-normal diagonal form. For the
second situation put q and p in position 1, scaling to $pMq=1$.
To see that this is possible, extend $Mq$ to a basis of the image of
M with all the new vectors in $\ker p$, lift this basis to columns,
complete with a basis of $\ker M$ ending at v, and take the dual rows
on the image of M with first row p. Complete those rows with a basis
of the left kernel ending at u.

Complete M to a generic basis of S and group the other slices in pairs A,B.
In case one require $uBv\ne0$ for each pair. In case two require
$uBq,pBv\ne0$ and that $u(A+tB)q$ and $p(A+tB)v$ are nonproportional
polynomials in t. The functionals vanish on M, hence the independence
in S descends to $S/\langle M\rangle$. These finitely many nonempty open
conditions can hold simultaneously with the basis condition.

Form the polynomial

$$
F(t,d,e)=\det(A+tB+\operatorname{diag}(d_i+t e_i,\ 0)),
\qquad i=1,\ldots,n-1
$$

where all $d_i,e_i$ are independent. Its degree in each shift variable
is at most one. A repeated irreducible factor must therefore depend on
t alone. In case one, the coefficient of $\prod_{i<n}d_i$ is the
nonzero linear polynomial $u(A+tB)v$. In case two, $uSv=0$ and the
coefficient of $\prod_{1<i<n}d_i$ is
$-u(A+tB)q\cdot p(A+tB)v$, the negative product of two nonproportional
linear factors. Neither coefficient is divisible by a square in t.
Thus no repeated factor of positive t-degree is possible. The same
reasoning with all diagonal positions allowed uses a coefficient of 1.

The coefficient of $t^n$ is the determinant of the shifted B, nonzero
as a polynomial in e by the same coefficient test on B. By Gauss's
lemma and characteristic zero, over $\mathbb C(d,e)$ the degree-n
polynomial is separable. Its leading coefficient and discriminant are
therefore simultaneously nonzero for some complex specialization of
the shifts. The shifted B is invertible and the shifted pair is
simultaneously equivalent to a diagonal pair by diagonalizing
$(B')^{-1}A'$. Each pair therefore costs n terms.

All shifts across the pairs, together with M, use at most $n-1$
diagonal units with arbitrary third-port vectors. The total is at most
$n-1+n(n-1)/2$ as claimed.

## Comparison and scope

The [recent asymptotic theorem, formula (5.2)](https://arxiv.org/pdf/2611.34052#page=7)
gives a different and eventually better bound. The finite minima of that
formula are evaluated by `check_slices.py` alongside the classical bound.
Orders 5, 7 and 9 are submitted to the local index for review at 14, 27
and 44 respectively. We exclude order 4, for which there is a
[separate claimed exact result](https://hexagonmath.org/2612.04416v2).
Neither global priority nor peer verification is claimed.

`python3 check_slices.py` checks arithmetic and both shift mechanisms on
explicit integer pencils, including a singular pair without a last
diagonal coupling. The universal conclusion rests on the proof above,
not on sampled pencils. No claim is made here for even n, real fields,
or a short deterministic routine to find M.
