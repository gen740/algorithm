# Algorithm studies

**Public disclosure and priority.** One purpose of this repository is to document our contributions for future questions of scientific priority. To cite a result, link to the earliest public version that contains the specific construction and its supporting evidence. Later refinements have their own history. A commit date alone cannot establish first public disclosure or worldwide priority. We welcome references to earlier or equivalent work in [the prior-work notes](NOVELTY.md).

This archive pairs algorithms with the data and proofs needed to check their cost. Start with the [74 matrix shapes](matrix-multiplication/catalogue/README.md) or the [28 sorting networks](sorting-network/README.md). Each row below links to a worked example and its evidence.

[Matrix products](matrix-multiplication/README.md) · [Differentiation](automatic-differentiation/README.md) · [Sorting networks](sorting-network/README.md) · [Comparison sorting](comparison-sorting/eleven/README.md) · [Convolution](convolution/README.md) · [FFT](fft/README.md) · [FFT FLOPs](fft/flops/README.md) · [Bilinear complexity](bilinear-complexity/README.md)

[**Known results — no new bound claimed**](known-results/README.md) · [Prior work and open questions](NOVELTY.md) · [Licensing](LICENSE) · [Third-party schedules](matrix-multiplication/catalogue/NOTICE.md) · [CPU measurements](benchmarks/README.md) · [Lean coverage](lean/README.md)

