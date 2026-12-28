# Multiplying two complete cubic Taylor expansions

[Derivative index](../README.md) · [Lower bound argument](CUBICS.md) · [Exact checks](check.py)

Keep every coefficient of total degree at most three. Both input series have independent coefficients through degree three. Count products between rational linear forms in opposite inputs. Additions and multiplication by constants are free. This includes repeated directions and differs from the square-free derivative problem.

| Variables | Outputs | Products | Ordered coefficients checked |
|---:|---:|---:|---:|
| 2 | 10 | 22 | 1,000 |
| 3 | 20 | 50 | 8,000 |

The contribution under review is the matching lower bound for unrestricted bilinear formulas. The upper counts can already be obtained by pruning a classical evaluation grid. We found no matching exact lower bound in the references below. Priority is unconfirmed.

Run `python3 -E -B -S check.py` here with Python 3.10+. [The two plans](data/jets.json.xz) give integer triples of linear forms and a common divisor. Multiply the two input forms in each triple, scale the output vector by the product, sum and divide by the common divisor. Monomials follow [basis](verify.py). The checker expands both plans, rejects a corrupted entry and tests the necessary dimension inequalities by two enumerations. The reduction to those inequalities is a written argument pending review. There is no Lean proof here.

Source snapshot of 28 December 2026, free_challenge. The construction and proof are human and LLM assisted. No runtime or learning advantage is claimed.

## Public comparison

The problem is the total-degree truncation in [Lecerf and Schost, Lemma 2, algorithm steps 2–4](https://www.lix.polytechnique.fr/~lecerf/publications/LeSc%3A2001%3Afmsp.pdf#page=4). With input degrees d and output degree d, their prescription multiplies C univariate truncations independently. Charging the optimal 2d+1 bilinear products for each gives the first numeric column below. These are counts derived from their algorithm, not numbers they tabulated. Sharing a common evaluation at zero gives the next column. [Schost, pp. 1–3](https://cs.uwaterloo.ca/~eschost/publications/SeriesProduct.pdf) gives background on the univariate rank and general monomial ideals. Linear arithmetic and constant multiplications are free in this comparison.

| Variables | Degree | Independent rays | Shared zero | Shared orders | Unrestricted minimum here |
|---:|---:|---:|---:|---:|---:|
| 2 | 3 | 28 | 25 | 22 | 22 |
| 3 | 3 | 70 | 61 | 50 | 50 |

[Bläser’s bivariate arithmetic](https://doi.org/10.1016/S0304-3975%2802%2900396-1) has the same leading upper-bound constant for two variables. [Van der Hoeven and Schost, §6.3](https://www.texmacs.org/joris/mmeval/mmeval-v1.pdf#page=11) consider total arithmetic complexity. No asymptotic time improvement or priority is claimed. A full grid of the Lecerf–Schost type already contains enough independent evaluation rows to obtain this count by linear algebra. Sharing the orders below makes that pruning explicit. It would be misleading to count the numerical reduction as a gain over an independently row-reduced grid or to identify the independent-ray count with a proved previous record.

## Construction and sharpness for value queries

Set M = p+q, D = binom(n+d,d), C = binom(n+d−1,d), and h = M−d. The number of products is **D+hC**.

Choose rays whose first coordinate is one and whose remaining coordinates are nonnegative integers summing to at most d. At level j admit the rays whose remaining coordinates sum to j. All rays through level j are unisolvent for homogeneous degree j. After fixing the first coordinate to one this is interpolation on a lower set. In the basis of products of falling factorials the matrix is triangular with nonzero diagonal.

On a level-j ray v the output polynomial at tv has degree at most M. Its coefficients through order j−1 are already known from earlier levels. Subtract them, divide by tʲ and interpolate using M+1−j distinct values. Zero is used only at level zero. On completing a level, all the directional values of that homogeneous part are available and it is recovered by angular interpolation. For each degree through d, precisely the dimension of that homogeneous layer is charged. Each of the h degrees above d costs C. The same equation holds for unequal input limits. The archived plans use exact rational interpolation.

For the lower bound assume d ≥ 1 and that each measurement is a product of values of both inputs at the same fixed point. Allow arbitrary linear readout. Every monomial through degree M is a product of allowed input monomials, so on the full polynomial space through degree M the measurements must recover the degrees through d. Let E denote the point-evaluation operator, H the homogeneous degree-d space and z a linear form nonzero on every nonzero node. Over the rationals such a choice exists. Consider

    polynomials of degree ≤ d, followed by zH, z²H, …, zʰH.

Their evaluations are independent. In a zero combination the low polynomial must vanish by recovery. Divide the remainder by z, which preserves zeros at all nonzero nodes. At the origin the quotient still vanishes because d ≥ 1. Repeated recovery then forces every coefficient polynomial to vanish. This proves D+hC. When d=0 the origin alone suffices, so the general lower bound does not apply.
