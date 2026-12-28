# One puncture preserves XOR convolution rank

[Comparison](../../bilinear-complexity/slice-bases/README.md) · [General proof](../../lean/Proofs/Puncture.lean) · [Seven-coordinate case](../../lean/Proofs/Hole.lean) · [Prior work](../../bilinear-complexity/slice-bases/prior-art.md)

Delete 111 from both inputs and the output at length eight. Direct evaluation uses 43 products, the saved best 29 and a new basis 14. Padding 111 with zero yields **eight, exactly optimal**.

## Rational rank

For $d\ge2$ remove nonzero p from $G=\{0,1\}^d$ to obtain S. Define $\chi_t(i)=(-1)^{t\cdot i}$. Use one product for each $t\in G$.

$$
P_t=\left(\sum_{i\in S}\chi_t(i)x_i\right)
    \left(\sum_{j\in S}\chi_t(j)y_j\right)
$$

Return $2^{-d}\sum_t\chi_t(k)P_t$. Bitwise orthogonality selects $i\oplus j=k$. [Puncture.walsh](../../lean/Proofs/Puncture.lean) proves the upper bound.

Choose $a\ne0,p$ and $b=a\oplus p$. Then $e_a^2=e_0$ and $e_a e_b=0$.

$$
(e_a e_a)e_b=e_b,\qquad e_a(e_a e_b)=0.
$$

With only as many terms as outputs, substituting the left unit makes the two square transformations mutually inverse. All left multiplications would be diagonal in the same basis. Acting on $e_a$ in opposite orders instead gives zero and $e_b$. [Hole.gap](../../lean/Proofs/Hole.lean) formalizes the contradiction, also implied by [Strassen commutation](https://arxiv.org/abs/1504.03732). At dimension one the unit alone needs one product.

## Without division

For a downward-closed mask family S form one product per interval $s\subseteq t\in S$.

$$
P_{s,t}=\left(\sum_{s\subseteq a\subseteq t}x_a\right)
        \left(\sum_{s\subseteq b\subseteq t}y_b\right)
$$

Collect terms with intersection l and union u by

$$
\sum_{l\subseteq s\subseteq t\subseteq u}
 (-1)^{|s|-|l|+|u|-|t|} P_{s,t}.
$$

Signs cancel extra intersection and missing union bits. Add to output $l\oplus u$. For each unordered exceptional pair whose union is missing but symmetric difference remains, add $(x_a+x_b)(y_a+y_b)$ minus the two saved diagonals. At ID 19, 011 and 101 need output 110 despite union 111.

| ID | Maximal masks | Saved | Saved unit scale | Intervals | Exceptions | Integer plan |
|---|---|---:|---:|---:|---:|---:|
| 18 | 7 | 43 | 58 | 27 | 0 | 27 |
| 19 | 3,5,6 | 29 | 38 | 19 | 3 | 22 |
| 20 | 3,6,12 | 27 | 37 | 21 | 0 | 21 |
| 21 | 3,5,9 | 27 | 38 | 21 | 0 | 21 |
| 22 | 3,12 | 21 | 29 | 17 | 0 | 17 |
| 23 | 3,4,8 | 15 | 20 | 13 | 0 | 13 |
| Total | | **162** | **220** | 118 | 3 | **121** |

[SliceData](../../lean/Proofs/SliceData.lean) and [SliceExtra](../../lean/Proofs/SliceExtra.lean) certify `intervalOk18` through `intervalOk23` at scale one. General inclusion-exclusion is a written proof. Integer minima remain open. [Hole.minimum](../../lean/Proofs/Hole.lean) certifies the rational case 19.
