# Full Taylor products through degree three

Let n be the number of variables, W = binom(n+1,2), C = binom(n+2,3) and L = 1+n+W. For n = 1,2,3 the exact bilinear rank over the rationals for input limits p,q in {2,3} and output limit three is

    L + (2 + [p=3] + [q=3]) C.

The [value construction](README.md) attains this number. In particular, two full cubic inputs cost 7, 22 and 50 respectively. The lower bound here permits arbitrary left and right forms with free linear readout.

## Projection

When a cubic input layer is present, its C coordinates are independent slices, witnessed by the opposite constant times the corresponding cubic output. Select C independent restrictions of input factors and kill them by expressing that cubic layer as a linear function of the lower coordinates. This changes only cubic outputs by multiples of the opposite constant. Apply the same reasoning to the other input if needed. This removes C summands per cubic input.

The remaining inputs have degrees 0,1,2. Write ij for the matrix block using degrees i,j. The outer products of the remaining input forms span a space U containing the output slices. Projection onto 12,21,22 kills the L independent outputs of degrees through two. The projected space P contains the C-dimensional graph D of triples (H,Hᵀ,0), with H indexed by variables and quadratic monomials. For an arbitrary cubic coefficient functional f, its entries are H(i,m) = f(x_i m). This includes repeated variables. The earlier changes to cubic outputs disappear in the projection.

Let k be the dimension of the further projection onto 22, and let K be its kernel inside P. Write dim K = C + e. It remains to show k+e ≥ C. Indeed dim U ≥ L+k+C+e.

## A necessary finite system

Use the rank-one grouping justified in the appendix below. Every mixed component has independent 22 span of dimension b_i with left and right supports a_i,c_i obeying a_i+c_i ≤ b_i+1. Their b_i sum to k. The part of K contributed by this component uses those supports on 21 and 12 respectively. There can also be one-sided groups on 12 and 21. A basis taken from the union of all group subspaces has m_i vectors per mixed component and u,v respectively from the 12 and 21 groups. Thus u+v+Σ m_i = C+e and u,v ≤ e.

Write M(r) for the maximum number of cubic monomials whose every quadratic divisor lies in a given set of r quadratic monomials, maximizing over such sets. Extend by M(r) = C for r ≥ W.

| n | M(0), …, M(W) |
|---:|---|
| 1 | 0, 1 |
| 2 | 0, 1, 2, 4 |
| 3 | 0, 1, 2, 4, 5, 7, 10 |

If the rows of H lie in any fixed r-dimensional space, the dimension of possible f is at most M(r). In fact f annihilates all variables times the orthogonal quadratic constraints. In an echelon basis under a monomial order, those constraints have W−r distinct leading monomials. Their cubic multiples are leading terms of constraints on f. Distinct leading terms give independent equations. This proves the bound by counting the remaining cubics.

Take any subset J of mixed groups and the 12 group. Their basis vectors have occupancy in D at least their number minus e, by intersection in K. In D the 21 restriction has support at most the sum of a_i over J. Conversely use the 21 group and the other support. With h=e−u and j=e−v the necessary inequalities become

    Σ_J m_i ≤ h + M(Σ_J a_i)
    Σ_J m_i ≤ j + M(Σ_J c_i).

## Reproducible finite contradiction

Suppose k+e ≤ C−1. Put price_i = a_i + c_i − 1. Then

    Σ price_i ≤ k ≤ C−1−max(h,j)
    Σ (m_i − price_i) ≥ C+e−u−v−k ≥ 1+h+j.

Remove every component with nonpositive surplus m_i − price_i. These two inequalities and all subset inequalities remain necessary. The surviving component types have 1 ≤ a_i,c_i ≤ W and

    a_i+c_i ≤ m_i ≤ min(h+M(a_i), j+M(c_i)).

[cuts.py](cuts.py) computes M by exhaustive monomial enumeration, then searches all multisets of the displayed types for every 0 ≤ h,j ≤ C−1. It allows repeated types. Each newly formed subset is checked at the step its last member enters. The cost cap makes the recursion finite. There is no multiset reaching the required surplus for n = 1,2,3. For n=3 the run visits 1,545 prefixes, including the empty ones. [support_bound.py](support_bound.py) checks independently using partitions of k and counts that include all one-sided groups, retaining subset capacities by dynamic programming. [check.py](check.py) compares both and the monomial tables. These are exact integer computations. The structural reduction above is a mathematical proof, separate from the executable checks.

The finite obstruction has a limit. At n = 4, h=j=0 and a single type (10,10,20) obey the necessary inequalities at cost 19. This is a feasible dimension count only. It supplies no shorter tensor algorithm. The demonstrated upper bound for the full four-variable cubic remains 95.

## Appendix. Separating cancellations in 22

Each summand has degree-one factors x, y and quadratic factors s, t. Its image in P consists of

    (x ⊗ t, s ⊗ y, s ⊗ t).

For all summands with nonzero 22 block, partition their projected quadratic products into components. The spans of the components in 22 must be a direct sum. A component of dimension b will have left and right support dimensions a and c satisfying

    a ≥ 1,  c ≥ 1,  a + c ≤ b + 1.

Here support means the span of the constituent quadratic vectors. The following construction proves that such a partition always exists.

Start with a basis of Z chosen from the nonzero quadratic products, each basis matrix in its own component. For each other quadratic product write it as a sum of nonzero matrices T_j in the currently touched components. Merge precisely those components. If the number touched is m, and T_j has rank r_j, put R equal to the sum of r_j. The sum of the T_j has rank one. Factor each T_j into full-rank factors of width r_j and concatenate them horizontally on the left and vertically on the right. The resulting two matrices have inner width R and ranks equal to the dimensions of the combined column and row supports of the T_j. By the elementary rank inequality for a product, these ranks sum to at most R + 1. Before combining, the sum of their separate support dimensions was 2R. The loss of at least R − 1 ≥ m − 1 dimensions also holds for the larger supports of the touched components. Indeed the space of linear dependencies across subspaces only grows when each subspace is enlarged. The new quadratic product adds no support. Thus the inequality is preserved by merging. Directness in 22 follows throughout from the partition of the original basis.

For each final component let K_i consist of the combinations of its projected terms that cancel in 22. Their 12 blocks have quadratic coordinates in its right support and their 21 blocks in its left support. Terms with zero 22 block have at most one nonzero block in 12 and 21. Collect them into two further, one-sided groups. A term with both blocks zero can be left on its own. Directness in 22 shows that K is the sum of the K_i and the one-sided subspaces. Directness of this last sum is **not** assumed.
