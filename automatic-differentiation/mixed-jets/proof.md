# Matching upper and lower bounds for mixed jets

[Examples](README.md) · [Prior work](prior-art.md) · [Specification](../../lean/Proofs/Jet.lean) · [Lower bound](../../lean/Proofs/JetLower.lean) · [Construction](../../lean/Proofs/JetUpper.lean)

Let $d\ge1$, $E=\{(i,j):0\le i<j<d\}$ and $q=\binom d2$. Use independent mixed masks $L,R\subseteq E$. Other mixed inputs vanish. The empty index denotes the constant.

$$
\begin{aligned}
C_{\emptyset} &= A_{\emptyset}B_{\emptyset},\\
C_i &= A_i B_{\emptyset}+A_{\emptyset}B_i,\\
M_{ij} &= A_i B_j+A_j B_i,\\
C_{ij} &= M_{ij}+A_{ij}B_{\emptyset}+A_{\emptyset}B_{ij}.
\end{aligned}
$$

The rank is $2+d+q+|L|+|R|$ outside characteristic two. The lower bound holds in every characteristic. Zero directions require only one product. [spec and Plan](../../lean/Proofs/Jet.lean) require the following for each ordered input pair and output in a finite plan.

$$
\sum_{t\in T}a_{tx}b_{ty}c_{tk}=\operatorname{spec}(x,y,k)
$$

Padding absent inputs by zero preserves rank by restriction and extension.

## Construction

Set $s_i=-1$ on S and 1 elsewhere. Compute

$$
P_S=\left(A_{\emptyset}+\sum_i s_i A_i\right)
    \left(B_{\emptyset}+\sum_i s_i B_i\right)
$$

Only empty, singleton and pair sets occur. Abbreviate subscripts for these sets.

$$
\begin{aligned}
M_{ij} &= (P_\emptyset-P_i-P_j+P_{ij})/4,\\
C_i &= (P_\emptyset-P_i)/2-\sum_{j\ne i}M_{ij}.
\end{aligned}
$$

The alternating difference preserves terms changing sign in both positions. The single difference contains the slope and its incident pairs. Subtract these and add the separate constant and present mixed inputs times the opposite constant. [mixed, first, ready and upper](../../lean/Proofs/JetUpper.lean) verify this construction.

## Elimination

A left mixed coordinate e has a nonzero coefficient against the right constant. Choose a product p using it. Set its left factor to zero by substitution, changing every factor to

$$
a'_{tx}=a_{tx}-\frac{a_{px}}{a_{pe}}a_{te}
$$

This removes p. Mixed output constant rows and columns can change. The value and slope outputs, the linear-by-linear blocks and the remaining mixed pivots survive. Only the right constant column changes, preserving right mixed inputs. Swap sides and repeat. [Rows, elim and peel](../../lean/Proofs/JetLower.lean) remove $|L|+|R|$ terms.

## One more than the output dimension

The $D=1+d+q$ remaining output matrices are independent. Read pairs at linear-by-linear positions, then value and slopes on the constant row. Equality would give a rank-one basis of their span. Each linear block is symmetric with zero diagonal. Its principal two-by-two minors force all off-diagonal entries to vanish in rank one. Thus all mixed weights vanish. The same minors involving the constant force slopes to vanish. Only the constant direction remains, insufficient for $d\ge1$.

[noOne and coreBound](../../lean/Proofs/JetLower.lean) express this as injectivity after removing one product contributing to a slope. See [edgeCard](../../lean/Proofs/Jet.lean), [JetLower.bound](../../lean/Proofs/JetLower.lean) and [JetUpper.minimum, affine and full](../../lean/Proofs/JetUpper.lean). Left and right coefficients may differ.

## Origin

The three-direction example came from a search over human-chosen axis permutations. It split 27 terms into one triple and four groups of six, giving $3+4\cdot4=19$ products after an earlier 21. [The eight-output minimum](../triple-dual/README.md) is 16. Four signs separate three unordered pairs in each group. The sign construction for arbitrary d and its proof came from subsequent analysis.
