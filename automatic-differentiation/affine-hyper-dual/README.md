# Five products for two affine inputs

[Differentiation](../README.md) · [Implementation](../../benchmarks/products.py) · [Lean minimum](../../lean/Proofs/Optimal.lean)

For $A=a+bX+cY,B=e+fX+gY$ with square-zero directions, the output is $(ae,af+be,ag+ce,bg+cf)$. For $(1+2X+3Y)(4+5X+6Y)$ the mixed coefficient is 27. Recheck the zero-input assumption before chaining products.

Drop two zeros from the [seven-product formula](../hyper-dual/). Compute $ae$, $(b\pm c)(f\pm g)$ and $(a+b\pm c)(e+f\pm g)$. Subtract the first signed pair from the second to obtain $ae+af+be\pm(ag+ce)$. Half the difference within the first pair gives the mixed output. Nonzero directional scaling is reversible.

## Why four cannot work

Four independent outputs would require four rank-one matrices spanning

$$
\begin{pmatrix}p&x&y\\x&0&z\\y&z&0\end{pmatrix}
$$

Vanishing principal two-by-two minors force $x=y=z=0$, leaving only one rank-one direction. This proves minimality in the rational bilinear model. See [Park and Kim](https://doi.org/10.3390/math13243909) for hyper-dual extraction, [construction](../../lean/Proofs/Affine.lean) and [lower bound](../../lean/Proofs/Rank.lean). Priority remains uncertain.

`python3 -E -B -S check.py` checks 36 coefficients at three scales. [Measurements](../../benchmarks/) at 768 give 16.916 → 13.956 ms including scaling. At 256 direct evaluation wins. [Convolution](../../convolution/four-tap/) · [Independent masks](../mixed-jets/README.md)
