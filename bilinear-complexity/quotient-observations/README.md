# When more observations in one quotient cannot recover a product

[Index](../README.md) · [Lean example](../../lean/Proofs/Observations.lean) · [77 cases](check.py)

Modulo three with $X^8=1$, every element w satisfies $w^9=w$ by Frobenius. Thus $T$ and $T^9$ agree at every argument but differ in degree nine. Both arise from products of inputs of degree at most seven, including $T^4T^5$. Clearing powers of two cannot remove the difference modulo three. [collision and noDecoder](../../lean/Proofs/Observations.lean) prove this for arbitrarily many observations. Compare [polynomial functions](https://arxiv.org/abs/1910.00238).

The original rational generator experiment supplied candidates. The impossibility question came later.

## Model

For a monic integer P of degree $n\ge2$, let $A_R=R[X]/(P)$ and $x=X\bmod P$. Recover all coefficients of F of degree at most $2n-2$ by linear decoding from finitely many fixed observations $F(w)$ in the same algebra. Each gives n coordinates. Restricting F to products of two degree-below-n polynomials gives the same linear problem since each monomial occurs. No separate input access.

Over the rationals two observations at $x,x+1/2$ suffice and one fails by dimension. The minimal polynomials $P(T),P(T-1/2)$ are coprime since a difference of algebraic integers cannot equal 1/2. Use the Chinese remainder theorem. Over dyadics ten of 77 cases fail for any number. Existence in the other 67 leaves the count open.

## Finite-field criterion

Factor $\overline P=\prod_i g_i^{e_i}$ over the prime field with distinct monic irreducibles of degrees $d_i$. Polynomials over the base field vanishing everywhere are multiples of

$$
H_p(T)=\operatorname{lcm}_i (T^{p^{d_i}}-T)^{e_i}
$$

Thus joint rank is $\min(2n-1,\deg H_p)$. Split into local factors. By separability, sending X to $\alpha+u$ for a root in $K=\mathbb F_{p^{d_i}}$ identifies the factor with $K[u]/(u^{e_i})$. The image of $g_i$ is u times a unit, coprime polynomials map to units and dimensions match. Evaluating at $b+u$ forces $(T-b)^{e_i}$ for each $b\in K$. Conversely that factor vanishes at any lift of b. Multiply over b and take the least common multiple across factors.

Dyadic decoding exists exactly when $\deg H_p\ge2n-1$ for every odd prime below $2n-1$. Necessity follows by reduction. Include constants 0 through $2n-2$ for all larger primes. Lift finitely many independent rows for each smaller odd prime. The stacked maximal minors have gcd a power of two. Combining adjugates with Bézout coefficients gives a left inverse, with no bound on coefficient size or observation cost.

## Failing lengths

For $X^n-1$ put $N=n$, and for $X^n-X$ put $N=n-1$. Write $N=p^a m$ with $p\nmid m$. Failure at odd p occurs exactly when $m+1$ is a positive power of p, excluding $n=2$ in the first family.

For $m>1$ let d be the multiplicative order of p modulo m. Primitive roots have degree d and all other root degrees divide it. Nonzero multiplicities are $p^a$ and the extra simple zero does not change the lcm. Thus $\deg H_p=p^a p^d$. Either $p^d=m+1$ or it is at least $2m+1$. Only the first can fail, except that $X^2-1$ at three reaches exactly three. For $m=1$ the degree is $p^{a+1}$ and suffices.

| Relation | Failing n through 12 | Corresponding odd primes |
|---|---|---|
| $x^n=1$ | 4, 6, 8, 10, 12 | 5 / 3 and 7 / 3 / 11 / 13 |
| $x^n=x$ | 3, 5, 7, 9, 11 | 3 / 5 / 3 and 7 / 3 / 11 |

## Replay and prior work

`python3 -E -B -S check.py` recomputes 539 rows from seven methods, seven relations and lengths 2–12. It checks the digest of tab-separated columns 1,2,3,6 with LF, and all half-shifts. Exhaustive monic checks cover degrees 2–4 over two elements, 2–3 over three and 2 over five. Multiplicities follow from gcd degrees against $(X^{p^d}-X)^j$. Each degree k contributes its irreducible count times $k\max_{k\mid d_i} e_i$, zero if absent. Both length formulas were checked through 24, the five other relations through 12.

[Rogers and Wickham](https://bearworks.missouristate.edu/articles-cnas/1510/) discuss null ideals over finite chain rings (abstract consulted). [Al-Ezeh et al., Theorem 3.5](https://arxiv.org/abs/1910.00238) treat dual numbers. The tools are known. Priority of the linear recovery application and failure formulas remains open.
