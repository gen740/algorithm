# A 2×2 product inside permutation composition

[Comparison](README.md) · [Weights](nine.json) · [Lean](../../lean/Proofs/Relabel.lean) · [Literature](prior-art.md)

In order 012, 021, 102, 120, 201, 210, execute the right permutation first and aggregate products of weights by composite.

$$
z_k=\sum_{i\circ j=k}x_i y_j.
$$

The identity sums six inverse pairs. Direct evaluation takes 36 products. ID 272 had 34, changing basis gives ten and sharing a matrix block gives **nine, optimal over the rationals**.

## Recognizing the block

For weights w form $M(w)_{ij}=w_{i\circ j}$. Total and signed total have rank one. Four independent rank-two slices complete the basis at cost ten. Factor the first as $A_0B_0$. Recover $B_1$ from a shared column space and $A_1$ from a shared row space. Check the last slice is proportional to $A_1B_1$ and all six outputs independent. This follow-up test was manually designed without supplying representation matrices.

The first two [coordinate rows](nine.json) are scalars and the rest form the block. Number rows from zero.

$$
\begin{pmatrix}w_2z&w_3z\\ w_4z&w_5z\end{pmatrix}
=U(x)V(y).
$$

Stack the forms in row-major order.

$$
U= \begin{pmatrix}1&0&1&0&-1&-1\\0&1&0&1&-1&-1\\1&1&0&-1&0&-1\\1&1&-1&0&-1&0\end{pmatrix}
\qquad
V= \begin{pmatrix}1&0&1&0&-1&-1\\1&-1&1&-1&0&0\\0&1&-1&-1&1&0\\-1&1&0&0&1&-1\end{pmatrix}.
$$

Apply Strassen's seven and invert coordinates. [check.py](check.py) verifies sharing and all 216 coefficients at common scale six. Minimal scale is open.

## Why eight fail

[Pospelov, Theorem 7](https://arxiv.org/pdf/1003.4679#page=9) gives nine over the complex numbers from degrees 1,1,2. This lower bound transfers to the rationals. The known decomposition is $\mathbb Q[S_3]\cong\mathbb Q\oplus\mathbb Q\oplus M_2(\mathbb Q)$. The extracted left and right coordinates need not give the same isomorphism.

1. [Relabel](../../lean/Proofs/Relabel.lean) verifies `span` and `actX`. Project inputs and outputs to a two-dimensional representation and lift right matrix units to obtain left multiplication by X.
2. [BlockBound](../../lean/Proofs/BlockBound.lean) chooses six independent left forms among eight using the right unit. Dual inputs leave one private and two shared terms each.
3. [ThreeTerms](../../lean/Proofs/ThreeTerms.lean) projects each dual element to $X_i$. Its action on two columns has rank at most three, so $X_i$ is singular. If two use a shared term, cancel it in a linear combination. The same rank bound forces their determinant cross term to vanish.
4. A projection using both shared terms pairs to zero with all others, since projections using neither vanish. The determinant pairing is nondegenerate and the projections span, forcing that projection to vanish.
5. Each nonzero projection uses a private and one shared term. `traceTwo` derives from minors that the shared partial trace determines the projection up to scale. Two shared terms span at most two dimensions, contradicting four.

`Relabel.minimum` combines the certificate with this independent lower bound. Priority of the proof is open.
