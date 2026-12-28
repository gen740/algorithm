# Lean 4 verification

[Home](../README.md) · [Imports](Proofs.lean) · [Axiom audit](audit.py)

The main project checks **537 named theorems and lemmas**. Of these, 505 depend only on standard axioms and 32 also depend on native evaluation. Multiple lemmas support each result.

## Reproduce

From repository root with Lean 4.35.0 and Python 3.10+. The first build needs package downloads. The cache step accelerates compilation.

```sh
cd lean
python3 -E -B -S generate.py --prepare
lake exe cache get Mathlib.Algebra.GCDMonoid.IntegrallyClosed Mathlib.FieldTheory.SplittingField.Construction Mathlib.FieldTheory.Finite.Basic Mathlib.LinearAlgebra.Dimension.Constructions Mathlib.LinearAlgebra.Matrix.Rank Mathlib.LinearAlgebra.Vandermonde Mathlib.RingTheory.Polynomial.Basic Mathlib.Tactic.FinCases Mathlib.Tactic.LinearCombination Mathlib.Tactic.FieldSimp Mathlib.Tactic.NormNum Mathlib.Tactic.Ring Mathlib.Tactic.Positivity Mathlib.Tactic.Linarith Mathlib.Tactic.Module
lake build
python3 -E -B -S audit.py
```

`--prepare` expands five compressed `Sort*.lrat` certificates and compares generated Lean sources with regenerated content, including the [281 tables](../bilinear-complexity/slice-bases/tables.jsonl) and [SliceData](Proofs/SliceData.lean) and [SliceExtra](Proofs/SliceExtra.lean). Later use `--check` for a read-only check. After changing input data regenerate without an argument, inspect the diff and rerun build and audit. Large `decide +kernel` checks can take several minutes.

## Scope by result

Each bilinear product multiplies one left by one right linear form, with free linear reconstruction. Matrices remain whole. When n denotes the last index the length is n+1. Literature, priority, timings and floating-point accuracy are assessed separately.

