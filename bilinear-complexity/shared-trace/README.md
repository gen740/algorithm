# Matrix products sharing their half-trace

[Bilinear complexity](../README.md) · [General proof](proof.md) · [Coefficient checker](check.py)

For every positive integer $m$, the standard shared-trace product has **ordinary tensor rank $6m+1$** over the rationals, reals and complex numbers. Each input has $3m+1$ independent coordinates. A product multiplies one linear form on each input. The forms may mix any blocks, and linear operations are free.

## What is computed?

Write $\tau(M)=\operatorname{tr}(M)/2$ and $M_0=M-\tau(M)I$. The left matrices $M_i=aI+X_i$ share the scalar $a$. The right matrices $N_i=bI+Y_i$ share $b$. All $X_i,Y_i$ are independent trace-zero $2\times2$ matrices. For $P_i=M_iN_i$, return

$$
\left(\sum_{i=1}^m\tau(P_i)+(1-m)ab,\quad (P_1)_0,\ldots,(P_m)_0\right).
$$

There is just one scalar output. For two blocks it equals $\tau(P_1+P_2)-ab$. With three it equals $\tau(P_1+P_2+P_3)-2ab$.

| Blocks | Coordinates per port | Separate seven-product formulas | Exact shared cost |
|---:|---:|---:|---:|
| 1 | 4 | 7 | 7 |
| 2 | 7 | 14 | 13 |
| 3 | 10 | 21 | 19 |
| 4 | 13 | 28 | 25 |
| $m$ | $3m+1$ | $7m$ | $6m+1$ |

## Where the shared product goes

One of [Strassen’s seven products](https://doi.org/10.1007/BF02165411) multiplies the traces. It contributes $4abI$ in every block. The six remaining products recover $P_i-4abI$, which already has the right trace-zero part. At three blocks, summing the remaining half-traces leaves a correction of $(12-2)ab=10ab$. A single multiplication supplies it.

More generally replace the scalar output by $\sum_i\mu_i\tau(P_i)+\lambda ab$ with all $\mu_i\ne0$. The remaining correction is $(4\sum_i\mu_i+\lambda)ab$. The [theorem](proof.md) proves that the cost drops to **exactly $6m$** precisely when this coefficient vanishes. In the proof the scalar weight is written $\kappa=\lambda+\sum_i\mu_i$.

## Why fewer products cannot work

The [lower bound](proof.md) starts with an arbitrary decomposition into $6m$ products. On the affine slice $a=1$, intersections of the first factors give points where many products vanish. Comparing the number of vanishing terms with the number of singular matrix blocks singles out a vertex. A count of roots along a line through it forces equality in a slice rank bound. Cyclic symmetry then forces the exceptional scalar coefficient above.

Run the following from the repository root with standard Python.

```sh
python3 -E -B -S bilinear-complexity/shared-trace/check.py
```

The checker compares every ordered coefficient for selected sizes and weights using rational arithmetic. The written proof covers all positive block counts. It does not determine border rank, numerical stability or runtime.
