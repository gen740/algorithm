# Earlier work on twelve-key sorting

[Statement](README.md) · [Proof](proof.md) · [Literature on simultaneous optimality](../eleven/prior-art.md)

**Worst case.** The optimum of 30 comparisons for twelve keys is classical. Wells excluded 29 and Ford–Johnson achieves 30. See [Stober and Weiß, p. 1](https://arxiv.org/pdf/2206.05597#page=1). We include a height check so the simultaneous optimum can be verified locally. We claim no improvement in worst-case complexity.

**Uniform mean.** The optimum for arbitrary binary trees with $12!$ leaves is the [coding bound](https://oeis.org/A117627). Requiring a comparison of two keys at each node raises the minimum by 18,969,600 in total. Dynamic programming over comparison states has precedents in [Hofri (2013)](https://doi.org/10.1145/2444016.2493373) and [AbouEisha, Chikalov and Moshkov (2016)](https://doi.org/10.1016/j.dam.2015.10.030). The latter study computes the eight-key mean and considers the worst case among mean optimizers. [Peters and Procaccia (2021), p. 2](https://cdn.aaai.org/ojs/16709/16709-13-20203-1-2-20210518.pdf#page=2) report exact uniform mean optima through ten keys.

**Which mean-optimal trees have optimal height?** The [eleven-key study](../eleven/README.md) gives a size at which none do, answering Knuth's existence question. The twelve-key result gives both kinds of tree at the same optimal mean. We also determine every possible depth histogram, including the missing count at depth 27. Sorting network size, expected swaps and the average of a prescribed insertion method all measure different quantities.

**Search scope.** On 29 December 2026 UTC we checked the references above and searched indexed papers, preprints and public code for twelve-key optimal average sorting, minimum external path length, simultaneous mean and worst-case optimality, the specific total, mean and histogram counts. We found no earlier matching twelve-key mean or histogram classification in these searches. This does not establish priority. We welcome earlier references.
