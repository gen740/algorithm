# Subset convolution with complementary evaluation rows

[Execution and factors](subset.py) · [Coefficient check](check.py) · [All costs](checked.tsv) · [Noncommutative identities](Grouped4.lean) · [Lean lower bound](../../lean/Proofs/GroupedFour.lean) · [Earlier 40-product construction](../four/README.md) · [Differentiation](../README.md)

The [written lower bound](free_challenge/W4.md) includes a case analysis that can be read without running a solver. Three independent enumerations check its finite step. Run each from this directory with Python 3 and the standard library.

```sh
python3 -EBS free_challenge/w4.py
python3 -EBS free_challenge/w4_audit.py
python3 -EBS subset_products/lower.py
```

The [review](w4_review/review.md) explains the dimension argument. The current Lean sources and prior-work comparison below supersede the earlier working notes.

Let $A_I,B_I$ be independent entries, indexed by subsets of $n$ labels. An entry can itself be a rectangular matrix. Compute all
$$
C_U=\sum_{I\subseteq U} A_I B_{U\setminus I}.
$$
Count only ordered products of one linear form in each input. The upper construction uses rational coefficients. Over the integers it produces a scaled result followed by exact division. No permutation of the order of matrix factors is allowed.

| Labels | Expanded | This construction | Lower bound |
|---:|---:|---:|---:|
| 2 | 9 | 7 | 7 |
| 3 | 27 | 16 | [16](../triple-dual/README.md) |
| 4 | 81 | **36** | **36** here |
| 5 | 243 | 80 | [71](https://doi.org/10.5281/zenodo.24530819) |
| 6 | 729 | 176 | [148](https://doi.org/10.5281/zenodo.24530819) |
| 7 | 2,187 | 384 | 297 |

This is also the Leibniz rule for all mixed square-free derivatives, with no repeated direction, and the ordinary three-axis rank problem for the grouped powers of the three-party W tensor after complementing the output index. At four labels the rank is exactly **36** over the rationals, the reals and the complex numbers. The lower argument allows any field, and the displayed upper construction works when 48 is invertible. The earlier local plan took 40 products. All other upper results here are existence results. Even an exact minimum does not settle priority.

## Algorithm for every positive number of labels

Remove one label $b$ and call the remaining set $M$, with $m=n-1$. For any $I\subseteq M$ define
$$
D_I^- A=A_{I\cup b}-\sum_{j\in M\setminus I} A_{I\cup j},\qquad
D_I^+ B=B_{I\cup b}+\sum_{j\in M\setminus I} B_{I\cup j}.
$$
We abbreviate singleton unions. For every $S\subseteq M$ use the polynomial
$$
P_S(t)=
\left[\sum_{I\subseteq S} 2^{|I|}t^{|S|-|I|}(t A_I+D_I^-A)\right]
\left[\sum_{J\subseteq M\setminus S} (-2)^{|J|}t^{m-|S|-|J|}(t B_J+D_J^+B)\right].
$$
This pairs a row and its complement and takes one ordered product at a chosen $t$. Define
$$
Q_U(t)=\sum_{S\subseteq U}(-1)^{|U|-|S|} P_S(t),\quad r=|U|.
$$
Its degree is at most $n+1-r$. The two highest coefficients, allowing zeros, are $2^r C_U$ and $2^r(C_{U\cup b}-\sum_{j\in M\setminus U} C_{U\cup j})$ in that order. Compute the first half of the outputs first, then add back the known sums.

**Why these coefficients occur.** Fix disjoint $I,J$. Their term survives the alternating sum exactly when $I\subseteq U$ and $U\subseteq I\cup J$. Indeed the optional labels of $S$ otherwise cancel in pairs. The sign from the alternating sum is $(-1)^{|U|-|I|}$, so with $J=(U\setminus I)\cup E$ the net scalar is $2^r(-2)^{|E|}$. This proves the degree and leading term. For the next coefficient use either one shift at $E=\emptyset$, or one extra label at $|E|=1$. Shifts using a label inside $U$ occur in opposite-sign pairs by transferring this label between $I$ and $J$. For each outside label, its left shift has weight $-1$ and its right shift has total weight $1-2$. This accounts for all terms.

**Pay once for shared evaluations.** Take prefixes of the same sequence $0,1,-1,2,-2,\ldots$ in every row. Buy $n+2-|S|$ products for $S$. Only the empty set needs the last one, which can instead be its leading coefficient $A_\emptyset B_\emptyset$ at infinity. Every row needed for $Q_U$ has at least the required prefix of $n+2-r$ nodes. Interpolate its top two coefficients. For finite nodes $T$ the weights for a point $s$ are $1/\prod_{j\in T,j\ne s}(s-j)$ and this number times $s-\sum_{j\in T}j$. Subtract the known leading term first on the empty row. The consecutive nodes give a single common denominator via factorials and powers of two.

Thus the ordered product count is
$$
\sum_{S\subseteq M}(n+2-|S|)=(n+5)2^{n-2}.
$$
The implementation uses weighted subset sums at each node, ordinary subset differences for the outputs and a final triangular correction. It has $O(n^2 2^n)$ auxiliary linear operations and $O(2^n)$ coefficient storage if interpolation weights are excluded or generated on demand. Large denominators and intermediate growth can matter. No improvement in floating-point error, CPU time or the asymptotic order of scalar subset convolution is inferred.

## Prior work and scope

**Two upper constructions, one lower-bound question.** [Pullagurla](https://doi.org/10.5281/zenodo.24530819)
gives 34 as a lower bound over every field and 43 as an upper bound over the reals.
[Wang, Project B2](https://github.com/xiaowang52421/fast-subset-convolution/blob/aec132e98fe801f4296c41f1d2943cb068a14638/ProjectB2/Docs/novelty.md)
also gives the rational upper bound $(n+5)2^{n-2}$, including 36, 80, 176 and 384.
Wang explicitly leaves the four-label minimum open. Our [lower proof](../../lean/Proofs/GroupedFour.lean)
rules out 35 or fewer ordinary three-factor terms even with unrestricted linear forms on each axis.
Either rational construction then yields equality over $\mathbb Q$, $\mathbb R$ and $\mathbb C$.
The table lists supported bounds. It does not assert the strongest known lower bound at each size.

On 28 December 2026 the recorded UTC commit times were
[07:19 for Wang](https://github.com/xiaowang52421/fast-subset-convolution/commit/aec132e98fe801f4296c41f1d2943cb068a14638),
[14:42 for the lower proof](https://github.com/gen740/algorithm/commit/2e0dd52bb96f2d57993fe422787926a1170e3226) and
[15:33 for this upper construction](https://github.com/gen740/algorithm/commit/4e384dc8a0912e5f90ec7f06c62406e24a65b886).
These are repository timestamps. We claim no priority for the product count, the general formula or the proof.

### Comparing the certificates

For an optional comparison, download Wang's [unmodified JSON](https://raw.githubusercontent.com/xiaowang52421/fast-subset-convolution/aec132e98fe801f4296c41f1d2943cb068a14638/ProjectB2/certificates/W4-rank36.json)
separately and run `python3 -BS compare.py /path/to/W4-rank36.json`. The [checker](compare.py)
pins the file by SHA-256 and complements its third mask. After clearing denominators
(768 there, 48 here), both tables give exactly 81 unit coefficients and 4,015 zeros
upon division. Scaling alone says little about the algorithms.

This construction contains one term in which all three vectors have support size one.
Wang's contains none. This count survives term, axis and coordinate permutations and
nonzero rescalings. The two lists therefore differ even allowing these operations.
Equivalence under general basis changes remains untested.

### Other comparisons

* [Björklund, Husfeldt, Kaski and Koivisto](https://arxiv.org/abs/cs/0611101) give fast subset convolution over rings. Our cost isolates ordered nonscalar products and permits rational linear maps.
* [Zuiddam, Theorem 11 and Table 2](https://arxiv.org/pdf/1504.05597#page=7) gives lower bounds for the grouped tensor, including 33 for four labels. The [lower proof](../../lean/Proofs/GroupedFour.lean) establishes 36 for the grouped problem.
* [Canino, Casarotti and Santarsiero, Theorem 1.1](https://arxiv.org/pdf/2512.05828#page=2) gives $(n+2)2^{n-1}$ terms for three-leg inputs before regrouping. Regrouping is a valid upper bound here. The reverse implication fails. A rank-one form on a grouped axis can mix the labels arbitrarily. The [partially symmetric problem](https://github.com/ajt60gaibb/OpenProblemsInNLA/blob/main/tensor-computations/TR-29/README.md) asks a different question.
* The analytic construction and evidence search were LLM-assisted. The subsequent two-state fit learned its transition tables using only sizes two and three. The model class and linear decoder were designed with this family in mind. The transfer test measures synthesis within that class.

## Reproduction

From this directory run

```sh
python3 -B -S check.py 7
python3 -B -S lean.py 4 | diff - Grouped4.lean
lean -j2 Grouped4.lean
```

The first check expands every entry including zeros with a separating integer encoding. It also evaluates ordered $2\times2$ matrix blocks. The Lean 4.35 file checks all 16 scaled product identities in a general ring. For the lower bound follow the [Lean build instructions](../../lean/README.md) and check `W4Review.grouped_four_lower`. The upper identities here run separately from the main Lean project and its axiom counts. The upper and lower files are checked separately. The executable search and fitted coordinates are separate development experiments. This archive uses the closed-form plan only.

## Reproduction record

Local research snapshot of 28 December 2026, Algobnn revision `ee9877c08`. The formulas, checks and proof files here are original project work. References above give the external hypotheses and competing results. The independent lower proof matches the partition tensor after complementing the output. The 36-product plan comes from local revision `49b7f19`. Its proof uses only Lean Std.
