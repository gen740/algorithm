# What is already known about these cubic forms?

Literature check on 29 December 2026. We looked for the ordinary rank of the graph restriction, the equality criterion, and a decomposition or lower bound for the eight-variable four-cycle. The search included sparse and zero-pattern symmetric matrices, Jordan products, trace cubics, Waring decompositions, graph tensors and simultaneous diagonalization. It included preprints, searches for explicit formulas, and a citation search starting from [Chiantini et al.](https://openalex.org/W2624867227).

## The closest trace polynomials

[Chiantini, Hauenstein, Ikenmeyer, Landsberg and Ottaviani, *Polynomials and the exponent of matrix multiplication*](https://arxiv.org/pdf/1706.05074#page=2) study the trace cubic, its symmetric-matrix restriction and further restrictions. Theorem 1.3(3) already gives symmetric rank four for a full symmetric $2\times2$ matrix. This is exactly the one-edge polynomial here. The matching upper bound just adds these identities and isolated cubes.

For $4\times4$ matrices the distinction is visible in coordinates.

| Symmetric matrix space | Dimension | Condition |
|---|---:|---|
| Full | 10 | all entries allowed subject to symmetry |
| Traceless | 9 | sum of diagonal entries zero |
| Zero diagonal | 6 | every diagonal entry zero |
| Four-cycle in this study | 8 | diagonal free, entries $01$ and $23$ zero in the chosen ordering |

A lower bound on a larger space does not automatically restrict to a smaller one. A lower bound for Waring rank alone also does not exclude products with three different factors. The [proof](proof.md) treats ordinary rank directly.

## Method and terminology

The use of commuting matrices in rank lower bounds has a long history. See [Koiran, *On tensor rank and commuting matrices*](https://arxiv.org/abs/2006.02374) for the framework and references to Strassen's work. The specific question here is what a substitution attaining the dimension bound would force on the incident edges. We give a coordinate-kernel argument and then restore the omitted terms.

The [graph tensors of Christandl, Vrana and Zuiddam](https://doi.org/10.1007/s00037-019-0172-8) have a tensor factor per vertex. In this note there are always three factors, each with coordinates for all vertices and edges. Even for a cycle the two rank questions differ.

## Status

We found no earlier statement of the matching criterion or the exact ordinary rank 13 for this restriction. The trace construction, the one-edge identity and the matrix methods have precedents. The earlier internal upper bound of 13 was already available before the strict lower bound. No worldwide priority or general formula for all nonmatching graphs is asserted.
