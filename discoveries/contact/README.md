# Extending a contact while keeping low powers

Here d(m) is the largest D for which all complex polynomials of degree
at most D lie in the Zariski closure of a full polynomial program using
at most m nonscalar products. Start with 1 and x. Arbitrary complex
linear combinations of earlier values are free. The ambient coefficients
go all the way through degree 2^m. A nonzero high-degree tail may vanish
in a limit. These results do not give same-degree real programs, stable
numerical approximations, or exact evaluation at a finite parameter value.

[MF-14](https://github.com/ajt60gaibb/OpenProblemsInNLA/blob/main/matrix-functions-and-stability/MF-14/README.md)
records Nima Sahraneshinsamani's
[thirteen-product contact](https://github.com/snima/mf14-dm-m2-minus-2/blob/fe2de4077d0837d46eda4db40cda3b4b5921b9db/README_m13_v2.md)
at d(13) = 167. The catalog reports the matching bound open above 13.
The following continuation gives achievable degrees. We found no
complete published finite table of strongest lower bounds for these
budgets. The rows above 13 are marked for **review**, excluded from
record counts. The comparison uses the published 167 as an inherited
feasible value. It also reports two stronger elementary controls.

| m | append x² steps | direct dense construction | extend contact | upper m²−2 |
|---:|---:|---:|---:|---:|
|14|169|112|180|194|
|15|171|128|193|223|
|16|173|144|219|254|
|17|175|162|245|287|
|18|177|180|271|322|
|19|179|200|297|359|
|20|181|220|323|398|

The first control reuses x² and the free linear remainder in Horner
steps. The second forms powers 1 through b using b−1 multiplications,
then uses the dense construction below with k=m−b+1 and b as close to k
as possible. The upper bound follows from the dimension count in
[Jarlebring and Lorentzon, Theorem 4.2](https://arxiv.org/pdf/2504.01500#page=17)
and irreducibility, as in MF-14. The polynomial image closure is
irreducible, has dimension at most m², and contains x^(2^m). Containing
the m²-dimensional subspace through degree m²−1 would force equality
with that subspace.

The original seven-product question in the catalog is already settled.
The question here is how far the published thirteen-product example
can be extended. In particular this gives 180 ≤ d(14) ≤ 194, leaving
a gap of 14. The first two columns are controls computed here, not
previous records. The last column is a ceiling, not an achieved count.

## Contact data and independent check

Run `python3 -B -S contact.py` here, with assertions enabled. The only
imported mathematical data [box13.tsv](box13.tsv) are the 195 roles and
centers from Sahraneshinsamani's
[certificate](https://github.com/snima/mf14-dm-m2-minus-2/blob/fe2de4077d0837d46eda4db40cda3b4b5921b9db/cert_m13_d167.json)
under [its MIT license](box13.LICENSE). Rows contain a free flag and
real and imaginary numerators over 2^320. To additionally check
provenance, pass `--original /path/to/cert_m13_d167.json` to match its
SHA-256 and entries. The author's large approximate inverse and verifier
are unnecessary here. This is a separate Python integer computation
from the same center, with a different radius. It follows the
[torus scaling principle](https://github.com/snima/mf14-dm-m2-minus-2/blob/2949ea164e6afb712e214a5f02af11f910d00287/paper/mf14-polynomial-coverage.pdf)
and keeps intermediate outputs.

Write q₀=1, q₁=x, q₂=x². For k=3,…,14 form

    q_k = L_k R_k,    L_k = sum_{1≤j<k} a_kj q_j,
                      R_k = sum_{1≤j<k} b_kj q_j.

The rows are a then b at each k and finally c₀,…,c₁₄. Let F be the
coefficients through degree 167 of the sum of c_j q_j. We seek F=e₁₆₇,
the vector of x^167, using only the 168 free complex entries. Treat
polynomials as elements of C[x]/(x^168) to compute these coefficients
and their derivatives. Truncation commutes with every operation here.
For example the derivative for a_kj is D_k R_k q_j, where D_k begins
at c_k and accumulates D_i(a_ik R_i + b_ik L_i) from i>k, in reverse
order. The polynomials in the actual program are never truncated.

Use the maximum of the coordinate norms |Re|+|Im| and the induced
row sum bound. All centers use 320 fractional bits. The radius of each
product includes both propagated input radii, their product, and two
extra units for rounding the complex center down. The initial radius
is ρ=2^−160 for each free entry and zero elsewhere. With an approximate
inverse B found by elimination, the checked bounds are

    η = ‖B(F(center)−e₁₆₇)‖ ≤ 6099608597812210053 / 2^320,
    κ = sup ‖I−B DF‖ < 2^−62    on the entire ball,
    η < (1−κ)ρ.

The preconditioner does not need an error analysis. The inequalities
are checked *after* choosing it. Thus u ↦ u − B(F(u)−e₁₆₇) contracts
the ball into itself. Invertibility of B DF everywhere implies both
B and DF are invertible. Its fixed point gives a full-rank contact.
The extra 11-by-11 determinant of q₃,…,q₁₃ restricted to degrees 3,…,13
excludes zero on that same ball by signed expansion over column subsets.

## Why all powers through thirteen survive

For an arbitrary monic polynomial p of degree 167, a local inverse of F
provides coefficients varying continuously near the contact so that
the low part of the output is

    x^167 + sum_{i<167} p_i t^(167−i) x^i.

Substitute tx for x and multiply the output by t^−167. This converges
to p as t tends to zero, since all higher coefficients remain bounded
before scaling. The additional minor proves the low coefficient matrix
of q₀,…,q₁₃ is invertible there. Its first three rows are the first three
coordinate vectors. Solve this smaller system for combinations Q_j with
low parts x^j for every 0≤j≤13. Their tails remain bounded before scaling,
so t^−j Q_j(tx) tends to x^j **in the same run**. Scalar factors cost
nothing and can depend on t. Thus p and the full space P₁₃ of
polynomials through degree thirteen are simultaneously available in
the closure. This step needs the intermediate minor. A final-output
coverage statement alone would not give it.

## A dense construction on low powers

Given P_b, a budget of k≥1 products gives a Zariski dense family in
P_(2bk). For k=1 form an arbitrary S in P_(2b) by splitting its complex
roots between two factors of degree at most b. For k≥2 set

    G₁ = S,
    G_j = (G_(j−1) + A_j)(S + B_j)   for 2≤j≤k,
    output G_k + C.

Here A_j,B_j,C are independent in P_b. S is an unrestricted parameter
because every S is already realizable at the price of the first product.
To check surjectivity of the derivative, use y=x^b and f_j=y²−jy.
Choose S=f₁, B_j=f_j−f₁, A_j=C=0. Put

    P_j = product of f_i for i≠j,   T_j = product of f_i for i≥j.

The derivatives in B_j give P_j P_b for j≥2 and those in A_j give
T_j P_b. The S derivative gives D P_(2b) for D=sum P_j. This also
recovers P₁ P_b. C gives P_b directly.

In y the list P₁,…,P_k, T₃,…,T_k, 1 is a basis through degree 2k−2.
For k=2 this is f₂,f₁,1. Otherwise evaluate at y=0,k. Only P_k and 1
can survive and their two evaluation vectors are independent. Eliminate
these and divide by f_k. The same list for k−1 remains, including
T_k/f_k=1. This proves independence by induction. Multiply by x^r
for each 0≤r<b. The next term in each residue class is supplied by
x^r y D, with leading coefficient k. The last term is supplied by
y²D, also with leading coefficient k. Thus the derivative spans every
coefficient through 2bk. For b=13 and k=1,…,6 the script checks all
these ranks independently modulo 101, sufficient since the exhibited
matrices have integer entries. A full-rank derivative gives a complex
open set, hence Zariski density.

For m=14 multiply p by an arbitrary member of P₁₃. For m≥15, instead
spend k=m−14 products on G and one on pG. Each appended finite program
acts continuously on the simultaneously available limits. The ambient
closure therefore contains the products of p with a dense family of
G. For fixed p it contains all such products by Zariski closedness.
Every degree-(167+deg G) target at the top degree splits into such
factors over C, with p monic. Lower-degree targets follow by closure.
No uniform coefficient bounds as the target varies are needed.

[MF-25](https://github.com/ajt60gaibb/OpenProblemsInNLA/blob/main/matrix-functions-and-stability/MF-25/README.md)
asks for a different closure. Every approximant itself has to have
the requested degree, and all coefficients must be real. Neither the
complex factorization nor the disappearing high tail above is licensed
in that problem. Its three open choices are included separately using
[Xu and Wang, §6.5](https://doi.org/10.5281/zenodo.25709230).
