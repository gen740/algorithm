# Prior work and open questions

[Studies](README.md) · [Lean coverage](lean/README.md)

Initial assessment on 28 December 2026. [Selected updates](#prior-art-recheck) on 29 December. A proof establishes a mathematical claim. Establishing priority requires a separate literature comparison, including equivalent formulations and immediate consequences of known results.

## One direction outside a sign span

[Exact comparison](bilinear-complexity/one-direction/README.md) for a constructed family. Subspace rank, low-rank basis search, temporary increases in program length and the commutator bound all have [precedents](bilinear-complexity/one-direction/README.md#comparison-and-provenance). The candidate contribution is the explicit pair of nested spaces with sharp prices. No priority claim.

## Integral maps over three fields

[Classification](bilinear-complexity/moment-ranks/README.md) with [comparisons](bilinear-complexity/moment-ranks/README.md#comparison-and-provenance). The dense triangle ranks over the rationals and reals were already [in this repository](bilinear-complexity/triangle-moments/README.md). The table distinguishes ordinary rank from quadrature restricted to point evaluation. Priority remains open.

## Triangle with two extra directions

[Ordinary ranks and forced lines](tensor-rank/triangle-plus-two/README.md). The ternary remainder is [Banchi's imaginary triangle](https://arxiv.org/pdf/1409.8447#page=13). The additional step is to force that remainder inside every putative eight-term ordinary decomposition of the six-variable tensor. [Related results and scope](tensor-rank/triangle-plus-two/README.md#comparison-and-provenance). Priority remains open.

## Trace cubics on bipartite graphs

[The matching criterion](tensor-rank/graph-cubic/proof.md) excludes equality at $n+2m$ whenever two edges meet. The one-edge identity is known. For the [four-cycle](tensor-rank/graph-cubic/cycle.md) the lower bound 13 meets a rational construction. We found no earlier exact rank for this restriction in the [literature check](tensor-rank/graph-cubic/prior-art.md). Priority remains open.

## Balanced complete multipartite graphs

[Høgemo, Paul and Telle](https://arxiv.org/abs/2008.03061) already give the factorized construction on the complement and cover copies of a bipartite component. Our [proof](hierarchical-clustering/balanced/proof.md) derives the optimum for all equal part sizes, characterizes every optimal binary tree and counts the ties. [Comparison and limits of the search](hierarchical-clustering/balanced/prior-art.md).

## Skew little Coppersmith–Winograd tensor

The [ordinary rank formula](tensor-rank/skew-cw/README.md) concerns a known alternating tensor. Earlier border-rank results, the full exterior product and the 14-product batched cross product answer different questions. The [comparison](tensor-rank/skew-cw/prior-art.md) includes the splitting theorem used in the proof. No earlier general ordinary rank formula was found in this search. Priority remains open.

## Matrix products sharing their half-trace

The [weighted rank theorem](bilinear-complexity/shared-trace/proof.md) concerns a common scalar coordinate and one combined scalar output. The upper bound shares a term in [Strassen’s seven-product formula](https://doi.org/10.1007/BF02165411). The lower bound uses the ranks of slices at intersections of the first-factor hyperplanes. Priority for the general formula has not been established.

## Prior-art recheck

On 29 December 2026 we compared papers, preprints, public code, repository issues and Zenodo deposits. The [known results index](known-results/README.md) records prior examples and separates established counts from other claims in the same studies.

* **Alternating matrix times vector.** The seventeen sizes from 4 through 20 reproduce one known formula. [Details and references](known-results/exterior/README.md).
* **Subset convolution.** Wang reports the same product count for every positive size. The [four-label comparison](automatic-differentiation/grouped-powers/README.md#comparing-the-certificates) distinguishes two decompositions. The separate [lower proof](lean/Proofs/GroupedFour.lean) establishes optimality at four labels. We found no matching earlier lower proof in this search.
* **Zarankiewicz numbers.** A 21 × 24 binary matrix with 212 ones and no all-ones 3 × 3 submatrix already appears in [InfinitySpeed's 8 December report](https://github.com/jasondavies/zarankiewicz-numbers/issues/2) with a [checkable witness](https://github.com/InfinitySpeed/mathematical-results/tree/main/graph-theory/extremal-graphs/zarankiewicz/21x24). Deleting a row of weight 9 from [Son Le's 22 × 24 construction](https://github.com/jasondavies/zarankiewicz-numbers/issues/4) also yields 212. The [210 in the comparison table](https://github.com/jasondavies/zarankiewicz-numbers/tree/7c38abbb38916daac5fc681665ef39b7759e0b0e#bounds-under-investigation) misses both routes. The [two archived examples](known-results/rectangle-21-24/README.md) attain the known count with different row weights.

For the following results we found no equal or better external construction in the same model during this review. Each comparison is limited to the stated sources.

* [Determinants](discoveries/determinant/README.md) use one independent factor per row in characteristic zero. The reference is [Ju, Choi and Kim, Theorem 1.1](https://arxiv.org/pdf/2610.18394#page=2). We count the underlying decomposition and its Waring consequence together.
* [Plurality](discoveries/plurality/README.md) asks for a representative of the unique largest colour or a tie. For 4k+2 balls with k ≥ 2 the construction attains the lower endpoint of [Gerbner, Lenger and Vizer, Theorem 3(i)](https://arxiv.org/pdf/1708.05864#page=4). Recovering the entire partition is a different problem.
* [Hamming queries](discoveries/hamming/README.md) improve seven entries relative to the [fixed composition baseline](discoveries/hamming/queries/capacity.tsv) using one additional component size. Compare with [Cohen's table](https://github.com/shmulc8/crack-the-test/blob/main/experiments/finite-bounds/bounds.csv). The question count excludes a final guess.
* [Selecting six of fourteen](discoveries/selection/README.md) allows arbitrary order on the six designated wires. The 33-comparator witness narrows [Oliveira's interval](https://arxiv.org/pdf/2612.27521#page=8) to 32–33.
* [Sorting 224 and 256 inputs](sorting-network/grid/README.md) saves 34, 22 and 6 comparators against the specified depth-matched entries. With a looser depth cap there are already smaller circuits.

## Claims worth comparing

| Study | Specific result | Boundary |
|---|---|---|
| [Adaptive comparison sorting](comparison-sorting/eleven/README.md) | At 11 keys the minimum total is 1,011,271,936, rising to 1,011,283,712 at optimal height 26 | [Knuth’s question and earlier work](comparison-sorting/eleven/prior-art.md). Both objectives are simultaneously attainable through 10. The 11-key separation is a computer-assisted result. Priority unresolved |
| [Twelve-key histograms](comparison-sorting/twelve/README.md) | Minimum mean 13,852,146,688 / 12! and the complete set of 325,090,304 optimal depth histograms | [Wells and related work](comparison-sorting/twelve/prior-art.md). Worst case 30 was known. No earlier matching mean or histogram classification located. Priority unresolved |
| [Signed shuffle of two pairs](bilinear-complexity/signed-shuffle/README.md) | All-size signed border rank, strict exact-rank gap for at least two letters, 287–290 products at five | [Known structure, unsigned interpolation and Koszul isomorphism](bilinear-complexity/signed-shuffle/prior-art.md). The 11-product reference at two letters was internal. Priority unresolved |
| [Word shuffle modulo rotations](bilinear-complexity/cyclic-shuffle/README.md) | Bilinear rank 13 for three letters and 29 for four | The 14-product baseline was internal. The four-letter proof uses the [known nine-product alternating map](known-results/exterior/README.md). Priority for these projected maps is unresolved |
| [Ordered carries](boolean-circuits/ordered-carries/README.md) | Fewer U2 gates for 49 majority and 38 sorting widths in a [fixed table](https://github.com/alexanderskulikov/boolean-circuits/blob/a004207d31db607a0eda4fd0005268762c372e14/README.md#sizes) | Reuses known networks. The 49 include 28 widths already improved without passing order. No priority claim |
| [Real-operation transforms](fft/flops/README.md) | 1,140 → 1,128 at complex size 64 | Finite counts against a specific implementation. No CPU or asymptotic claim |
| [Contact extension](discoveries/contact/README.md) | Degree coverage for 14–20 products | Uses a published center. Lower bounds only, no record claim |
| [Determinant](discoveries/determinant/README.md) | 168, 737, 3,479 and 17,903 terms for orders 6–9 | Separate row factors. Higher counts use a constructive argument |
| [Odd slices](discoveries/odd-slices/README.md) | One below the classical bound for odd complex cubes of side ≥ 5 | Proposed proof, finite examples only |
| [Plurality](discoveries/plurality/README.md) | 3k triple questions at 4k+2 balls for k ≥ 2 | Uses a published lower bound and computer-assisted endgames |
| [Hamming](discoveries/hamming/README.md) | 30 bits in 15 questions | Several consequences of a common 7-by-17 seed |
| [Selection](discoveries/selection/README.md) | 33 comparisons for the largest six of fourteen | A 32-comparison solution is not excluded |
| [Shared blocks](matrix-multiplication/shared-blocks/README.md) | 42 shapes below cited counts | Six overlap the previous archive. No global priority claim |
| [Cubic jets](automatic-differentiation/cubic-jets/README.md) | Matching lower bound for two and three variables | Upper construction follows classical interpolation. Written proof pending review |
| [Four directions](automatic-differentiation/four/README.md) | Symmetric 40-term and denominator-eight ordered decompositions | [Lower bound 36](lean/Proofs/GroupedFour.lean) for ordinary grouped rank. [Wang and this archive both attain 36](automatic-differentiation/grouped-powers/README.md#prior-work-and-scope) |
| [Forest](automatic-differentiation/forest/README.md) | Exact count with independent inputs, isolates and edges | Substitution is known. Fourteen examples were selected retrospectively and include axis swaps |
| [Dense XOR](convolution/dense-xor/README.md) | Missing-coordinate criterion and five omissions per axis at 16 | Ordinary rank uses splitting. Border rank uses a skew flattening and finite tests |
| [Low-rank basis](bilinear-complexity/slice-bases/README.md) | 281 checks and detection of a shared block reducing ten to nine | [Greedy selection and rank nine are known](bilinear-complexity/slice-bases/prior-art.md). Recognition procedure needs comparison |
| [One puncture](convolution/punctured-xor/README.md) | Dimension-independent rank and six integer examples | [Commutation and padding imply the rank](bilinear-complexity/slice-bases/prior-art.md). Integer minima open |
| [Negacyclic](convolution/wrap-three/README.md) | [Exact scale condition](lean/Proofs/Wrap.lean) for four versus five products | Short consequence of field bounds and explicit plans |
| [Rectangles](matrix-multiplication/catalogue/README.md) | 55 direct improvements, seven below rational comparison | Uses earlier components and dated baselines |
| [Sorting](sorting-network/README.md) | 28 circuits at 23 widths and two conditional optima at 100 | Repeated components. No global optimality claim |
| [Walsh](fft/partial-walsh/README.md) | Reuse across an eight-point boundary | Local Lean identity and [exact 1,024-point matrix checks](fft/reflect-fft/check.py). |
| [Scaled Reflect](fft/scaled-reflect/README.md) | Rescale individual wires to reduce the number of fused products | Variant of Reflect. The lower bound is restricted to its original wire directions. No priority claim. |
| [Reflect](fft/README.md) | Complex leading coefficient 7/3 with unit-cost FMA | [Previously published construction](https://github.com/gen740/fft). No claim of minimality. |
| [Typed overlap](convolution/typed-match/README.md) | Minimum maximum code seven under 67 predicates | Shared positive codes, blank zero. 63 variants of one test |
| [Folded corners](convolution/folded-patch/README.md) | Eight versus nine for the same outputs | Application of the shared-square result |
| [Higher derivatives](automatic-differentiation/higher-jets/README.md) | [Exact minimum](lean/Proofs/JetsAny.lean) with selected highest-order inputs | [Known interpolation and substitution](automatic-differentiation/higher-jets/prior-art.md). [Full-input exception](lean/Proofs/FullLine.lean) |
| [Partial Hessian](automatic-differentiation/higher-jets/proof.md) | [One extra product](lean/Proofs/Hessian.lean) when all pairs but only some diagonals remain | [Complex full case follows from earlier bounds](automatic-differentiation/higher-jets/prior-art.md) |
| [Mixed pairs](automatic-differentiation/mixed-jets/README.md) | [Exact with independent input masks](lean/Proofs/JetUpper.lean) | [Known sign construction and three-direction lower bound](automatic-differentiation/mixed-jets/prior-art.md) |
| [Differentiated filter](convolution/four-tap/README.md) | Seven-product filter combined with five-product affine map | 21–35. Minimum and priority open |
| [Coefficient constraints](bilinear-complexity/README.md) | Necessary primes, scales, weights and obstructions | See the distinctions below |

## Unavoidable denominators

For $x_i^2=D$, keep the inputs fixed and return every coefficient in D. Counting only products of left and right forms gives the following minima.

| Variables | Rational minimum | Required denominator primes |
|---:|---:|---|
| 2 | 8 | 2, 3 |
| 3 | 20 | 2, 3, 5 |
| 4 | 48 | 2, 3, 5, 7 |

For two variables an integer eight-product circuit at scale d exists exactly when [twelve divides d](lean/Proofs/Scale.lean). The [modulo-four argument](bilinear-complexity/shared-square/field-audit.md#why-scale-six-fails) distinguishes six from twelve. For $h\ge2$ the target $(h+2)2^{h-1}$ needs precisely the primes through $2h-1$ available in the localization. Rational rank follows from interpolation. Necessity examines all rank-one directions after reduction. [Lean](lean/Proofs/SmallFields.lean) settles the two-variable denominator condition. Higher dimensions rely in part on written arguments.

[Construction](bilinear-complexity/shared-square/) · [Prior art](bilinear-complexity/shared-square/prior-art.md) · [Field proof](bilinear-complexity/shared-square/field-audit.md) · [Formal lower bound](lean/Proofs/OutputBound.lean)

## Weight placement

At length four two of eighteen permutations of the derivative weights permit seven products. Sixteen require eight according to the [length-four lower bound](bilinear-complexity/weighted-triangle/README.md#length-four-lower-bound). General equality at $2n-1$ requires separation $w_{ij}=x_i y_j z_{i+j}$ for nonzero weights. Lean checks separation, the general lower bound, interpolation, a one-entry correction and the length-four upper bound. The strict gap remains a written proof.

[Comparison](bilinear-complexity/weighted-triangle/README.md#prior-work-and-verification) · [Data](bilinear-complexity/weighted-triangle/stress.tsv) · [Construction](lean/Proofs/Interpolation.lean)

## Limits of observation

When $x^8=1$ in characteristic three, every observation satisfies $w^9=w$. Dyadic reconstruction cannot distinguish the ninth coefficient. Ten of 77 quotient settings fail. Null polynomials and Chinese remaindering are known. The two length criteria warrant comparison beyond the formal example.

[Lengths](bilinear-complexity/quotient-observations/README.md#failing-lengths) · [Replay](bilinear-complexity/quotient-observations/README.md#replay-and-prior-work) · [Lean](lean/Proofs/Observations.lean)

## Integer coefficients

Of all 6,561 ternary tables, raising permitted magnitude from one to two takes 896 from three products to two and 144 from four to three. Lean covers finite counts and examples. The unrestricted integer classification also uses written Smith reduction and pencil arguments. [Squaring the tables](bilinear-complexity/dyadic-square/) instead changes 1,024 costs under denominator restrictions.

[Witnesses](bilinear-complexity/integer-cube/README.md#two-witness-families) · [Prior work](bilinear-complexity/integer-cube/README.md#verification-and-prior-work) · [Counts](lean/Proofs/Cubes.lean)

## Application of a known identity

[Seven-product hyper-dual multiplication](automatic-differentiation/hyper-dual/) uses known mathematics. Compare its ordered matrix implementation, scaling and cancellation handling with other AD implementations. A CPU win alone does not establish priority.

[Five and seven minima](lean/Proofs/Optimal.lean) · [Measurements](automatic-differentiation/hyper-dual/measurements.md) · [Failure cases](automatic-differentiation/hyper-dual/stability.md) · [Home](README.md)
