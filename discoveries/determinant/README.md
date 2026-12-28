# Row-separated determinant decompositions over Q

We count exact canonical polyadic summands. Each summand is a product of one
linear form in each of the n individual rows. All coefficients in the
construction are rational, so it applies over C as well. No limits, generic
inputs, division by variables, or characteristic-two identities occur.

## Bounds and provenance

As of 2026-12-28, the strongest general characteristic-zero reference found
was [Ju, Choi and Kim, Theorem 1.1(i)](https://arxiv.org/pdf/2610.18394#page=2).
Its upper bound is the Bell number minus $2^{n-1}$ plus $n+1$. We compared
that preprint with the [original set partition paper](https://arxiv.org/abs/2301.06586)
and searched subsequent determinant rank, partition and Glynn literature.
The [December result on the permanent](https://arxiv.org/abs/2612.34894)
and the [binary determinant result](https://arxiv.org/abs/2612.14642)
do not settle these instances. These are improvements over the located
bounds. Global priority and optimality are unconfirmed.

| Order | Published | Generic search | Greedy schedule | Explicit family |
|---:|---:|---:|---:|---:|
| 5 | 42 | 42 | 42 | 42 |
| 6 | 178 | 168 | 168 | 168 |
| 7 | 821 | 737 | 737 | 737 |
| 8 | 4021 | 3479 | 3479 | 3479 |
| 9 | 20901 | 17903 | 17903 | 17923 |
| 10 | 115474 | | 98510 | 99348 |
| 11 | 677558 | | 576975 | 586575 |
| 12 | 4211562 | | 3581891 | 3670203 |
| 13 | 27640355 | | | 24241381 |
| 14 | 190891145 | | | 168408902 |
| 15 | 1382942177 | | | 1226645431 |
| 16 | 10480109396 | | | 9341141822 |
| 17 | 82864804286 | | | 74187893680 |
| 18 | 682076675106 | | | 613140178004 |
| 19 | 5832741942933 | | | 5262826056534 |
| 20 | 51724157711105 | | | 46830962071072 |

Orders 6 through 9 have materialized certificates and independent all-coefficient
verification. The higher orders are constructive **implicit** bounds by the
proof below. Enumerating the selected groups suffices through order 12.
For larger orders we evaluate the counting recurrence. We do not claim to
have expanded trillions of terms.

## A reusable rewrite

The hand-designed proposal is to apply a full parity extraction inside a
proper subset of the factors. The generic implementation in `cubes.py`
has no access to set partitions, row labels of the source formula, or the
target. It groups input terms by their unchanged factors and absolute
coefficient. For the remaining factors it recovers bits from identical
patterns of change in single coefficients, completing unobserved vertices
only where a whole factor vanishes. It rejects wrong multiplicities or
wrong parity signs.

For m varying factors let their values be $v_i(b)=a_i-\sum_j b_j u_{ij}$
at the vertices $b\in\{0,1\}^m$. The constant factors can be multiplied
back after the rewrite. Then

$$
\sum_b (-1)^{|b|}\bigotimes_i v_i(b)
=2^{1-m}\!\sum_{\delta_1=1,\ \delta_j=\pm1}
\left(\prod_j\delta_j\right)\bigotimes_i\left(\sum_j\delta_j u_{ij}\right).
$$

Both sides retain exactly the ordered choices using every variable once.
On the left a missing bit gives cancellation, so all m factors must
supply a different bit. Their m minus signs cancel the parity of the
all-ones vertex. On the right every exponent must be odd before pairing
opposite signs. The total degree is m. Pairing leaves the summand
unchanged and divides the number of terms by two.

### Source and application to the determinant

Use the [Houston–Goucher–Johnston formula](https://arxiv.org/abs/2301.06586)
as stated in [Theorem 2.3](https://arxiv.org/pdf/2610.18394#page=3).
A partial partition P consists of disjoint blocks of size at least two.
Uncovered positions are called free. Write h for the number of blocks
and $E_U=\sum_{j\in U} e_j$ for their union U. The source factor at i
is $E_A-e_i$ if i belongs to block A, and $E_U+e_i$ if i is free.
The weight is $c(P)=h!(-1)^{|U|+h}$. The empty P is included.

For an owner P, add one arbitrary new block B among its m free positions.
Its indicator is b. The h original blocks stay fixed. Every remaining
factor has the common affine formula

$$
v_i(b)=E_U+e_i+\sum_{j\ {\rm free}} b_j e_j-b_i(E_U+2e_i).
$$

If B is a singleton its sole active row vanishes. When $|B|\ge2$, the
child has weight $-(h+1)c(P)(-1)^{|B|}$. Replace the sum of all such
children by the parity rewrite scaled by $-(h+1)c(P)$, then add back
$(h+1)c(P)$ times the original product at P to compensate for the
empty vertex. If P was itself replaced as a child its correction still
has to be kept. Otherwise it shares the existing term. The original
source and this proof give an explicit generator at every n. Reducing
only the root P gives the earlier published upper bound.

An owner with m free positions replaces $2^m-m-1$ children by $2^{m-1}$
terms, plus one if its own term had already been removed. Each additional
owner with $m\ge4$ therefore saves at least two terms.

### Choosing owners without double charges

Two different owners can share a child exactly when they consist of
the same common core and one different block each, and the two different
blocks are disjoint. `schedules.choose` processes owners with at least
four free positions in decreasing m, then compares the occupied index
lists lexicographically, accepting only compatible owners. `schedules.count`
checks which owners themselves occur as children. The recorded greedy
bounds are reproducible without expanding the child terms.

To extrapolate, mark a block early when its minimum precedes the first
free position. Use the following two families, always with $m\ge4$.

1. **Front.** All blocks are early. This includes the empty partition.
2. **Tail.** Exactly two blocks are late. Remove all elements of the
   early blocks while keeping the order of the other positions. The two
   remaining blocks occupy t positions. If the later-starting block has
   size two, all t occupied positions must lie in the final $t+1$ slots.
   If it has size three, they must be the final t slots.

To check compatibility, suppose one block A is exchanged for a disjoint
block B while all other blocks stay the same. If A is early then every
element of B was free and came after the minimum of A. The new first
free position is at most the minimum of A, so the number of early blocks
strictly decreases. This proves compatibility within the front family and
shows that two competing tail owners must have identical early blocks.
In that case remove the common early blocks. If the first tail has at
most as many occupied positions as the second one, its whole occupied
set lies in the second one's final $t'+1$ slots. The second leaves at
most one of these slots free. It cannot free all of A.

For a tail to become a front owner, A must be the later-starting late
block, since the other late block must now precede every free position.
If A has size two, B must consume at least $m-1$ formerly free positions.
If A has size three it must consume all m. In both cases the new owner
would have at most three free positions, a contradiction. This proves
that no two selected parents use the same child.

The last restriction matters. An earlier rule permitted a three-element
last block and one hole in the tail. At n=9, using zero-based labels, the
owners $\{34,567\}$ and $\{012,34\}$ both had the child
$\{012,34,567\}$. The corrected rule excludes the first owner.

### Counting the implicit representation

`detcost.blocks(k,h,t)` counts ordinary partitions of k occupied positions
into h blocks of size at least two, each meeting the first t positions.
The sequential recurrence adds a new singleton only during those t
steps. Joining a singleton makes it mature, joining a mature block leaves
the counts unchanged. Multiply by the number of choices of the block
joined and finish with no singleton. Summing over occupied sets recovers
the Bell numbers.

Write $F(n,m,h)$ for the count of front owners with h blocks. Set
$k=n-m$. If t occupied positions precede the first hole, choose the other
$m-1$ holes among $n-t-1$ slots and apply `blocks(k,h,t)`. For tails
write $L(n,m,h)$. Delete the two late blocks and count the early
partition, then fill the remaining $m+t$ positions. For t at least four
there are $(t+1)\binom{t-1}{2}$ choices for a later pair. For t at least
five add $\binom{t-1}{3}$ choices for a later triple. The first occupied
position is always in the earlier of the two blocks. Thus

$$
L(n,m,h)=\sum_{t=4}^{n-m-2(h-2)}
 F(n,m+t,h-2)\left((t+1)\binom{t-1}{2}+
 {\bf1}_{t\ge5}\binom{t-1}{3}\right)
$$

for $h\ge2$, and zero otherwise.

Deleting the last-starting block of a nonempty front owner produces
another front owner. Each such child needs a separate correction.
A tail owner can only occur as a child of another tail owner. Deleting
a late block would leave exactly one late block, and deleting an early
block cannot reduce the number of late blocks. To create a tail child from
a tail parent the added block must become the last early block, so it
must include the first free position. Conversely that suffices, since
at least four free positions will remain and all but at most one are
before the two late blocks. The number of corrections at $(n,m,h)$ is
therefore
$\sum_{b\ge2}\binom{m+b-1}{b-1}L(n,m+b,h-1)$.
These rules give `detcost.cost(n)`. The independent check in `check_det.py`
uses an alternative recurrence that directly tracks the number of late
blocks while scanning all n positions.

### Consequence for powers of unrestricted linear forms

Each product of n linear factors has a polarization into $2^{n-1}$
powers. Expand $(\sum_i\delta_i L_i)^n$ weighted by $\prod_i\delta_i$,
fix $\delta_1=1$, and divide by $2^{n-1} n!$. Only terms containing all
factors once survive. Multiplying the implicit count by $2^{n-1}$ beats
both upper bounds in [Table 2](https://arxiv.org/pdf/2610.18394#page=2)
for $16\le n\le20$. This derived result uses a separate metric.

## Verification and controls

Run here with Python 3.11 or later and a C++20 compiler.

```sh
python3 check_det.py
python3 search.py
```

`check_det.py --save` writes the certificates again. Each `data/detN.cp`
starts with n, the term count and the common positive denominator d.
Each subsequent line holds an integer weight and n rows of n signed
coefficients. `gram.cpp` accepts that format on standard input. Its exact
integer check is the squared coefficient distance for terms of weight
$w_s/d$ and row matrices $V_s$,

$$
d^2 n! - 2d\sum_s w_s\det(V_s)
 + \sum_{s,t}w_sw_t\prod_i\langle V_{s,i},V_{t,i}\rangle =0.
$$

The real coefficient norm is positive definite. Thus this checks all
$n^n$ coefficients, even zeros. It uses bounded signed 128-bit arithmetic
for the sum and fraction-free elimination for each small determinant.
Order 6 is additionally expanded against the Leibniz formula. The comparison in `search.py` normalizes row signs to
match each generic result with the explicit algebraic generator. The
two counts are checked by explicit enumeration through n=10 and an
independent recurrence through n=20. No statistical approximation is
used for any certificate.

`data/search.tsv` gives the actual search trace. All schedules receive
the same verified candidates, with one opportunity per candidate. The
masked comparison suppresses cubes with fixed factors after mining.
Allowing overlaps permits a greedy trade where reintroducing an earlier
summand still looks locally profitable. The random control shuffles the
same candidate list separately for each of 32 seeds.

| n | Candidates | Chosen | Without fixed rows | Allow overlap | Random best / median | Chosen cost | CPU s |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 6 | 16 | 6 | 178 | 168 | 168 / 168 | 168 | 0.026 |
| 7 | 57 | 22 | 821 | 752 | 737 / 768 | 737 | 0.210 |
| 8 | 365 | 114 | 4021 | 3555 | 3580 / 3700 | 3479 | 1.719 |
| 9 | 2011 | 532 | 20901 | 18412 | 18427 / 19208 | 17903 | 13.702 |

CPU is one run of mining, choosing and rebuilding in Python, excluding
source generation, controls and independent verification. The comparison
measures opportunities, not equal wall time. These are development cases
adapted during exploration. The initial rewrite and scheduling policies
were human-designed. The generic miner reconstructed the hidden binary
choices, found the additional late-block pattern at order 8 and motivated
the extrapolation rule. The extrapolation and its proof are human-designed.
Random priority already ties the selected order on some early instances.
There is no claim of a learned neural policy or of out-of-sample transfer.
