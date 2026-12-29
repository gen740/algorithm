# All comparison-count distributions for mean-optimal sorting of twelve keys

[All studies](../../README.md) · [Proof](proof.md) · [Earlier results](prior-art.md) · [Checker](check.py) · [Manifest](SHA256SUMS)

How often must a fastest-on-average comparison sort take an extra comparison? With **twelve distinct keys** the answer can be zero. A single tree can minimize both the mean and the worst case. Yet another tree with exactly the same mean takes 31 comparisons on 20,480 orders. This differs from [eleven keys](../eleven/README.md), where no tree attains both minima.

Each comparison may depend on all previous answers. All $12!=479{,}001{,}600$ orders are equally likely. We count comparisons in a deterministic sorting decision tree.

| Quantity | Exact value | Evidence |
|---|---:|---|
| Best worst case | 30 | [Known result of Wells](prior-art.md), also checked here |
| Smallest total over all orders | 13,852,146,688 | [Lower bound](proof.md) and four witnesses |
| Smallest mean | $13{,}852{,}146{,}688/12!\approx 28.9187900166$ | Same minimum under a cap of 30 |
| Distinct histograms attaining the smallest mean | **325,090,304** | [Exclusion and construction](proof.md) |
| Of these, also attaining the best worst case | 31,744 | Exactly the histograms with no 31-comparison paths |

## The full answer

Write $p_j$ for the number of orders taking exactly $j$ comparisons. Every mean-optimal tree has $p_j=0$ outside depths 27 through 31. Its five counts, in order, are

$$
(269312,75761664,365570048,37400576,0)
+a(-1,4,-5,2,0)+b(0,-1,4,-5,2).
$$

Choose $a$ and $b$ **independently** from

$$
a\in\{0,\ldots,31744\}\setminus\{31743\},
\qquad b\in\{0,\ldots,10240\}.
$$

Every such choice occurs. In particular, the number of orders sorted in 27 comparisons can be **237,568 or 237,570, but never 237,569**. This single missing value survives even when 31 comparisons are allowed on some orders. The count at depth 31 can be any even number from 0 through 20,480. We count histograms, so trees with the same five counts contribute once.

| Decision program | 27 | 28 | 29 | 30 | 31 |
|---|---:|---:|---:|---:|---:|
| [Early endpoint](programs/12early.hex) | 269,312 | 75,761,664 | 365,570,048 | 37,400,576 | 0 |
| [Late endpoint](programs/12late.hex) | 237,568 | 75,878,400 | 365,452,288 | 37,412,864 | 20,480 |
| [Unrestricted search](programs/12.hex) | 256,000 | 75,810,816 | 365,519,872 | 37,406,720 | 8,192 |
| [Height 30 search](programs/12h30.hex) | 256,000 | 75,814,912 | 365,503,488 | 37,427,200 | 0 |

## Reproduce

From the repository root use Python 3.9+ and a C++20 compiler with `unsigned __int128`.

```sh
shasum -a 256 -c comparison-sorting/twelve/SHA256SUMS
python3 -EBS comparison-sorting/twelve/check.py
python3 -EBS comparison-sorting/twelve/check.py --proof
```

- **Quick check** decodes all four trees, calculates their exact histograms, runs 1,024 sample orders per tree, rejects malformed examples, rules out height 29 and constructs the stated set of histograms. To run just the construction, use `python3 -EBS comparison-sorting/twelve/spectrum.py`.
- **`--proof`** also regenerates and checks the large table needed to prove the minimum mean and exclude every other histogram. Allow several GiB of RAM, 2 GB of free temporary storage and tens of minutes of CPU time. The last line should be `Confirmed optimum and all 325090304 histograms.`
- **`--hints PATH`** replaces regeneration with a local unrestricted table from `exact.cpp`. The verifier checks the claims it uses. **`--all-orders`** additionally runs each of the four sorters separately on every permutation. The exact tree counts are already computed without that flag.

This is a computer-assisted result from a dedicated partial-order search and a separate checker, extended from the eleven-key code. The histogram construction combines equal-cost subtrees independently. No learned policy took part. The [eleven-key Lean proof](../eleven/lean/README.md) covers only the earlier separation. The twelve-key result relies on the C++ and Python checks.

Original code is under [Apache-2.0](../../LICENSES/Apache-2.0.txt). The notes and original decision programs are under [CC BY 4.0](../../LICENSES/CC-BY-4.0.txt).
