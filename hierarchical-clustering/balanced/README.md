# Every optimal hierarchy of a balanced complete multipartite graph

Take $k$ parts of $t$ labelled vertices each, $k,t\ge 1$, with unit-weight edges precisely between different parts. For a rooted full binary tree on the $n=kt$ leaves, the Dasgupta cost charges each edge the number of leaves below the least common ancestor of its endpoints.

**Theorem.** The minimum is

$$
\frac{n(k-1)(n^2+k)}{3k}.
$$

**Every** minimizing tree has $t$ disjoint subtrees containing exactly one leaf from each part. Inside each subtree and above the $t$ subtrees the binary shapes are arbitrary. Conversely, every such tree attains the minimum.

With labelled leaves and unordered children the number of minimizing trees is

$$
(t!)^{k-1} R(t) R(k)^t,\qquad R(s)=(2s-3)!!,\quad R(1)=1.
$$

For instance, on three parts of four vertices the minimum is **392** and exactly **699,840** trees attain it. On the complementary graph, a disjoint union of $k$ copies of $K_t$, these same trees maximize cost at $k^2(t^3-t)/3$.

## What the proof adds

The construction has a [known precedent](prior-art.md). Its cost gives an upper bound on the minimum. The [proof](proof.md) gives an exact expression for the gap of any competing tree. Restricting a tree to pairs of parts splits that gap into nonnegative integer contributions after multiplication by four. Their simultaneous vanishing forces the stated structure.

The question arose in computational experiments. The argument here was derived separately from the original potential proof, which used part counts modulo $k$. Neither the construction nor this proof is attributed to a learned optimizer. We do not claim a formula for unequal parts, arbitrary weights or a different tree model.

## Verification

From the repository root with Python 3.10 or later, run

```sh
shasum -a 256 -c hierarchical-clustering/balanced/SHA256SUMS
python3 -EBS hierarchical-clustering/balanced/check.py
```

The [independent checker](check.py) minimizes directly over labelled subset splits and counts all ties, without using the theorem for pruning. For all 35 positive pairs with $kt\le12$ it checks the minimum, count and every optimal split reachable from the root. For $k=2$ and $1\le t\le4$ it also evaluates the gap identity on all 136,096 labelled trees. The proof for arbitrary sizes is mathematical.

[Code license](../../LICENSES/Apache-2.0.txt) · [Notes license](../../LICENSES/CC-BY-4.0.txt)