**Reading the claims.** A construction gives an upper bound. A minimum also requires a matching lower bound under the stated rules. Comparisons use the indicated versions, including preprints, with [selected updates on 29 December 2026](NOVELTY.md#prior-art-recheck). They establish neither priority nor a current leaderboard position.

[Nine studies and their verification instructions](discoveries/README.md) cover Fourier and cosine circuits, polynomial degree coverage, determinant rank, odd cubic tensors, plurality, Hamming distance, selection, matrix products and Taylor expansions.

The known results archive includes [two matrices with 212 ones](known-results/rectangle-21-24/README.md) and [the optimal alternating matrix–vector product](known-results/exterior/README.md), with their proofs or checkers.

## Certificates and proof notes

| Problem | Result | Scope |
|---|---|---|
| [Graph trace cubics](tensor-rank/graph-cubic/README.md) | Rank $n+2m$ exactly for matchings. **13 products** on the four-cycle | [Ordinary rank proof](tensor-rank/graph-cubic/proof.md) and [rational identities](tensor-rank/graph-cubic/cycle.md) |
| [Matrix products sharing a half-trace](bilinear-complexity/shared-trace/README.md) | Exact rank $6m+1$ for the standard weights and $6m$ at one exceptional coefficient | [General proof](bilinear-complexity/shared-trace/proof.md) over the rationals, reals and complex numbers · [Coefficient checks](bilinear-complexity/shared-trace/check.py) |
| [Skew little Coppersmith–Winograd tensor](tensor-rank/skew-cw/README.md) | Ordinary rank $\lceil 7q/3\rceil$ for positive even $q$. Three determinants with one shared coordinate take **14** terms | [Proof](tensor-rank/skew-cw/proof.md) in characteristic other than two. [Earlier border ranks and batching](tensor-rank/skew-cw/prior-art.md) |
| [Knuth’s question on simultaneous optimality](comparison-sorting/eleven/README.md) | **11 keys** give the first counterexample. Capping the worst case at 26 raises the minimum total by **11,776** over all 11! orders | Adaptive comparison trees. [Lean proof of separation](comparison-sorting/eleven/lean/README.md) · [C++ checks](comparison-sorting/eleven/proof.md) · [Prior work](comparison-sorting/eleven/prior-art.md) |
| [Twelve-key comparison sorting](comparison-sorting/twelve/README.md) | **13,852,146,688** comparisons over all 12! orders. Exactly **325,090,304** optimal depth histograms | [Proof](comparison-sorting/twelve/proof.md) and [replay](comparison-sorting/twelve/check.py). Both height 30 and height 31 attain the minimum mean |
| [Signed shuffle of two pairs](bilinear-complexity/signed-shuffle/README.md) | **10, 42, 121** products for 2, 3, 4 letters. **287–290** for 5 | Border rank $n^2(5n^2+7)/12$ for every alphabet. Strict exact-rank gap for $n\ge2$ |
| [Word shuffle modulo rotations](bilinear-complexity/cyclic-shuffle/README.md) | **13 products for 3 letters and 29 for 4** | Inserting one letter into an ordered pair. Exact bilinear ranks in characteristic zero |
| [Ordered carries](boolean-circuits/ordered-carries/README.md) | At 50 inputs, strict majority **307 → 298** and bit sorting **406 → 401** | U2 gates vs a fixed table. Includes [published terminal networks](known-results/README.md#known-parts-of-other-studies) |
| [Cayley–Dickson products](bilinear-complexity/cayley-dickson/README.md) | **86, 237, 705, 1,803** products at 16, 32, 64, 128 components | Uniform construction with leading term $(45/16)N\log_2 N$ in bilinear products |
| [Recognizing a repeated signed product](bilinear-complexity/cayley-dickson/recovery.md) | Exact local ranks **6, 12, 24, 48** at widths 4, 8, 16, 32 | Independent permutations and signs on the three ports |
| [Ten-qubit graph states](tensor-rank/graph-phases/README.md) | Shorter decompositions for 751 catalogue intervals, 400 exact ranks from cuts and [23 further reductions](tensor-rank/graph-phases/README.md#a-second-split-shortens-23-more-sums) | Complex tensor rank, checked by integer expansion |
| [Fourth grouped W power](automatic-differentiation/grouped-powers/free_challenge/W4.md) | A written proof excluding 35 products | Complements the [Lean proof](lean/Proofs/GroupedFour.lean) and the [36-term identity](automatic-differentiation/grouped-powers/README.md) |

## Matrix multiplication and automatic differentiation

The first four rows count scalar products inside a matrix multiplication. Later rows count products of whole matrices. Linear transformations and rounding matter for runtime and accuracy.

| Study | Result | What the evidence adds | Comparison |
|---|---|---|---|
| [Unequal blocks](matrix-multiplication/unequal/README.md) | **2,916 → 2,876** at 8×32×19 | Ordered integer coefficients | [Release 15](https://github.com/avivorly/matmul-explicit-schemes/blob/5409bc96ac7af970e59cacd66c7bc1a17c6e843f/r15/8x19x32-r2916.json) |
| [Shared blocks](matrix-multiplication/shared-blocks/README.md) | **1,520 → 1,494** at 11×14×16 | 42 shapes, 44 formulas | [Comparison](matrix-multiplication/shared-blocks/NOTICE.md) |
| [74 rectangular shapes](matrix-multiplication/catalogue/README.md) | 55 direct improvements and 19 derived shapes | Seven also beat the rational baseline. At 10×15×16 the count falls from 1,482 to 1,464. [All coefficients](matrix-multiplication/catalogue/check.py) | [Perminov](https://arxiv.org/abs/2606.02480) · [Update](https://github.com/dronperminov/FastMatrixMultiplication/blob/acc86862eef69fc63df4fdbf93be3dc3d5bf0b0c/docs/ranks.md) · [Further report](https://github.com/dronperminov/FastMatrixMultiplication/issues/39) |
| [2×7×13](matrix-multiplication/2x7x13/README.md) | **139 → 138** | Beats both cited integer and rational bounds. [26 outputs](lean/Proofs/Matrix.lean). Minimum open | [Perminov](https://arxiv.org/abs/2606.02480) · [Snapshot](https://github.com/dronperminov/FastMatrixMultiplication/blob/441aea55ff2aad364cc2cee7e0d1d77012af6bd6/docs/ranks.md) |
| [Cubic matrix polynomials](matrix-multiplication/cubic-polynomial/README.md) | All seven coefficients in **16 → 7** | Known interpolation applied to a [shared plan](matrix-multiplication/cubic-polynomial/products.json). 38.88 → 24.23 ms at 768, slower at 256 | [Hyun et al.](https://arxiv.org/pdf/1905.04356#page=2) · [Nanniyur and Jayanti](https://arxiv.org/abs/2603.14038) |
| [Multicomplex products](matrix-multiplication/multicomplex/README.md) | Three imaginary units, **27 → 12** | Known decomposition recovered from a two-branch rule. [General count](lean/Proofs/Recursive.lean) | [Courchesne and Tremblay](https://arxiv.org/abs/2405.04683) |
| [Complete cubic jets](automatic-differentiation/cubic-jets/README.md) | **22 and 50** products | Two and three variables, full inputs. Written lower bound and finite checks | [Prior work](automatic-differentiation/cubic-jets/README.md#public-comparison) |
| [Higher jets](automatic-differentiation/higher-jets/README.md) | Three variables, affine left and full cubic right, 20 outputs in **50 → 30** | [Exact under degree and support conditions](lean/Proofs/JetsAny.lean). [Full cubic counterexample](lean/Proofs/FullLine.lean) · [Scope](automatic-differentiation/higher-jets/prior-art.md) | [van der Hoeven and Lecerf §5.2](https://www.texmacs.org/joris/sparsemult/sparsemult_bis.pdf#page=15) · [Substitution](https://arxiv.org/abs/1504.03732) |
| [Hessian and partial outputs](automatic-differentiation/higher-jets/proof.md) | Twelve variables, **325 → 247** | [Two exact mask families](lean/Proofs/Hessian.lean). The last diagonal can be free. [One-product gap](automatic-differentiation/higher-jets/prior-art.md) | [Bläser via Zuiddam](https://arxiv.org/abs/1504.05597) · [Liu](https://hexagonmath.org/2611.01113v1) |
| [All distinct pairs](automatic-differentiation/mixed-jets/README.md) | Twelve directions, **157 → 80** affine or **289 → 212** full | [Independent left and right masks](lean/Proofs/JetUpper.lean). Each extra mixed input costs one. [Scope](automatic-differentiation/mixed-jets/prior-art.md) | [Liu](https://hexagonmath.org/2611.01113v1) · [Bläser](https://arxiv.org/abs/1504.05597) |
| [Two directions](automatic-differentiation/hyper-dual/README.md) | Value, slopes and mixed term in **9 → 7** | Known identity. [Matched BLAS](automatic-differentiation/hyper-dual/measurements.md) and [instability](automatic-differentiation/hyper-dual/stability.md) | [Yu et al.](https://arxiv.org/abs/0910.0986) · [Park and Kim](https://doi.org/10.3390/math13243909) |
| [Affine inputs](automatic-differentiation/affine-hyper-dual/README.md) | **7 → 5** | Both mixed inputs vanish. [Four impossible over the rationals](lean/Proofs/Optimal.lean) | [Park and Kim](https://doi.org/10.3390/math13243909) |
| [Fourth derivatives and W states](automatic-differentiation/grouped-powers/README.md) | **81 → 36** | [Lower bound 36](lean/Proofs/GroupedFour.lean) and [36 products](automatic-differentiation/grouped-powers/Grouped4.lean). Exact over ℚ, ℝ and ℂ | [Pullagurla](https://doi.org/10.5281/zenodo.24530819) · [Wang also reaches 36](automatic-differentiation/grouped-powers/README.md#prior-work-and-scope) |
| [Pairs forming forests](automatic-differentiation/forest/README.md) | Fourteen tables, **235 → 188** | Two pivots per edge. [Eleven certified minima](lean/Proofs/ForestData.lean). Triangle exception | [Substitution](https://arxiv.org/abs/1504.03732) · [Bläser](https://arxiv.org/abs/1504.05597) |
| [Three directions](automatic-differentiation/triple-dual/README.md) | Eight outputs in **27 → 16** | Known rank. [Ordered rational plan](lean/Proofs/Triple.lean) | [Zuiddam](https://arxiv.org/abs/1504.05597) · [Canino et al.](https://arxiv.org/abs/2512.05828) |

## Sorting and signal processing

[Sorting catalogue](sorting-network/README.md) covers 23 widths. Depth is the longest dependency path. Reducing the comparator count can increase depth.

| Study | Result | Evidence and limits | Comparison |
|---|---|---|---|
| [35 and 36 inputs](sorting-network/shallow/README.md) | Depth 15, **234 → 226** and **243 → 240** | All inputs. No proper subsequence works at 36 | [Akiba, Table 1](https://hexagonmath.org/2612.05752v1) |
| [49 inputs](sorting-network/shallow/README.md) | Depth 18, **387 → 375 → 374** | One below the later release. No proper subsequence works | [Akiba](https://hexagonmath.org/2612.05752v1) · [Pursley](https://doi.org/10.5281/zenodo.25575446) |
| [100 inputs](sorting-network/100-input/README.md) | 1,031 / 32 → **1,025 / 28** or **1,029 / 26** | 97 optimal for a fixed prefix. All 35 reachable states at a 12-wire join. [Lean](lean/README.md) | [SortForge](https://github.com/sortforge/sortforge/blob/ee56ffc54d3c01e831dd446a7a3c6887c7933ec9/records/sorting/README.md) · [Akiba](https://hexagonmath.org/2612.05751v1) |
| [Expected swaps](sorting-network/100-input/swaps.md) | **27.52% and 30.23% fewer** | Exact under input relabeling for uniform distinct permutations. Same size and depth | [Dobbelaere](https://bertdobbelaere.github.io/sorting_networks_avgswaps.html) |
| [112–4,096 inputs](sorting-network/large/README.md) | 192 keeps 2,527 comparators at 37 rather than 40 layers. At 4,096 save 20 and 7 | Also two below the earlier 37-layer construction at 192. Tradeoffs at 761, 768 and 1,536 | [SortForge](https://github.com/sortforge/sortforge/blob/ee56ffc54d3c01e831dd446a7a3c6887c7933ec9/records/sorting/README.md) · [Akiba](https://hexagonmath.org/2612.05751v1) |
| [224 and 256 inputs](sorting-network/grid/README.md) | **3,103 / 38**, **3,629 / 36** and **3,649 / 35** | Save 34, 22 and 6 comparisons at fixed depth. [Exact checks](sorting-network/grid/check.py) | [SortForge](https://github.com/sortforge/sortforge/blob/ee56ffc54d3c01e831dd446a7a3c6887c7933ec9/records/sorting/README.md) · [Pursley](https://github.com/brianpursley/sorting-networks/blob/v1.3.0/README.md) |
| [16,384–524,288 inputs](sorting-network/large/README.md) | Largest **43,848,909 / 212** | Saves 1,566 and 3. Repeating the 2,048 improvement down 256 columns accounts for 1,536 | [Young Merge](https://doi.org/10.5281/zenodo.25304469) · [Akiba](https://hexagonmath.org/2612.05751v1) |
| [One convolution for typed overlaps](convolution/typed-match/README.md) | Preserve 67 predicates with maximum input code **19 → 7** | [Six collides](lean/Proofs/TypedMatch.lean). With minimum cost and ties at lengths 1–4 the optima are 7, 12, 18, 19 | [Predicates](convolution/typed-match/joint.tsv) · [Bringmann et al.](https://doi.org/10.1137/1.9781611977073.119) |
| [Folded 2×2 patch](convolution/folded-patch/README.md) | Eight outputs | [Minimum 9 over integers, 8 with division by 2 and 3](lean/Proofs/Patch.lean) | [Wang et al.](https://doi.org/10.3390/e27050506) |
| [Independent XOR masks](convolution/dense-xor/README.md) | Five arbitrary deletions per axis at 16 preserve border rank 16 | General condition and [8,764 checks](convolution/dense-xor/check.py). [Partial formalization](lean/Proofs/Dense.lean) | [Lovitz and Petrov](https://arxiv.org/abs/2103.15633) · [Koszul flattenings](https://arxiv.org/abs/2411.14344) |
| [Punctured XOR](convolution/punctured-xor/README.md) | Seven coordinates, **29 → 14 → 8** | [Exact for a missing nonzero point in dimension ≥2](lean/Proofs/Puncture.lean). Six division-free checks | [Landsberg and Michałek](https://arxiv.org/abs/1504.03732) |
| [Three-point negacyclic convolution](convolution/wrap-three/README.md) | Minimum 4 at nonzero integer scales divisible by 3, otherwise 5 | [Scale criterion](lean/Proofs/Wrap.lean). Rational construction known | [Winograd method](https://encyclopediaofmath.org/wiki/Winograd_small_convolution_algorithm) · [Ye and Lim](https://arxiv.org/abs/1601.00292) |
| [Four taps](convolution/four-tap/README.md) | Four positions with derivatives, **112 → 35** | [16 outputs](lean/Proofs/Mixed.lean), [lower bound 21](lean/Proofs/MixedBound.lean). Combines known filter with affine plan | [Lavin and Gray](https://arxiv.org/abs/1509.09308) · [Lohia](https://arxiv.org/abs/2512.18453) |
| [FFT FLOPs](fft/flops/README.md) | **162,920 → 162,540** at 4,096 complex points, FMA costs two | [Four policies](fft/flops/mixed.tsv) and [512-point circuit](fft/flops/fft512-mixed.json) | [faster-fft](https://github.com/illusion-pasture-program/faster-fft) |
| [Reflect FFT](fft/README.md) | **21,838 complex / 10,406 real** operations at 1,024 points with unit-cost FMA | [Exact generated matrices](fft/reflect-fft/check.py) and a [Lean complex circuit theorem](fft/reflect-fft/lean/fma/Indexed.lean) for every power of two | [Bridge](fft/reflect-fft/BRIDGE.md) · [Paper](fft/reflect-fft/paper/main.pdf) |
| [Scaled Reflect](fft/scaled-reflect/README.md) | 21,838 operations at 1,024 complex points with 1,320 fewer fused products | [Exact matrix](fft/scaled-reflect/rescale.py) and [fixed-direction bound](fft/scaled-reflect/directions.py) | [Reflect](fft/README.md) |
| [Walsh reuse](fft/partial-walsh/README.md) | At 1,024 save 16 real or 12 complex operations | [Eight-point identity](lean/Proofs/Walsh.lean) and [counts](lean/Proofs/FFT.lean). [Full 1,024-point matrices](fft/reflect-fft/check.py) | [Linzer and Feig](https://doi.org/10.1090/S0025-5718-1993-1159169-0) · [Bergach](https://arxiv.org/abs/2604.00567) |

## Product counts under coefficient constraints

| Study | Result | Evidence and limits | Comparison |
|---|---|---|---|
| [Low-rank bases](bilinear-complexity/slice-bases/README.md) | 89 improvements across 35 types among 281 tasks, **3,584 → 3,072** | [All 89 identities and 28 minima](lean/Proofs/SliceData.lean) on development data. [Context](bilinear-complexity/slice-bases/prior-art.md) | [Nakatsukasa et al.](https://arxiv.org/pdf/1503.08601#page=7) |
| [Permutations of three elements](bilinear-complexity/slice-bases/permutations.md) | **34 → 10 → 9** by extracting a shared 2×2 product | [Direct exclusion of eight](lean/Proofs/Relabel.lean). Known value, recognition from a table | [Pospelov](https://arxiv.org/pdf/1003.4679#page=9) |
| [Shared squares](bilinear-complexity/shared-square/README.md) | Recover all coefficients with restricted denominators | [Eight products require scale divisible by 12](lean/Proofs/Scale.lean). [Why six fails](bilinear-complexity/shared-square/field-audit.md#why-scale-six-fails). Twenty in three variables require 2, 3, 5. [General necessity](bilinear-complexity/shared-square/field-audit.md) · [Context](bilinear-complexity/shared-square/prior-art.md) | [Wang](https://arxiv.org/abs/2603.07280) |
| [Weighted convolution](bilinear-complexity/weighted-triangle/README.md) | Two of eighteen length-four cases admit seven | [Eight-product upper bound](lean/Proofs/Interpolation.lean) formalized. Written exclusion of seven in sixteen cases | [Gharahi and Lysikov](https://arxiv.org/abs/2211.00652) · [Josefsson](https://hexagonmath.org/2612.04416v1) |
| [Quotient observations](bilinear-complexity/quotient-observations/README.md) | Ten of 77 dyadic cases cannot recover the target | [Failing lengths](bilinear-complexity/quotient-observations/README.md#failing-lengths) for two relation families even with unlimited observations | [Al-Ezeh et al.](https://arxiv.org/abs/1910.00238) · [Werner](https://arxiv.org/abs/2608.25853) |
| [Integer 2×2×2 tables](bilinear-complexity/integer-cube/README.md) | Increasing the coefficient bound from one to two saves one product in **1,040** cases | [All 6,561](lean/Proofs/Cubes.lean). 896 drop from three to two, 144 from four to three | [Sumi et al.](https://arxiv.org/abs/1306.0708) · [Odagiri](https://hexagonmath.org/2612.08196v2) |
| [Squares of quadratic algebras](bilinear-complexity/dyadic-square/README.md) | Dyadic coefficients increase cost in **1,024** cases | Known lower-bound techniques. [Classification checks](lean/Proofs/Cubes.lean) | [Zuiddam](https://arxiv.org/abs/1504.05597) · [Wang](https://arxiv.org/abs/2603.07280) |

## Reproduce the checks

Run the study checks with Python 3.13+ and the standard library. The comparison-sorting check requires a C++20 compiler with 128-bit integers. The four full FFT matrix checks need substantial memory.

```sh
python3 -E -B -S check.py
```

Additional instructions cover [the 11-key optimality proof](comparison-sorting/eleven/README.md#reproduce-the-result), [the 12-key histogram proof](comparison-sorting/twelve/README.md#reproduce), [large sorting proofs](sorting-network/large/README.md#replay), [expected swaps](sorting-network/100-input/swaps.md#replay), [CPU measurements](benchmarks/README.md), [Lean build and audit](lean/README.md). Use the [template](TEMPLATE.md) when adding a study.
