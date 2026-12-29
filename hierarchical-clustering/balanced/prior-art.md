# Known construction and the remaining optimality question

Literature check on 29 December 2026. The search covered complete bipartite and multipartite graphs, Turán graphs, independent sets under joins, unions of cliques, hierarchical clustering on cographs, complements, and factorized or well-behaved graphs. Names matter here because the maximization question on the complement is exactly equivalent.

## Precedents

* [Dasgupta, *A cost function for similarity-based hierarchical clustering*, Theorem 3](https://arxiv.org/pdf/1510.05043#page=6) gives the cost of a clique independent of the binary tree. This covers $t=1$ and gives the complement identity.
* [Høgemo, Paul and Telle, *Hierarchical Clusterings of Unweighted Graphs*, Definitions 2 and 3](https://drops.dagstuhl.de/storage/00lipics/lipics-vol170-mfcs2020/LIPIcs.MFCS.2020.47/LIPIcs.MFCS.2020.47.pdf#page=4) give the factorized construction and define the question of its optimality. Apply it to $k$ disjoint copies of $K_t$. Split the copies alike and group corresponding vertices. On the complement, this is precisely the construction with one vertex from each part per group. Its cost follows by scaling the clique cost. The same work covers bipartite component graphs, hence $t\le 2$, and proves a result for the prism. The relevant component graph here is $K_t$, even if the **complement** in our problem has just two parts. Their general counterexample shows why the construction by itself does not prove optimality.
* Accounting for the objective by triples is also established. See e.g. [Chami et al., *From Trees to Continuous Embeddings and Back*](https://proceedings.neurips.cc/paper/2020/file/ac10ec1ace51b2d973cd87973a98d3ab-Paper.pdf#page=3).

## Scope of the result

We compared the above with later work, including [Høgemo's 2025 thesis](https://nva.sikt.no/registration/0198f0ec15f6-0e9bdfd3-5550-4350-bbb6-bbaa99795a2d), [Høgemo et al. on graph parameters](https://arxiv.org/abs/2105.12093), [Rahgoshay and Salavatipour on bounds](https://arxiv.org/abs/2111.06863) and [Sun on the cardinality constraint](https://arxiv.org/abs/2609.07205). We also screened citations of the [MFCS paper](https://openalex.org/W3047807847).

We did not locate a proof for arbitrary positive $k,t$ that every clique $K_t$ is max-well-behaved, or the classification of all ties in this setting. The [pairwise gap identity](proof.md) proves that property, forces the shape of every optimal tree, and permits counting the optima. The construction and the cost of that construction have prior art. Priority for the optimality and classification claims remains open.
