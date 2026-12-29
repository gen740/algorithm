# Reusing ordered carries in majority circuits

[Archive](../../README.md) · [Counts and controls](bounds.csv) · [Circuits](circuits.json) · [Generator](generate.py) · [Checker](verify.py) · [Sources and MIT notice](NOTICE.md)

A carry stage can emit two bits already in sorted order. Passing that fact to the next stage saves the AND and OR that would otherwise compare them. At 50 inputs, a [published U2 table](https://github.com/alexanderskulikov/boolean-circuits/blob/a004207d31db607a0eda4fd0005268762c372e14/README.md#sizes) gives 307 gates for strict majority. Using small median networks at the end gives 302 here. Using the known order from three remaining bits gives 300, and extending it to four gives **298**.

## Comparison

Inputs are bits. MAJ tests whether their sum is strictly greater than half the width, with ties returning zero. SORT returns every bit in ascending order. U2 allows binary gates other than XOR and XNOR. We count ANDs with optional negation of wires, with free fan-out. Depth is a separate measure. A comparator can cost two gates. The [all-binary basis](https://arxiv.org/pdf/2603.24319#page=2) and comparator or swap counts use different units.

| Construction | Fewer gates than the fixed table | Equal | More | Gates at 50 |
|---|---:|---:|---:|---:|
| MAJ, ordered carries without median networks | 8 | 8 | 46 | 305 |
| MAJ, median terminals without passing order | 28 | 20 | 14 | 302 |
| MAJ, median terminals with order from triples | 38 | 15 | 9 | 300 |
| MAJ, median terminals with order from triples and quadruples | **49** | 13 | 0 | **298** |
| SORT, recursion down to two bits | 1 | 7 | 54 | 408 |
| SORT, stop at a small sorting network | **38** | 24 | 0 | **401** |

Each row uses all 62 widths from 2 through 63. The final MAJ and SORT rows save 167 and 82 gates in aggregate. Taking the better of the public MAJ table and the unordered median control at each width leaves **94 gates saved across 40 widths** by passing order. Of the 49 table improvements, 21 occur at widths where the unordered median control did not beat the table.

**Prior work.** The [median networks](https://bertdobbelaere.github.io/median_networks.html) alone give 40 and 52 gates at widths 11 and 13. Pinning a zero in the latter gives 47 gates at width 12. We count these as applications of known circuits. The SORT savings largely come from [small sorting networks](https://bertdobbelaere.github.io/sorting_networks_extended.html). The gate formulas and recursion were hand-designed. Enumeration chooses the terminal, the positions of constants and the stopping point. This comparison establishes finite upper bounds against a fixed table. It does not establish minimality, priority or a gain from a learned search policy.

## How the order saves gates

At width $h=2q$ or $2q+1$ with sum $s$, carry forward $\lfloor s/2\rfloor$ when $q$ is odd and $\lceil s/2\rceil$ when $q$ is even. The new width is $h'=q+[h\equiv1\pmod 4]$. Strict majority at that width is equivalent to $s\ge q+1$. Each seven-gate full adder replaces three low bits by a parity bit and a carry, so it preserves this reduction. Stop with three low bits for odd widths and four for even widths.

* With three low bits, rounding down uses their majority. Rounding up emits their conjunction and disjunction in order. Either costs four gates.
* With four low bits, sort two pairs to obtain $a\le b$ and $c\le d$. Rounding down emits `a & c` and `(a | c) | (b & d)`, which test for four and two ones. Rounding up emits `(b & d) & (a | c)` and `b | d`, which test for three and one. Both pairs are ordered and cost eight gates including the two comparisons. This matches the cost of one full adder and a final AND or OR.
* Use the ordered pair as the first two inputs to the next reduction. The first comparison then costs zero. When the next width is two, only the smaller signal is needed, saving one output gate and the final AND.

Write $m$ for the binary length of $n$, $p$ for its population count and $v$ for its number of trailing zeros. The [carry-only bound](https://github.com/alexanderskulikov/boolean-circuits/blob/a004207d31db607a0eda4fd0005268762c372e14/util/partial_sum.md) is $A(n)=7n-3m-7p-3v+3$. The number of savings satisfies $D(2)=D(3)=0$ and, for $h\ge4$, $D(h)=D(h')+[h\bmod4\ne3]$. Substituting the three transitions (even, 1 or 3 modulo 4) gives $D(n)=m-p-[p=1]$. Thus the uniform construction for $n\ge2$ uses at most

$$ A(n)-2D(n). $$

The leading term stays the same. In [bounds.csv](bounds.csv), `carry` and `ordered` are these two constructions. The other MAJ columns try median networks through width 17, including extensions by a zero or by both a zero and a one. A star in the recipe marks a pair whose order passes to the next stage.

## Sorting control

Full adders and a final half adder for even widths produce parity $b$ and $q=\lfloor n/2\rfloor$ carries. Sort only the carries. Let $H_j$ mean that at least $j$ carries are one, with $H_0=1$ and $H_{q+1}=0$. The thresholds at $2j$ and $2j+1$ are $H_j$ and $H_{j+1}\lor(b\land H_j)$. Constant folding leaves $n-1$ gates for the odd thresholds.

For $n\ge3$ the cost is at most $S(q)+7(n-q-1)+3[n\text{ even}]+n-1$. The [published uniform bound](https://github.com/alexanderskulikov/boolean-circuits/blob/a004207d31db607a0eda4fd0005268762c372e14/util/uniform_sort.md) of $9n-5m-4p$ obeys the same increments. At widths 4, 5, 6 and 7 the public sorting networks use 10, 18, 24 and 32 gates, saving 7, 4, 7 and 4. Halving any width of at least four eventually reaches one of these four widths. The savings persist up the recursion, giving $S(n)\le9n-5m-4p-4$ for $n\ge4$. The generator also tries width eight.

## Verification

Run in this directory with Python 3.11 or later and the standard library.

```sh
python3 -EBS verify.py circuits.json
python3 -EBS test_circuits.py
python3 -EBS check.py
```

Each record numbers inputs from 1 through n, then AND gates in order. A negative index negates a signal. The verifier builds reduced ordered binary decision diagrams for all thresholds directly from the original inputs, then checks every output of all 124 circuits against them. The tests also enumerate inputs up to width 11 and reject malformed records. The final command rebuilds the circuits and controls, checks both recurrences and compares the files byte for byte. Run `shasum -a 256 -c boolean-circuits/ordered-carries/SHA256SUMS` at the repository root to check the public files.
