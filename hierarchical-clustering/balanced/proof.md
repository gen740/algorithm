# A sum of nonnegative terms for the excess cost

Use the [model and notation of the theorem](README.md). Colour each leaf by its part. Write $C(T)$ for the cost. The case $k=1$ is immediate, with each single leaf serving as a one-colour subtree. Assume $k\ge 2$.

## 1. Restrict to two colours at a time

Let $T_{ij}$ be the tree induced by leaves of colours $i,j$, suppressing unary nodes. The cost on this tree uses only edges between those two colours and counts only retained leaves.

Each edge contributes two for its endpoints and one for every third leaf below their least common ancestor. The pair restrictions count all endpoint contributions and all third leaves of either endpoint colour. For three distinct colours a triple contributes exactly twice to the missing terms. Precisely one of its three pairs has a least common ancestor strictly below that of the triple. The other two pairs both count the remaining leaf. Hence

$$
C(T)=\sum_{i<j} C(T_{ij})+2\binom{k}{3}t^3.
$$

## 2. The exact two-colour gap

In a two-colour tree write $m_S$ for the size of a cluster $S$ and $d_S$ for its number of red leaves minus its number of blue leaves. Use the potential

$$
P(m,d)=\frac{m(m^2+2)}{6}-\frac{m d^2}{4}.
$$

For two children of sizes $a,b$ and imbalances $x,y$, the number of edges crossing the split is $(ab-xy)/2$. Each such edge costs $a+b$. Direct expansion yields

$$
4\left(\frac{(a+b)(ab-xy)}2 +P(a,x)+P(b,y)-P(a+b,x+y)\right)
=b x^2+a y^2.
$$

Sum over the internal nodes. Each nonroot cluster occurs as a child once. Each leaf has potential $1/4$ and squared imbalance one. Write $s_S$ for the size of the sibling of a nonroot cluster $S$. Telescoping gives

$$
4\left(C(T_{ij})-\frac{4t^3+2t}{3}\right)
=\sum_{\text{leaves }S}(s_S-1)
+\sum_{\substack{\text{internal }S\\ S\ne\text{root}}}s_S d_S^2.
$$

All summands are nonnegative. Equality holds exactly when every leaf has a leaf sibling and every internal cluster has equal counts of the two colours. This includes the root, balanced by hypothesis. Equivalently the bottom pairs are red-blue and are joined by any full binary tree.

## 3. Simultaneous equality

Substitution yields the lower bound

$$
\binom{k}{2}\frac{4t^3+2t}{3}+2\binom{k}{3}t^3
=\frac{n(k-1)(n^2+k)}{3k}.
$$

Partition the leaves into $t$ groups with one of each colour, give each group any binary tree, and join those trees arbitrarily. Each two-colour restriction has precisely the red-blue pairs above, so the lower bound is attained.

Conversely take an optimal tree. All two-colour gaps must vanish. If any cluster $S$ contains a colour at least twice, restrict to that colour and any other colour. The retained part of $S$ has at least two leaves and is a cluster in the restricted tree. Even if the original node disappears when unary nodes are suppressed, the least common ancestor of the retained leaves has exactly those leaves below it. The two colours must therefore occur equally often in $S$. Varying the second colour shows that $S$ contains the same number of every colour.

Start at the root, with $q=t$ copies of every colour. Stop at nodes with $q=1$. If $q>1$ and either child contains a repeated colour, that child is balanced across all colours. Subtraction gives the same property for its sibling. If neither child contains a repeated colour, $q=2$ and both children have exactly one of every colour. Induction gives the required $t$ groups. Their locations are unique for a given tree, since different clusters of size $k$ are disjoint.

## 4. Enumeration and complement

Anchor each group at its unique leaf of the first colour. Assigning the other colours gives $(t!)^{k-1}$ possible partitions. There are $R(s)$ rooted full binary trees on $s$ distinct labels with unordered children. To add a new label to a tree of size $s-1$, subdivide one of its $2s-4$ edges or add a new root. Deletion inverts this choice, giving $R(s)=(2s-3)R(s-1)$ and $R(1)=1$. Counting the tree on the groups and the trees inside the groups gives

$$
(t!)^{k-1}R(t)R(k)^t.
$$

For a complete graph every triple contributes two and every pair contributes two for its endpoints. Thus every tree costs $2\binom{n}{2}+2\binom{n}{3}=(n^3-n)/3$. Subtracting the minimum above gives the maximum $k^2(t^3-t)/3$ on the disjoint union of $k$ equal cliques, with exactly the same optimizing trees. $\square$
