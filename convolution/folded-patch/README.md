# Folding two corners of a 2×2 convolution

[Home](../../README.md) · [Coefficient proof](../../bilinear-complexity/shared-square/field-audit.md) · [Replay](check.py) · [Lean](../../lean/Proofs/Patch.lean)

Replace the upper-right and lower-left entries of the 3×3 result with their sum. Eight independent outputs need nine products with integer or dyadic linear maps. Allowing division by both two and three reduces the minimum to eight. A product multiplies one linear form from each input. Programs with arbitrary truncating division fall outside this model.

## Two-step example

Give weights to staying, moving right, down or diagonally. Multiply weights along a path and sum by destination.

```text
1  2       5  6          5  16  12
3  4   *   7  8    →    22  60  40
                        21  52  32
```

Combine 12 and 21 into 33. The ordered result is (5, 33, 32, 16, 52, 22, 40, 60). One additional product $2\cdot6$ restores both corners by subtraction.

## Two diagonals

Write $A=a+bx+cy+dxy$ and similarly B. Equate the squares of x and y to a formal D. Only $C_{20}$ and $C_{02}$ merge.

$$
AB=C_{00}+(C_{20}+C_{02})D+C_{22}D^2
 +(C_{10}+C_{12}D)x+(C_{01}+C_{21}D)y+C_{11}xy .
$$

[Projection](../../lean/Proofs/Patch.lean) checks the sixteen pairs against the [shared-square proof](../../bilinear-complexity/shared-square/README.md). Restrict to $y=\pm x$. Share the two endpoint coefficients of both quartics. At 1, −1 and 2 subtract the endpoints to get $u,v,w$ per restriction. Six times the interior coefficients are $6u-2v-w,3(u+v),w-3u-v$. Sums and differences yield twelve times the desired outputs using $2+3+3=8$ products.

[Scale.exactScale](../../lean/Proofs/Scale.lean) proves that any integer eight-product plan needs scale divisible by 12. [Why six fails](../../bilinear-complexity/shared-square/field-audit.md#why-scale-six-fails). [Patch.minimum](../../lean/Proofs/Patch.lean) shows that allowing powers of a positive denominator s gives eight exactly when six divides s. Allowing powers of six includes 36, unlike fixing scale six.

[Wang et al.](https://doi.org/10.3390/e27050506) study two-dimensional Karatsuba sharing. Here the question concerns folded output and allowed division. Run `python3 -E -B -S convolution/folded-patch/check.py` from the root for all 6,561 ternary inputs, both plans and full recovery. No general imaging speed claim follows.
