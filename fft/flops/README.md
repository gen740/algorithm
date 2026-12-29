# FFT with fewer real additions and multiplications

[FFT overview](../README.md) · [Circuit generator](circuit.py) · [Search](scale_dft.py) · [Counts](fft.tsv) · [Verification](#check-the-outputs)

At 4,096 complex points the circuit uses **162,540 FLOPs**, saving
380 against the 162,920 reported by faster-fft in the version below.
At 1,024 the saving is 36 FLOPs. These are finite-size results.

[Run the mixed plan](#run-the-mixed-plan) · [Compare counts](#direct-comparison-for-the-original-move-plan) · [Recursion](#recursion) · [Real FFT and DCT-II](#real-input-and-unitary-dct-ii) · [DCT-I](#dct-i-by-transposition) · [DCT-IV and MDCT](#dct-iv-and-mdct)

## Why the count drops

The new `mixed` plan makes a four-point block useful even when it saves
zero operations locally. For real inputs a,b,c,d form

    t = (a + b + c − d)/2
    H₄(a,b,c,d)/2 = (t+d, t−b, t−c, a−t).

This uses seven sums and one multiplication, the same price as the eight
sums of an ordinary H₄. The factor of 1/2 can remove later scale changes.
At 512 points, ten length-four complex blocks take this option. Compared
with the earlier per-call circuit, 30 additions disappear and two extra
multiplications remain, saving 28 FLOPs overall.

| Complex N | Width, H₈ | Per call, H₈ | Width, H₄ + H₈ | Per call, H₄ + H₈ |
|---:|---:|---:|---:|---:|
|32|456|456|456|**452**|
|64|1,140|1,136|1,136|**1,128**|
|128|2,736|2,732|2,724|**2,716**|
|256|6,384|6,380|6,368|**6,360**|
|512|14,644|14,640|14,620|**14,612**|
|1,024|33,068|33,064|33,040|**33,032**|
|2,048|73,784|73,780|73,748|**73,716**|
|4,096|162,920|162,796|162,880|**162,540**|
|8,192|356,016|355,756|355,900|**355,016**|
|16,384|771,692|771,268|770,812|**769,536**|

The first column of counts reproduces the faster-fft comparison at
64 through 4,096. Other sizes in that column are local calculations.
The third column applies the same width constraint to the expanded
library. The second and fourth columns allow independent recursive
choices. All four retain ordinary butterflies. At 8 and 16 all tie.
See [mixed.tsv](mixed.tsv) for real FFT and unitary DCT-II results.

For a Walsh leaf of length L = 2^k choose b halvings, 0 ≤ 2b ≤ k.
A four-point layer uses two address bits and an eight-point layer uses
three. At most r = min(b, k−2b) layers can use triples. Take r triples,
b−r pairs and ordinary butterflies for the remaining bits. This computes
2^(−b) H_L for L(2k−r) real operations on complex data before boundary
adjustments. Only the triples reduce the leaf cost. The optimizer also
considers the price at the parent. This extension was designed by hand.
We make no priority claim for the identity or the construction.

### Run the mixed plan

Use Python 3.10+ with assertions enabled in this directory.
Pass `method="mixed"` to `circuit.forward`, `real_circuit.real_dft` or
`real_circuit.dct2`. The default `move` preserves earlier results.

```sh
python3 -BS mixed.py
for n in 32 64 128 256 512; do python3 -BS exact.py "$n" --method mixed; done
python3 -BS exact.py 512 --replay fft512-mixed.json --price 14612
```

[mixed.py](mixed.py) regenerates the table, counts executed gates, checks
the local algebra symbolically and tests numerical outputs through 16,384
points. The dense exact checks cover complex sizes 32 through 512 in
powers of two. The [512-point circuit](fft512-mixed.json) has 176
constants and 1,048,576 real matrix entries. Replay can take several
minutes. Larger sizes use local checks. The comparisons below document
the original eight-point-only halving policy.

### Earlier per-call search

An eight-point half-Walsh layer computes eight outputs at half their usual scale.
For a complex block this saves eight operations. A later rotation can
sometimes absorb the factor of two into an existing multiplication.
Elsewhere, restoring the scale requires extra operations. Two blocks of
the same width can therefore have different costs in the full FFT.

The faster-fft policy compared here shares a layer count across all
blocks of a given width. Our dynamic program chooses the scale returned
by each recursive call and includes the cost of reconciling the two
child scales at the merge. It can skip a locally attractive saving.

At 64 points, follow E for the even child and O for the grouped odd
child. The four eight-wide blocks lie at EOO, OEO, OOE and OOO.
Keeping EOO unscaled costs eight more at that leaf but saves twelve
on the E side of the tree. The other three retain their half layer.

| 64-point cost relative to ordinary split-radix scaling | Shared by width | Per call |
|---|---:|---:|
| Starting cost | 1,152 | 1,152 |
| Savings at the four leaves | −32 | −24 |
| Scale adjustments on the E side | +12 | 0 |
| Root and O side adjustments | +8 | +8 |
| **Total** | **1,140** | **1,136** |

Run `python3 -BS trace64.py` to see each charge relative to the
zero-exponent plan. The [original archive](https://github.com/gen740/algorithm/tree/deacef6afeec0af0aa063872ad070d22a20da05e/discoveries/transforms)
contains the per-call search and circuits before this directory move.

## Counting rules

These are upper bounds in an exact linear circuit. Each real addition,
subtraction or constant multiplication costs one. A fused multiply-add
costs two. Negation, routing, fanout and generation of constants independent
of the input are free. Every factor of 1/2 on live data is charged.
Output normalization and order are part of the contract. Complex and
real DFTs here return the negative-exponent transform without normalization.
This is an operation count, with no timing or numerical-stability claim.

## Direct comparison for the original move plan

[Johnson and Frigo, Table I](https://www.fftw.org/~athena/papers/newsplit.pdf#page=1)
give the older reference. The stronger
[faster-fft](https://github.com/illusion-pasture-program/faster-fft)
uses the same arithmetic model and a half-Walsh layer. The table here uses
its README (blob `06ecf75f0f010e61705dc8a4da834526bf5a2355`, read
2026-12-28). The last two entries are our extensions of the published
algorithm. We mark them for review.

| Complex N | Johnson–Frigo | Locally restored | faster-fft | Original move | Saving from faster-fft |
|---:|---:|---:|---:|---:|---:|
|64|1,152|1,152|1,140|1,136|4|
|128|2,792|2,792|2,736|2,732|4|
|256|6,552|6,552|6,384|6,380|4|
|512|15,048|15,048|14,644|14,640|4|
|1,024|33,968|33,968|33,068|33,064|4|
|2,048|75,688|75,688|73,784|73,780|4|
|4,096|166,856|166,856|162,920|162,796|124|
|8,192|364,680|364,616|356,016*|355,756|260|
|16,384|791,264|790,944|771,692*|771,268|424|

`*` The source provides a search over layer counts per Walsh length.
[width_control.py](width_control.py) implements its exponent recurrence
independently. It reproduces all seven better-than-Johnson–Frigo sizes
printed by the authors. It then computes the two extensions. The control
does not execute third-party code or repeat their Lean proof.

[Alman and Rao](https://arxiv.org/pdf/2211.06459) give the delayed Walsh
reduction. [Sussman](https://github.com/jacobalansussman/wht-fewer-operations)
gives the 20-operation half-Walsh step in count (O). The authors of
[faster-fft](https://github.com/illusion-pasture-program/faster-fft/blob/main/docs/results.md)
already combine these with the two-input base cases and include powers of
two in later multipliers. Their dated note identifies separate choices for
equal-width blocks as untried. We found the construction below before
locating that implementation. Our additional gain comes from optimizing
the exponents **at individual recursive calls**, including at internal
boundaries. No priority claim is intended for delayed normalization,
the Walsh step, this approach or these numbers.

At N=64 the difference is small enough to trace. With one policy per
width the four complex Walsh blocks of length eight all receive a half
layer. The published 872 additions and 268 multiplications total 1,140.
Here the block under the 32-point even child keeps ordinary butterflies
and the three under the 16-point grouped child take the half layer. Two
of the three arise on its odd side and one on its even side. The latter
subproblem changes exponent at its level-four merge. There are 882 sums
and 254 scales. Relative to the original 1,152, three complex half layers
save 24 operations before two exceptional boundaries add back eight.

## Check the outputs

All programs below run from this directory, Python 3.10+ with the standard
library. Keep assertions enabled.

```sh
python3 -B -S exact.py --replay fft64.json
python3 -B -S exact.py 64
python3 -B -S exact.py 128
python3 -B -S exact.py 256
python3 -B -S find_half.py
python3 -B -S width_control.py
python3 -B -S check_fft.py
python3 -B -S check_real.py
python3 -B -S check_cosine.py
python3 -B -S check_transpose.py
python3 -B -S exact_other.py
```

The [standalone 64-point circuit](fft64.json) has 26 real constants
and 1,136 arithmetic nodes. [exact.py](exact.py) with `--replay` reads it
without loading any generator. Wires start at 1, alternating real and
imaginary parts of inputs. A negative label reads a negated wire. Each
line adds two signed labels or multiplies one by a zero-based constant
table entry. Constant `[d,[j,v],...]` means the sum of v times z^j,
divided by d, with z = exp(2πi/N). The checker tests conjugation symmetry
and compares all (2N)² coefficients exactly in Q[z]/(z^(N/2)+1).
This is an exact field for powers of two. The expected coefficient on
real input lane i at output lane k is the cosine of 2π/N times

    −floor(i/2) floor(k/2) + (i mod 2 − k mod 2) N/4.

`exact.py 64 --save` regenerates the file. At 128 and 256 the same check
generates in memory. For this original plan dense checks stop at 256.
[exact_other.py](exact_other.py) expands every coefficient at 64 and 128
for the real FFT, DCT-I, unitary DCT-II, DCT-IV and MDCT. It uses roots
of unity of orders N, 2N, 4N, 8N and 8N respectively. For DCT-I the
matrix size is N+1. MDCT has 2N columns. Append a size for a single run.

For every tested size, [check_fft.py](check_fft.py) verifies the coefficients
of every distinct local gate pattern as rational Laurent polynomials,
with formal sine and cosine variables, and checks each Walsh leaf in full.
[check_real.py](check_real.py) verifies hereditary conjugation in addition
to the complex local checks. [check_cosine.py](check_cosine.py) checks
signed grouping, leaves, scale cancellation, final rotations and folding.
These checks complement the hand derivation below. They are independent
of numerical tolerances and are not a proof assistant formalization of
the recursion. The same counted gates run on numerical inputs, with all
frequencies checked through N=256 and fixed samples above. See
[fft.tsv](fft.tsv), [real.tsv](real.tsv), [cosine.tsv](cosine.tsv)
and [transpose.tsv](transpose.tsv).
The final error fields are floating-point smoke tests only. Pass `--save`
to regenerate a table. The distinct-state count accumulates over sizes.

## Recursion

Write H_g for the Walsh transform with entries (−1)^popcount(i AND j).
Use the usual modified split-radix scale s(M,k) from Johnson–Frigo.
It is one for M≤4. For larger M take j=k mod (M/4) and multiply
s(M/4,j) by max(cos(2πj/M),sin(2πj/M)). It has period M/4 and is
invariant under k→−k. Level ℓ is in {0,1,2,4}. The state (n,g,ℓ,e) computes

    2^(−e) (H_g ⊗ positive-exponent DFT_n)(x) / s(ℓn,k)

at frequency k. The root has (N,1,0,0). Reversing the nonzero frequencies
returns the negative-exponent convention. Let r=n/4. The even child
takes entries 2j at size 2r with the same g. Its level is respectively
0,2,4,2. The odd child has size r, group 2g, level 1. It takes the
concatenated groups of entries 4j+1 and 4j−1, cyclically. Consequently
its two groups of outputs B,D are the sum and difference of the odd
transforms after the common H_g. This explains why Walsh layers can
be postponed until the leaves.

For k=0,…,r−1 let U,W be the even outputs at k and k+r. Before scaling,
put Z=iD, c=cos(2πk/n), s=sin(2πk/n). The four outputs are

    U + cB+sZ,  W − sB+cZ,  U − cB−sZ,  W + sB−cZ.

This follows by multiplying the odd transforms by conjugate phases and
rotating the phase by π/2 at each quarter. Each output divides by its
own specified scale. In levels 1 and 4 the odd rotation divided by
max(c,s) has a unit coefficient. Level 2 also needs the ratio of the
level-one scale to the two requested scales. At level 4 the final
normalization is applied after both butterflies. Check these equations
with [circuit.py](circuit.py), function `Gates.merge`.

The finite search in [scale_dft.py](scale_dft.py) lets the even and odd
children take exponents a and b. It enumerates 0 through floor(log₂N/3).
The recurrence adds child costs and one of the following merge costs per
group. The entries in the middle columns are per k at k=0, at k=n/8
when present, and at the remaining frequencies.

| ℓ | DC | π/4 | Other | Constraints and extra cost |
|---:|---:|---:|---:|---|
|0|8|16|20|a=e, add 4 if b≠a|
|1|8|12|16|a=b=e|
|2|10|16|20|a=e, add 2 if b≠a|
|4|8|12|16|a=b, add 2(n−1) plus 2 if a≠e|

At n=1 or 2 the combined operation is a Walsh transform of length
L=gn. Choose t disjoint triples of address bits. Each uses H₈/2 on
both real lanes, giving 2^(−t)H_L with L(2 log₂L−t) operations.
If t≠e then multiply all L complex outputs by the needed constant.
If t=e, only the g odd bins when n=2 and ℓ=4 require a multiplication.
The classical control fixes t=e=0. Local restoration allows t but
requires all returned exponents e to be zero. Neither control is
the stronger public implementation.

[find_half.py](find_half.py) searches trees of sign changes on eight
inputs. Form the sum with negative entries 0 and 2 using seven additions
and halve it once. Each step toggles a subtree already summed, provided
the signs relative to the initial sum agree throughout it. A signed sum
and its negative occupy one vertex. Dynamic programming on subsets of
the eight targets followed by shortest paths finds 12 additional sums
for this initial mask. The resulting 20 gates appear in `Gates.half`.
This search is restricted to a given initial tree. It does not prove
minimality of that primitive.

## Real input and unitary DCT-II

The real-input restriction costs C(N)/2−N+2 for each of these plans,
where C is the matching complex count. Only one lane runs in each leaf.
For 0<k<n/8 compute a full quartet and reflect two outputs. At k=0
the inputs are real. The second and fourth outputs can share W and
the imaginary component of the rotated odd difference. At k=n/8
the even bins are conjugate and the odd bins real. Only one
butterfly is required. The merge therefore saves 2g at n=4 and
4g above n=4 relative to half the complex price. Induction gives
the stated formula, including when a boundary factor changes.

For the unitary DCT-II, [Shao and Johnson, Algorithm 6 and §V](https://arxiv.org/pdf/cs/0703150)
use the even entries followed by the odd entries in reverse order. Apply
the same level-one real transform to this permutation. For k from 1
to N/2−1, rotate the positive-exponent result through πk/(2N) and
multiply by 2^e s(N,k) sqrt(2/N) inside the four rotation multipliers.
The real and imaginary parts give bins k and N−k. This follows by
substituting the two index maps. For instance the additional phase
turns the phase argument for x_{2j} into 2j+1/2, and the argument
for x_{2j+1} at slot N−1−j into −(2j+3/2). The DC and Nyquist factors are 2^e/sqrt(N).
[real_circuit.py](real_circuit.py) also optimizes the root exponent
since the rotations absorb it. The fixed-width control ties at
64, 256 and 1,024 even though the published table is improved at all
three. Thus those cases give no evidence for individual branch choices.

## DCT-I by transposition

For N+1 inputs form xᵢ+x_(N−i) and xᵢ−x_(N−i) for 0≤i<N/2.
Append twice the middle input to the sums. Their type-I transform
gives the even frequencies by reflection in the cosine. For the odd
frequencies, apply a length-M type-III transform of the differences,
where M=N/2. Its DC input coefficient is one and the others are
2 cos(πj(k+1/2)/M). Thus the operation count is

    T₁(N) = N+1 + T₁(N/2) + T₃(N/2),   T₁(2) = 5.

[transpose.py](transpose.py) builds the transpose of this type-III
matrix using the same level-one real FFT as above. It substitutes
2^e and 2^e sqrt(2) for the DC and Nyquist factors, and 2^(e+1)s(M,k)
for the common factor in each rotation. It then reverses all the
edges to apply the original matrix. Every edge carries a signed wire.
At a reversed branch sum all incoming contributions with those signs.
There is one multiplication for each old multiplication. With a square
matrix and no unused nodes the number of sums is unchanged. Indeed for
a tape of a sums and b scales there are 2a+b+M contributions including
the outputs, accumulated across M+a+b live nodes. The code checks both
counts. The zero-exponent total agrees with the
[published recurrence](https://arxiv.org/pdf/cs/0703150#page=8).
At N=128 it falls from 1,399 to 1,391. Using one policy per Walsh
length also gives 1,391. At 16,384 the three counts are 393,849,
385,570 and 385,761 respectively.

## DCT-IV and MDCT

[Shao and Johnson, Algorithms 2 and 3](https://arxiv.org/pdf/0708.4399)
reduce the length-N type-IV problem to two length-N/2 type-III problems
and rotations. The reduction is used here to discover groups of Walsh
forms in the pre-additions. These groups are not visible as direct
copies of the complex FFT leaves. The exact input label map is retained.

Take the sequence t of all type-IV inputs, or of the odd inputs of a
type-III call. For length 2h form w₀=t₀ and v_h=t_{2h−1}, and for 0<j<h

    w_j=t_{2j}+t_{2j−1},   v_j=t_{2j−1}−t_{2j}.

Apply the same type-III cosine operation to w and the reversed v.
Multiplying the latter's kth output by (−1)^k recovers a type-III sine.
Write θ=π(2k+1)/(8h). The resulting W,V have coefficients cos(4jθ)
and sin(4jθ). Thus cos(θ)W+sin(θ)V gives the coefficients
cos((2i+1)θ) on each t_i and sin(θ)W−cos(θ)V gives the reflected
frequency, by the addition formulas. For a type-III call add and
subtract this contribution from the even part. Scaling follows the
same levels as in the DFT with s(4ℓn,2k+1) as the requested divisor.

[cosine.py](cosine.py) pushes the input sums to the leaves. Label each
input by its signed one-based index. When leaves with the same support
are grouped, remove column and row signs and view negative entries as
bits. The code builds a basis of the row masks under XOR. The binary
coordinates of a row give its Walsh row index and the value of each
basis vector at a column gives that column's Walsh index. The grouping
is accepted only when both are permutations and all signs agree entry
by entry. This finite verification is repeated for every size and group.
We do not need to assume such a grouping exists on arbitrary problems.

[scale_cosine.py](scale_cosine.py) chooses the shared exponent of each
group, including a free exponent at the final rotation. In the grouped
type-III leaves of g channels, two sets of g/2 terms feed coordinate 0.
For n=2 another set of g terms feeds coordinate 1. The level-one scale
at the two odd bins of length eight equals cos(π/4), so the second
lane's coefficient can be one. Other levels can absorb more leaf powers.
Actual gate counts are checked at every call against the recurrence.
The final type-IV rotation costs 3N. MDCT simply folds the 2N inputs
by reflection and the half-period sign, costing N more additions.

The savings also have a closed count. Set m=log₂N. The grouped
type-III traversal starts with n=N/2 and g=2. Each even step halves
n, each odd step quarters n and doubles g. A leaf with a odd steps
gives two Walsh blocks of size 2^a and, if n=2, one of size 2^(a+1).
There are binom(m−2−a,a) words ending at n=2. A word ending at n=1
must take an odd final step and there are binom(m−2−a,a−1) such words.
Consequently the number of blocks of size 2^j is

    2 binom(m−1−j,j) + binom(m−1−j,j−1).

Each saves 2^(j−1) floor(j/3) operations by taking every available
half layer. To see why this is compatible with exponent propagation,
consider levels 2 and 4 first. Their leaves already scale both lanes
and accept an arbitrary requested exponent. A level-2 merge sets the
odd child's exponent freely, while a level-4 merge chooses a local
exponent freely. At level 1 request the exponent of the odd child,
or at a leaf use the exponent of the only freely passed lane. The
top rotation accepts this request. Induction now realizes every
leaf saving. The block count requires the signed Walsh identification
of each leaf. That identification is explicitly tested over every
reported size. The checker compares the expression with the finite
search via `grouped_price` in [scale_cosine.py](scale_cosine.py).

At N=4,096 the published counts for real FFT, DCT-II, DCT-IV and MDCT
are respectively 79,334, 90,264, 97,548 and 101,644. These circuits
use 77,304, 88,223, 95,652 and 99,748. Restricting the stronger public
complex policy to the real FFT gives 77,366. Applying its width rule
to the DCT-II reduction gives 88,281. Those are derived controls and
are labelled separately in the data.

## Other comparisons

* [Caprioli, ARITH 2025](https://www.arith2025.org/proceedings/215900a045.pdf)
  distinguishes FLOPs and flaps in Definitions 1–2. The 2,8 split
  obtains leading constants 4 in the first model and 3.25 in the
  second with different implementations. Only the first model
  counts real additions and multiplications separately.
* The [earlier FFT archive](../../fft/README.md) gives 1,024-point
  conventional counts of 40,218 for Bridge and 40,438 for Reflect
  when each FMA is counted twice. Those optimize the single-FMA
  model. The earlier partial-Walsh result there uses that model too.
* [Zheng, Li and Li](https://cs.newpaltz.edu/~lik/publications/Weihua-Zheng-IEEE-TSP-2014.pdf)
  compare several scaled schemes. Their multiplication counts are not
  totals. Even the more favorable totals reported in
  [the faster-fft audit](https://github.com/illusion-pasture-program/faster-fft/blob/main/docs/results.md)
  exceed the public implementation at each of 64 through 4,096. We
  have not independently reconstructed the disputed recurrences.
* [Sarukhanyan and Barseghyan, Tables 7 and 8](https://csit.am/2009/proceedings/6PDC/9.pdf#page=4)
  print **smaller** counts, for instance 1,008 at 64. They are excluded
  as unsupported for this contract. Equations (13), (14) and (17)
  give an exact counterexample as printed. Take x₁=1 with all other
  inputs zero and k=N/16. The even transform vanishes. Both odd
  terms of P are multiplied by cos(2πk/(N/4))=0. At this k the inner
  index in (15)–(16) is zero, so the denominators are finite.
  Equation (14) therefore returns zero while the true coefficient
  has magnitude one. Table 7 also gives 8 and 52 multiplications at
  16 and 32. The irrational-multiplication lower bound recalled by
  Johnson–Frigo on p. 2 already requires 20 and 64. See
  `width_control.py`. We make no claim about a corrected implementation.
* [Big O Speedrun](https://github.com/bigospeedrun/verifier) measures
  the asymptotic exponent saving for the DFT. [Fourier Circuit Lab](https://github.com/postcraft7/fourier-circuit-lab)
  includes machine benchmarks. Neither metric determines these counts.

The search was for finite circuits under this accounting. Literature
and public repository searches can miss unpublished, unindexed or
differently named constructions. Constant-scale freedom may enable a
lower count than our limited exponent choices. Measurements do not
establish optimality or imply learned transfer. The methods here use
hand-designed recurrences and discrete search.
