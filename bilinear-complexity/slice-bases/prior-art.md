# Low-rank bases and related algorithms

[Study](README.md) · [Permutations](permutations.md) · [XOR](../../convolution/punctured-xor/README.md) · [Negacyclic](../../convolution/wrap-three/README.md)

Review of 28 December 2026. Comparisons include direct consequences of older results. Mathematical novelty, automation and formal verification are separate questions.

| Observation | Prior result and boundary |
|---|---|
| Greedy basis | [Nakatsukasa, Soma and Uschmajew](https://arxiv.org/pdf/1503.08601#page=7) give the principle. The finite dictionary here can include a kernel and gives no global minimum |
| Nine for permutations | [Pospelov](https://arxiv.org/pdf/1003.4679#page=9) and [Alder–Strassen](https://ir.cwi.nl/pub/25695/LALG8327.pdf#page=9) explain 1+1+7 from the trivial, sign and two-dimensional representations. The sum-zero subspace is rational |
| Four rank-two slices | [Ye and Lim](https://arxiv.org/abs/1601.00292) relate structured matrices and tensors. The fourth-slice closure test deserves separate comparison |
| Union, intersection, divisors | [Covering products](https://arxiv.org/abs/cs/0611101) and [Möbius inversion](https://arxiv.org/abs/1603.03889) explain these plans |
| Punctured XOR | [Commutation](https://arxiv.org/abs/1504.03732) excludes output-size rank. Zero padding matches the next integer |
| Interval correction | [Karatsuba-type XOR](https://qiita.com/Suu0313/items/ccc7a7ccd94a3814b36d) handles a full cube. Missing unions require corrections in the six cases |
| Negacyclic four | [Winograd-type methods](https://encyclopediaofmath.org/wiki/Winograd_small_convolution_algorithm) and [Ye and Lim §8](https://arxiv.org/abs/1601.00292) explain the cyclic connection |
| Integer scale | [Complexity theorem](https://eng.libretexts.org/Bookshelves/Electrical_Engineering/Signal_Processing_and_Modeling/Fast_Fourier_Transforms_%28Burrus%29/06%3A_Winograd%27s_Short_DFT_Algorithms/6.04%3A_Winograd%27s_Complexity_Theorems) · [Finite-field bounds](https://arxiv.org/abs/2603.07280). The latter provides context only |

At a puncture choose two indices summing to the missing one. Their actions fail to commute on the first index, while the unit gives an invertible slice. For the three-point problem $x^3+1=(x+1)(x^2-x+1)$ gives one plus three over the rationals. Modulo three the local algebra needs five. Integer sufficiency also requires [explicit formulas](../../convolution/wrap-three/README.md).

Joint sharing can beat a sum of basis ranks as in ID 272. The review covered matrix subspaces, group algebras, tensor decompositions and convolution. The 89 cases compare against saved plans. No exhaustive ranking, priority or first formalization is claimed.
