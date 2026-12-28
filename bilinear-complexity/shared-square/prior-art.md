# Prior work on a common square

[Problem and proof](README.md) · [Scale twelve](field-audit.md#why-scale-six-fails) · [Finite fields](field-audit.md)

Review of 28 December 2026. The rational count follows readily from interpolation. More specific questions concern an explicit schedule attaining M products and $O(h^2 2^h)$ field operations together, the necessary primes for every plan and the integer lattice obstruction beyond reductions modulo two and three. Compare [Wang](https://arxiv.org/abs/2603.07280). Priority remains unresolved.

## Equivalent formulations

The inputs are independent of D. Outputs retain both symmetric difference S and intersection size m. Equivalently keep total degree $|S|+2m$ in graded XOR, convolve on the sumset of $(|I|,I)$ in $\mathbb Z\times(\mathbb Z/2)^h$, or multiply multiaffine forms keeping the common square formal. A single specialization loses information. Three values $0,\pm1$ suffice only through degree two in D.

[Covanov](https://arxiv.org/pdf/1705.07728#page=4) describes the rank-one spanning formulation. Disjoint supports force M. Independent Walsh characters separate S, then distinct powers of t separate m. Thus M independent evaluation rows exist over the rationals. Efficient selection and inversion require additional work. [van der Hoeven and Lecerf](https://www.texmacs.org/joris/sparsemult/sparsemult_bis.pdf#page=15) treat known sparse support, while the group here includes order-two components. [Dyn and Floater](https://doi.org/10.1016/j.jat.2013.09.008) address lower sets (abstract consulted).

## Union versus symmetric difference

[Björklund et al.](https://arxiv.org/abs/cs/0611101) discuss ranked transforms. [adamant](https://codeforces.com/blog/entry/92153) retains union and intersection size. [AtCoder](https://info.atcoder.jp/entry/algorithm_lectures/division_free_xor_convolution) changes $x_i^2=1$ to $y_i^2=2y_i$.

Over the rationals for $h\ge2$, independent invertible changes on the three axes preserve whether projective left factors of rank-one slices contain a line. The union version contains the line through the empty and first singleton coordinates. For symmetric difference [classification](field-audit.md) leaves only one point at infinity. Normalize the affine part of a hypothetical line at the empty set. Singleton squares coincide. One nonconstant singleton forces all to vary, giving a quadratic pair coordinate. Otherwise every coordinate is constant. Both contradict a line. More general reductions remain possible.

## Other comparisons

- [Bodur et al., Theorem 3](https://arxiv.org/pdf/2505.10068#page=5) recover collisions on nonzero evaluation points by exponent reduction modulo $(q-1,2,\ldots,2)$. The endpoints and exhaustive rank-one classification need separate arguments.
- [Randriambololona](https://arxiv.org/pdf/1912.06627#page=19) relates multiplication to quadratic hulls. Here input and output dimensions differ.
- [Kaminski and Bshouty](https://doi.org/10.1145/58562.59306) (bibliography and abstract) and [Wang §1.2](https://arxiv.org/abs/2603.07280) address small-field interpolation. Univariate multiplication needs $2h+1$ evaluation points against $q+1$ available. The numerical threshold agrees for odd q while the allowed factors differ.
- [Brand et al.](https://arxiv.org/pdf/2505.22410) consider local tensor products. Here one degree axis is shared. [Zuiddam](https://arxiv.org/abs/1504.05597) gives rank 16 for three W copies at fixed zero. Twenty products return all degrees.

The review covered ranked convolution, sumsets, W powers, lower sets, Schur squares, evaluation codes and small-field multiplication in English, Japanese and Chinese. A general theorem specializing to this map would also count as prior work. Assess the rank, schedule and denominator obstruction separately.