| Result | Checked statement | Limit |
|---|---|---|
| Sorting | [Order.certified](Proofs/Order.lean) underlies sorting and conservation for [35](Proofs/Sort35.lean), [36](Proofs/Sort36.lean), [49](Proofs/Sort49.lean), [100 / 28](Proofs/Sort100.lean) and [100 / 26](Proofs/Sort100D26.lean). `size_depth`, `valid`, `wiring` and `noInversion` check the certificates | [20 larger networks](../sorting-network/large/README.md), deletions, fixed suffix and expected swap bounds use separate arguments |
| Walsh | [FFT](Proofs/FFT.lean) totals each 16-row table. [Walsh.correct and reuse](Proofs/Walsh.lean) check local identities, the real count formula against the table and 1,024 counts | [Generated Diamond programs at 1,024](../fft/reflect-fft/check.py) checked separately in Python. General recurrence outside this proof |
| Reflect (separate Lean build, excluded from the totals above) | [Indexed](../fft/reflect-fft/lean/fma/Indexed.lean) proves complex DFT outputs and exact cost for all powers of two | [Assumptions and generator checks](../fft/README.md) |
| [Catalogue](../matrix-multiplication/catalogue/README.md) | [Matrix](Proofs/Matrix.lean) verifies 26 outputs at 2×7×13, 138 multiplications and 724 additions/subtractions | Other 73 shapes and SLP extractor |
| [Bases](../bilinear-complexity/slice-bases/README.md) | [Slice](Proofs/Slice.lean), [SliceData](Proofs/SliceData.lean) and [SliceExtra](Proofs/SliceExtra.lean) certify 89 plans, 28 minima and six integer constructions | Extraction, search and other minima |
| [Permutations](../bilinear-complexity/slice-bases/permutations.md) | [ThreeTerms](Proofs/ThreeTerms.lean), [BlockBound](Proofs/BlockBound.lean) and [Relabel.minimum](Proofs/Relabel.lean) prove nine optimal over the rationals | Discovery and necessity of scale six |
| [Punctured XOR](../convolution/punctured-xor/README.md) | [Hole](Proofs/Hole.lean) and [Puncture.minimum](Proofs/Puncture.lean) prove seven-coordinate and general nonzero puncture results for d ≥ 2 | General interval method and integer minima |
| [Negacyclic](../convolution/wrap-three/README.md) | [Wrap.minimum](Proofs/Wrap.lean) covers every nonzero integer scale | Other lengths |
| Quadratic squares | [Algebra](Proofs/Algebra.lean) discriminant and dyadic formula, [Cubes](Proofs/Cubes.lean) unit conditions and counts for 6,561 | Full basis changes and ring-specific rank bounds |
| Hyper-dual | [Optimal.seven](Proofs/Optimal.lean) over rationals, [Seven](Proofs/Seven.lean) and [Centered](Proofs/Centered.lean) at unit scale, [Algebra](Proofs/Algebra.lean) scaled identities and cost difference with square threshold seven | Numerical and implementation behavior |
| Cubic | [Cubic](Proofs/Cubic.lean) all seven outputs and [Rank.sevenLower](Proofs/Rank.lean) | Full Taylor translation |
| Multicomplex | [Recursive](Proofs/Recursive.lean) general recurrence and counts, [Multi3](Proofs/Multi3.lean) and smaller expansions | Python generator equivalence |
| [Higher jets](../automatic-differentiation/higher-jets/README.md) | [TopPeel](Proofs/TopPeel.lean), [TopRank](Proofs/TopRank.lean), [JetsAny.minimum](Proofs/JetsAny.lean) and [FullLine.cubic](Proofs/FullLine.lean) cover the positive-degree split, full univariate case and exception | Unrestricted multivariate case |
| [Partial Hessians](../automatic-differentiation/higher-jets/proof.md) | [Hessian](Proofs/Hessian.lean) lower bound and attainment with all diagonals or all pairs | Arbitrary masks |
| [Distinct pairs](../automatic-differentiation/mixed-jets/README.md) | [Jet](Proofs/Jet.lean) specifies coefficients. [JetLower](Proofs/JetLower.lean) applies over every field. [JetUpper.minimum](Proofs/JetUpper.lean) handles positive d and independent masks outside characteristic two | Characteristic-two construction and analytic product rule |
| Affine | [Optimal.five](Proofs/Optimal.lean) over rationals and [Affine](Proofs/Affine.lean) coefficients | Floating point |
| Four directions | [Four](Proofs/Four.lean) and [FourOrdered](Proofs/FourOrdered.lean) give 40. [FourBound](Proofs/FourBound.lean) proves at least 33. [GroupedFour](Proofs/GroupedFour.lean) strengthens the lower bound to 36 over any field using a [three-case argument](Proofs/GroupedFour/Classify.lean) | [Separate 36-term upper proof](../automatic-differentiation/grouped-powers/Grouped4.lean) attains the lower bound over ℚ, ℝ and ℂ. Stability remains open |
| Forest | [Upper](Proofs/ForestUpper.lean), [leaf elimination](Proofs/Forest.lean), [finite application](Proofs/ForestTable.lean) and [14 upper bounds, 11 minima](Proofs/ForestData.lean) | Producing a leaf order and connecting three other tables |
| Independent XOR masks | [Dense](Proofs/Dense.lean) Walsh upper bound, conditional counts and skew rank implications | [External results, limits, orbit classification and finite checks](../convolution/dense-xor/README.md) |
| Three directions | [Triple](Proofs/Triple.lean) gives sixteen for all eight outputs. [Substitution.squareZero](Proofs/Substitution.lean) at index seven gives fifteen as lower bound | Exclusion of fifteen relies on prior work |
| [Folded patch](../convolution/folded-patch/README.md) | [Scale.exactScale](Proofs/Scale.lean) and [Patch.minimum](Proofs/Patch.lean) characterize scale twelve and eight versus nine products | Minimum scales in more variables |
| [Matching](../convolution/typed-match/README.md) | [TypedMatch.recover and noSmall](Proofs/TypedMatch.lean) arbitrary length, thirteen states, collisions through maximum six | Python checks 67 rows and cost variants |
| Four taps | [Windows](Proofs/Windows.lean) and [Rank.filterLower](Proofs/Rank.lean) prove seven optimal. [Mixed](Proofs/Mixed.lean) gives 35 for sixteen outputs. [MixedBound](Proofs/MixedBound.lean) gives 21 | Optimality of 35 |
| Shared squares | [OutputBound](Proofs/OutputBound.lean), [Shared](Proofs/Shared.lean) general count, lower bound, Walsh sum and denominator range. [Eight](Proofs/Shared8.lean) and [nine](Proofs/Shared9.lean) with [SmallFields.denominators](Proofs/SmallFields.lean) in two variables | Higher-dimensional construction and full denominator necessity |
| Weighted triangle | [Triangle.criterion](Proofs/Triangle.lean), [Interpolation](Proofs/Interpolation.lean) general lower bound, separable upper, one correction and eight-product plan. [Stress](Proofs/Stress.lean) checks eighteen cases | Cubic root count proved. Link to residual space, strict gap, border rank and field test incomplete |
| Observations | [Observations](Proofs/Observations.lean) half-shift separation and recovery uniqueness, ninth-power collision and `noDecoder` in characteristic three | General local criterion and length formulas |
| Integer cubes | [Algebra](Proofs/Algebra.lean) diagonal-normal construction and divisibility, [Cubes](Proofs/Cubes.lean) finite search and two representatives | Smith reduction and unrestricted classification |

## Trust boundary

[Audit](audit.py) runs `#print axioms` on named theorems and lemmas. It permits `propext`, `Classical.choice`, `Quot.sound` and explicitly listed finite native evaluations. Native evaluation trusts the compiler and runtime. Direct uses are `Cubes.distribution`, `Cubes.dyadicCounts` and four checks per sorting circuit. `conserve` uses wiring. `sorting` depends on validity, wiring and inversion checks. LRAT uses `LRAT.check_sound`.

Python extracts per-output dependencies in program order and clears rational factors. Lean checks independent coefficient specifications with ordered products. Recovering unscaled outputs requires appropriate division. Integer cube enumeration packs eight signed digits in base 64, with differences bounded by 25 per digit. `smallDigit` proves a low digit divisible by 64 is zero. Counts concern the searched coefficient domain.
