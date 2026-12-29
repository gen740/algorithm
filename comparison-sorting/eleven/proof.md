# Proof by upper and lower certificates

[Result and replay](README.md) · [Background](prior-art.md)

## Decision problem

Assume distinct keys, all $n!$ orders equally likely, and adaptive binary comparisons. The external path length is the sum of the depths of all leaves, counting the root at depth zero. The outcome of an already determined comparison is known, so deleting it cannot increase either cost. We may restrict attention to trees that compare incomparable keys. Each leaf then identifies exactly one order.

For a partial order $P$, let $w(P)$ count its linear extensions. Given the comparisons so far, these are precisely the remaining equiprobable inputs. Let $C_h(P)$ be the minimum external path length from here, with at most $h$ more comparisons on any path. Use $h=\infty$ to remove the constraint. If $w=1$ the cost is zero. If $w>2^h$ the state is infeasible.

For an incomparable pair $x,y$, let $A,B$ be the transitive closures after imposing $x<y$ and $y<x$, with $a,b$ extensions. Both counts are positive, $a+b=w$, and the first comparison costs $w$ in total. The two continuations can be chosen independently. Hence

$$
C_h(P)=\min_{x\parallel y}\bigl(w+C_{h-1}(A)+C_{h-1}(B)\bigr).
$$

Here $\infty-1=\infty$. The root is the antichain. This recurrence covers all adaptive strategies, including those whose decision trees have repeated isomorphic subproblems.

## Universal lower bound and local certificates

For $d=\lceil\log_2 w\rceil$, write $B(w)=(d+1)w-2^d$. This is the least external path length of any binary tree with $w$ leaves. A minimizer is full. If two leaf depths differ by at least two, split a shallowest leaf and replace a deepest sibling pair by their parent. This preserves the leaf count and decreases the path length. Thus the minimizing depths lie in $\{d-1,d\}$, and the leaf counts, or Kraft equality, give the formula. The $w=1$ case gives zero.

Each stored claim $g(P,h)>0$ is a **lower bound** on $C_h(P)-B(w)$. With missing claims set to zero, it suffices to verify the following inequality for **every** incomparable pair, writing $u=h-1$.

$$
B(w)+g(P,h)\le w+B(a)+B(b)+g(A,u)+g(B,u).
$$

An infeasible child allows any finite lower bound. The checker uses a finite sentinel on the excess for the leaf-capacity test. When the right side is already large enough, it can omit one or both nonnegative child claims. Every claim used is verified recursively before being credited. Both children have fewer extensions, so no circular argument is possible. The proof remains valid if the search failed to visit a useful state or proposed a suboptimal comparison. A false essential lower claim makes the check fail.

## Preserving all legal comparisons

* A key comparable with all the others has a fixed rank. Remove it after taking transitive closure. Every predecessor already precedes every successor. Reinserting the key in its fixed slot gives a bijection of extensions and preserves all unresolved queries.
* Relabeling and reversing an entire order preserve its extension count and remaining costs. The key encodes the number of remaining vertices and the entire transitive relation in a topological ordering. The height budget, when present, is part of the key. The hash table checks equality of full keys.
* Vertices with identical predecessor and successor sets can be interchanged. For each unordered pair of these classes, including pairs in one class of size at least two, testing one legal representative suffices. Swaps within classes map every other comparison in that orbit to it, possibly exchanging the two outcomes.

## What is checked

1. [exact.cpp](exact.cpp) and [state.hpp](state.hpp) count extensions by placing minimal elements first. Branches are ordered by the immediate excess $w+B(a)+B(b)-B(w)$ and then by the larger child size and labels. The initial excess cap of 2,289,664 for eleven keys only controls search. It supplies no premise for the proof.
2. [lower.cpp](lower.cpp) and [relation.hpp](relation.hpp) reconstruct relations independently and count extensions by removing maximal elements. For each choice of a maximal key, multiplying the number of ways to reach the state by the number of ways to finish counts the orders with that key above each remaining key. This counts each ordered comparison outcome exactly once per extension. The checker verifies the bound above, starting at the empty relation. The verifier reads only temporary pairs of a 128-bit state key and a 32-bit excess in native byte order. It does not import the search code.
3. [upper.cpp](upper.cpp) and [sorter.hpp](sorter.hpp) read two hexadecimal digits for each previously unseen nonterminal state, naming an incomparable pair. They follow both outcomes in order, tracking renamings, reversals and fixed positions. They require exactly $n!$ leaves, unique completion at every terminal and no unused instructions. Counting path lengths from the leaves agrees with propagating path counts from the root. Shared descendants are charged on every visit. The optional permutation replay also counts actual comparator calls.
4. [check.py](check.py) compares the computed lower bounds with the totals of the supplied trees. It requires byte-identical reconstruction. Negative tests include malformed trees, a false height or path length, an increased root claim and a missing proof table.

The equality check for each row below is sufficient for the result. As an additional diagnostic, the unrestricted verifier follows only equality cases and computes per-depth ranges. Zero excess requires a balanced tree that is actually realizable by comparisons. The function `fits` checks this recursively. The separation argument does not depend on the range computation.

| Keys | Height limit | Verified lower bound | Witness total | Witness maximum |
|---:|---:|---:|---:|---:|
| 2 | none | 2 | 2 | 1 |
| 3 | none | 16 | 16 | 3 |
| 4 | none | 112 | 112 | 5 |
| 5 | none | 832 | 832 | 7 |
| 6 | none | 6,896 | 6,896 | 10 |
| 7 | none | 62,416 | 62,416 | 13 |
| 8 | none | 620,160 | 620,160 | 16 |
| 9 | none | 6,733,312 | 6,733,312 | 19 |
| 10 | none | 79,268,096 | 79,268,096 | 22 |
| 11 | none | 1,011,271,936 | 1,011,271,936 | 27 |
| 11 | 26 | 1,011,283,712 | 1,011,283,712 | 26 |

For eleven keys the free binary-tree bound is 1,010,644,736. The checked excesses are 627,200 and 638,976. Their difference is positive. For 2 through 10 the witness maximum meets the leaf-count lower bound, so a simultaneous optimum exists in each case.
