# Which derivatives of a matrix product do you need?

[All subjects](../README.md) · [CPU measurements](../benchmarks/README.md)

Vary two parameters. The mixed second derivative measures the change in the slope in one direction as the other parameter changes. The choice of formula depends on whether **the inputs already carry mixed derivatives**. Each product below has the original matrix shape.

| Requested coefficients | Products | Scope |
|---|---|---|
| [Full cubic Taylor products](cubic-jets/README.md) | 22 and 50 in two and three variables | Rational witnesses, written lower bound and finite checks |
| [All 16 square-free coefficients in four directions](grouped-powers/README.md) | **81 → 36** | [Lower bound 36](../lean/Proofs/GroupedFour.lean). [Wang also gives 36](grouped-powers/README.md#prior-work-and-scope). Local denominator 48. [Earlier 40-product plans](four/README.md) |
| [Pairs forming a forest](forest/README.md) | 1 + directions + twice the edges + isolates + second-order inputs | Exact. A four-vertex path takes 17 instead of 21 |
| [All orders through k](higher-jets/README.md) | Output count + independent order-k inputs | [Exact](../lean/Proofs/JetsAny.lean) when the two lower degrees sum to k and intermediate gaps vanish. [Counterexample](../lean/Proofs/FullLine.lean) |
| [Full second order including diagonals](higher-jets/proof.md) | $1+d+3d(d+1)/2$ for full inputs | [Selected diagonal or mixed outputs](../lean/Proofs/Hessian.lean) |
| [All distinct pairs in d directions](mixed-jets/README.md) | 2 + d + pairs + independent mixed inputs | [Exact](../lean/Proofs/JetUpper.lean) outside characteristic two, masks may differ |
| [Both mixed inputs vanish](affine-hyper-dual/README.md) | **7 → 5** | Rational minimum. Mixed output can be nonzero |
| [Independent mixed inputs](hyper-dual/README.md) | **9 → 7** | Rational minimum. [Cancellation](hyper-dual/stability.md) |
| [All eight coefficients in three directions](triple-dual/README.md) | 27 → 21 → **16** | Known exact rank 16. Lean lower bound 15 |
| [Four taps and two first-order perturbations](../convolution/four-tap/README.md) | **112 → 35** | Four positions together. Minimum open |

Match output masks and input zeros before comparing speeds. The distinct-pair formula excludes Hessian diagonals.
