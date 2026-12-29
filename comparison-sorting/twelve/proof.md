# Why exactly 325,090,304 histograms occur

[Statement](README.md) · [Lower checker](lower.cpp) · [Constructive checker](spectrum.py)

There are two inclusions. First check every tree that could attain the minimum mean. This gives restrictions, including one missing integer. Then use just two trees and seven more comparisons at specified states to realize every remaining possibility.

## 1. Minimum total

A state is the partial order known so far. A redundant comparison is strictly wasteful on the orders reaching it, so an optimal tree always compares incomparable keys until the order is determined. Both answers then have positive counts. Sorting the $w$ linear extensions takes a full binary tree with $w$ leaves. The minimum possible sum of leaf depths without comparison restrictions is

$$
B(w)=(h+1)w-2^h,\qquad h=\lceil\log_2 w\rceil.
$$

Indeed, if two depths differ by at least two, replace a deepest sibling pair by its parent and expand a shallowest leaf. The total strictly decreases. At equality the leaf counts at $h-1,h$ are $2^h-w,2w-2^h$, respectively, with only the root for $w=1$.

Write $E(P)$ for the minimum excess over $B(w)$ from state $P$. For each possible comparison, let $A,B'$ be the two child states with counts $u,v$. The recurrence for $w>1$ is

$$
E(P)=\min\bigl\{w+B(u)+B(v)-B(w)+E(A)+E(B')\bigr\}.
$$

Each term inside the minimum is nonnegative. A terminal state has excess zero. This also shows that every subtree used by a mean optimum must be optimal for its own conditional problem.

[exact.cpp](exact.cpp) searches for the minimum and writes suggested lower bounds. [lower.cpp](lower.cpp) uses a different implementation of the state transitions and counts extensions by successively choosing a maximal key. It checks a claimed bound by visiting every comparison, using verified child bounds or the trivial zero until the right side is large enough. A lookup uses the full encoded partial order. The hash only determines where to start looking.

- [relation.hpp](relation.hpp) adds the comparison and its transitive consequences. Keys comparable with every other key have a fixed rank and can be removed. Restoring them in rank order is unique.
- Relabeling and reversing the partial order preserve the full set of possible depth histograms. Within a state, two keys with identical strict predecessor and successor sets can be exchanged. One representative per unordered pair of these classes therefore suffices, including pairs within one class.
- With a height cap the remaining height is also recorded. A state with more than $2^h$ extensions at remaining height $h$ is infeasible. Checking with cap 29 excludes that height. A witness of height 30 gives the other direction.

For the empty twelve-key relation the unrestricted checker obtains

$$
13{,}833{,}177{,}088 + 18{,}969{,}600 = 13{,}852{,}146{,}688.
$$

The replay checked positive lower bounds at 78,372,842 states and considered 2,143,617,300 comparison choices there. No prescribed first comparisons were used. The four [witness programs](programs) meet the bound. Each pair of hex digits specifies two current key indices at the first visit to a state. [sorter.hpp](sorter.hpp) checks both children, reuses identical states, and restores the original key names and order. Its histogram calculation adds both child profiles shifted by one, including both occurrences when child states coincide.

## 2. Excluding impossible counts

Start at equality in the lower bound. For every comparison reevaluate the right side with the verified bounds, treating unknown excesses as zero. A strictly larger lower bound excludes that alternative. Equality requires both children to realize their own bounds. Recursively discard any alternative for which this is impossible. In the zero-excess case the binary-tree profile is forced, but the comparisons might not realize it. The procedure `fits` checks feasibility by trying every split that attains the binary bound and requiring feasibility of both children.

For each depth separately, `envelope` stores the minimum $l$, maximum $u$ and a bit saying whether $l+1$ occurs. There is no interval assumption.

1. At a fixed comparison the two child sets add at the preceding depth. Add the minima and the maxima. The successor of the minimum occurs precisely if one of the two children can attain its own successor.
2. Across alternative comparisons take the union. Its minimum is the least of the minima. Its successor occurs if an alternative starts at that successor, or if an alternative starting at the minimum has its successor bit set.

Every useful comparison fixes at least one previously undecided pair. The 67 depth bins from 0 to $\binom{12}{2}=66$ suffice. The result is

| Depth | Minimum | Maximum |
|---:|---:|---:|
| 27 | 237,568 | 269,312 |
| 28 | 75,751,424 | 75,888,640 |
| 29 | 365,411,328 | 365,611,008 |
| 30 | 37,349,376 | 37,464,064 |
| 31 | 0 | 20,480 |

All other maxima are zero. The depth-27 successor bit is **false**. In particular the exclusion of 237,569 applies even to trees unrelated to the two endpoint programs.

## 3. Two integer coordinates suffice

The histogram $p$ has fixed leaf count, total depth and Kraft sum

$$
\sum p_j=12!,\qquad
\sum j p_j=13{,}852{,}146{,}688,\qquad
\sum 2^{31-j}p_j=2^{31}.
$$

Take the early endpoint as origin. The two vectors $(-1,4,-5,2,0)$ and $(0,-1,4,-5,2)$ preserve all three quantities. Set $a=269312-p_{27}$ and $b=p_{31}/2$. Leaves at depth 31 occur in sibling pairs. These two integers and the three equations determine the remaining counts uniquely, since the three columns at depths 28, 29 and 30 are independent. Thus the formula in the [statement](README.md) is necessary. Coordinate extrema alone do not prove that all the parameter pairs occur.

## 4. Realizing the whole set

[spectrum.py](spectrum.py) independently decodes the early and late programs from the empty relation in Python. It computes ordered child states for each legal instruction. In their common traversal, stop each path at the first difference in the ordered child states. Before that point we can use the early instruction. Equal normalized children admit either continuation by relabeling. Stopping at the first difference gives 13,312 pairwise disjoint subtree occurrences of eight types, counting multiplicities in the unfolded tree.

For each such occurrence use the union of the programs' instructions and seven more legal comparisons listed in `EXTRA`. The checker validates incomparability, recomputes both children and enumerates all resulting local histograms. It compares each with the early program at the same depth and checks the two-vector formula on every difference. Grouping equal sets gives the following possible increments. A repeated state can use a different choice at each occurrence because an adaptive tree can distinguish their histories.

| Occurrences | Possible $a$ | Possible $b$ |
|---:|:---|:---|
| 6,144 | 0, 2 | 0 |
| 3,072 | 0, 4 | 0 |
| 1,024 | 0, 1, 2, 3, 4, 7 | 0 |
| 2,048 | 0 | 0, 1 |
| 1,024 | 0 | 0, 8 |

The first two rows give every even number from 0 to 24,576. The third row has maximum 7,168. Reducing exactly $t$ of its choices from 7 gives any deficit in $[3t,7t]$ because each reduction can be any integer from 3 to 7. For $1\le t\le1024$ those intervals cover 3 through 7,168. Together the three rows give every deficit from 0 to 31,744 except 1. The last two rows give every $b$ from 0 to 10,240 independently. The checker also calculates both sumsets by exact bit shifts.

This proves sufficiency. The two coordinates can be recovered from the counts, so the number of distinct histograms is $31{,}744\cdot10{,}241=325{,}090{,}304$. Exactly the $31{,}744$ choices with $b=0$ attain worst case 30.
