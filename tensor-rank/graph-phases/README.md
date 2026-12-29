# Two local bases for binary quadratic phases

For a simple graph $G$ with binary adjacency matrix also denoted by
$G$, let
$$T(x)=(-1)^{q(x)},\qquad q(x)=\sum_{ij\in E,\ i<j}x_i x_j.$$
The cost is the least number of products of **separate** two-component
vectors over $\mathbb C$ whose sum is $T$. Taking its base-two logarithm
gives the Schmidt measure for singleton parties. A product counts once
irrespective of the cost of evaluating its factors. All costs concern ordinary tensor rank. The bounds do not concern limiting decompositions.

## A table-wide test

The comparison is the graph-state supplement described by
[Cabello, Danielsen, López-Tarrida and Portillo, Supplement II](https://arxiv.org/pdf/1011.5464#page=3)
and available in a [fixed mirror of the ten-vertex table](https://github.com/QuantumSavory/LCOrbits.jl/blob/94ac30cc73404494e4434ed265e6002f407e8281/artifacts/entanglement10.tar.xz).
The input is *every* strict interval among the 3,132 connected
local-complementation classes of order ten in that edition. Other
sources may have tighter bounds. Priority has not been established.

| Comparison interval in products | Classes | Constructed lengths |
|---|---:|---|
| 8–16 | 3 | 3 at 12 |
| 16–32 | 123 | 123 at 24 |
| 32–64 | 624 | 400 at 32 and 224 at 48 |
| 32–128 | 1 | 1 at 64 |

[witness.tsv](witness.tsv) gives one exact expression for each of the
751 cases, in the original vertex order. In 400 of them the length equals
the rank of a matrix cut, so the rank is determined. For every row the
search also found the minimum support in a **single** local Pauli basis
to be the original upper endpoint. This excludes just that restricted
method of producing a shorter expression. No analogous minimality in a
general local basis is required by the proof.

## A second split shortens 23 more sums

Starting from the preceding lengths, another layer of splitting gives
12 cases of 48 → 44, ten of 48 → 40 and one of 64 → 48.
All 23 still have cut lower bound 32. These improvements to the upper
bounds leave the count of 400 cut equalities unchanged.

For a word P of single-site Pauli operators and another word Q, form
`A = (I+Q)(I+P) T` and `B = 2T - A`. Now split A and B independently
by the same identity or keep twice the whole part. The leaves sum to
4T. Expand each in its own product basis. The identity itself needs
no assumptions about the projectors. Choices of words and bases control
the total number of terms. For example, class 1421 first went from 48 to
44 and then to **16 + 24 = 40**. Class 3718 splits into 16 + 32.

[restricted.tsv](restricted.tsv) includes intermediate successes. For
each mask the low eleven bits encode X and the next eleven bits encode Z.
Overlaps use Y = iXZ. A dash indicates an unsplit part. The [checker](nested.py)
reconstructs each list of terms and expands it in full. Run
`python3 -EBS check.py` here to check both stages. The optional
[search](sweep.cpp) with [support arithmetic](stabilizer.hpp)
accepts rows of five space-separated integers, in order
`id n key lo cost` from the first table. Its pruning affects which
witnesses can be found. Correctness depends only on the reconstruction.

## A condition on two representations

The arithmetic of masks is binary. Write $Z^p T(x)=(-1)^{p\cdot x}T(x)$
and $X^f T(x)=T(x+f)$. A frame $F$ specifies one of $X,Y=iXZ,Z$
on each site. The corresponding product basis diagonalizes these
operators. An element of the group of their products, ignoring
scalar phases, is $X^f Z^z$. Its action on $T$ is a signed $Z^p T$,
where $p=Gf+z$. Let $S_F$ be the linear span of the resulting masks.
The columns for X, Y and Z at $j$ are respectively $G e_j$,
$G e_j+e_j$ and $e_j$. If $r=\dim S_F$, then $T$ has exactly $2^r$
nonzero coefficients in the frame. Indeed the span of the orbit under
the diagonal products has one dimension per occupied coordinate by
Fourier inversion, while distinct $Z^p T$ are mutually orthogonal.

Choose a linear lift $p\mapsto(f_p,z_p)$ within this frame and let
$U_p=(-1)^{q(f_p)+p\cdot f_p}X^{f_p} Z^{z_p}$. Direct substitution
gives $U_pT=Z^pT$. Set $b_F(p,q)=q\cdot f_p$. Commutation gives
$p\cdot f_q=q\cdot f_p$, so this bilinear form is symmetric and
does not depend on the chosen lifts. We have

$$U_p^2=(-1)^{b_F(p,p)}I,\qquad
U_pU_q T=(-1)^{b_F(p,q)}Z^{p+q}T.$$

Consider two frames $F,H$ and $D=b_F+b_H$ on $S_F\cap S_H$.
On the kernel of the linear form $x\mapsto D(x,x)$, test whether
$D$ is nonzero. In that case take $p,q$ in the kernel with $D(p,q)=1$.
They are independent. Define
$$\alpha=i^{b_F(p,p)},\quad \beta=i^{b_F(q,q)},\quad
\gamma=\alpha\beta(-1)^{b_F(p,q)}.$$

The two tensors
$$ A=(1+\alpha Z^p+\beta Z^q+\gamma Z^{p+q})T,\qquad B=2T-A $$
have particularly short expressions. In $F$,
$A=(I+\alpha U_p)(I+\beta U_q)T$. The analogous operators in $H$
give $B$ with $-\alpha,-\beta$. The mixed coefficient changes sign
because the bilinear forms disagree there. Each of the two filters
in one frame is twice a diagonal projector. The nonzero coordinates
of $T$ are equally divided among the four joint sign sectors.
Indeed $|T|^2$ in the frame is uniform on an affine subspace, by
Fourier inversion of the diagonal expectations, which vanish for
nonzero masks and are signs for zero masks. Also each of the three
nonidentity products of these two signed involutions has expectation
zero by independence of $p,q$. Thus each part has one quarter of
the support in its frame. This gives the bound

$$ R(T) \le 2^{\dim S_F-2}+2^{\dim S_H-2}. $$

The criterion requires no prior choice of the two parity functions
and no reference decomposition. [pairs.cpp](pairs.cpp) constructs
the intersection and tests the alternating restriction by elimination,
without listing its planes. It enumerates frames with a partial-rank
cutoff. Larger ranks cannot give a strictly shorter formula since even
a quarter of their support would cost at least the incumbent. Frame
pairs are visited in order of increasing combined cost. The column
`calls` counts tests through the first successful price, and `valid`
counts the pairs at that price admitting a plane. Many can give
equivalent expressions.

## Independent reconstruction

In [check.py](check.py) use `den, terms = expression(row)` for a row
from `rows()`. Each entry `((u,v), frame, word)` means a product scaled by
$(u+iv)/\mathrm{den}$. At site $j$, with $b$ bit $j$ of the word, use
the unit column $e_b$ for Z, $(1,(-1)^b)$ for X and
$(1,i(-1)^b)$ for Y. The first edge in the lexicographic list of
unordered pairs has bit zero in `key`. The masks `p,q` have bit zero at
vertex zero. The columns `a,b,c` are the exponents of $i$ for
$\alpha,\beta,\gamma$. All scalar arithmetic in the verifier is in
pairs of integers. For each graph it reads the nonzeros of the two
filtered arrays, reconstructs the products and compares the full
coefficient array with the target, including the denominator. The
check therefore remains valid even if the search criterion is wrong.

For the lower bound, each side's internal edges rescale rows or
columns by signs. The remaining rows are characters indexed by
the binary adjacency map across the cut. The number of distinct
characters is its complex matrix rank. A sum of $k$ products has
matrix rank at most $k$ under every cut. The verifier finds a cut
for each lower endpoint, checking 769,024 tensor entries in total.

Run `python3 -BS check.py`. To replay the main search with a C++20
compiler, extract columns 1, 2, 3, 4, 5 of `witness.tsv`, omit the header
and pipe them to the program. The first three columns give the ID,
number of sites and graph key, the last two give the endpoints. None
of the other columns are read by the search.

```sh
c++ -O3 -std=c++20 pairs.cpp -o /tmp/frame-pairs
tail -n +2 witness.tsv | cut -f1-5 | /tmp/frame-pairs > /tmp/frame-check.tsv
cmp witness.tsv /tmp/frame-check.tsv
```

Restricting to X and Z (`--real`) gives rational expressions of the same
length on 74 of the 400 matrix-tight cases. The remaining 326 reach
48 or 64 in that restricted run. The comparison changes the available
axes and makes no impossibility claim about other rational expressions.
