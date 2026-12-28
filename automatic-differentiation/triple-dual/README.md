# Three square-free directions in sixteen products

[Differentiation](../README.md) · [Lean construction](../../lean/Proofs/Triple.lean) · [Lower bound](../../lean/Proofs/Substitution.lean)

Compute value, three slopes, three pairs and one triple in order $1,X,Y,XY,Z,XZ,YZ,XYZ$ with $X^2=Y^2=Z^2=0$. For each output sum $A_iB_j$ over disjoint subsets with that union. Each direction goes left, right or unused, giving 27 direct products or 21 by repeating [seven products](../hyper-dual/).

Complementing the output gives the grouped third W power. [Chen et al.](https://arxiv.org/abs/1003.3059) and [Zuiddam, Theorem 12](https://arxiv.org/abs/1504.05597) establish complex rank 16. The rational construction attains it over the reals. Lean proves 16 suffice and at least 15 are necessary. Exclusion of 15 relies on the literature.

$$
3x_0^2 x_7+6x_0(x_1x_6+x_2x_5+x_4x_3)+6x_1x_2x_4.
$$

Use three ordered terms for the first monomial and $(x_1+x_2+x_4)^3/4$. For $(u,v,w)$ equal to $(1,2,4),(1,4,2),(2,4,1)$ set $y=x_u+x_v-x_w$, $p=x_{7-u}+x_{7-v}$ and $D(r,s)=(r+s)^3+(r-s)^3$. Add four cubes per triple.

$$
-D(y,x_0-3p/4)/6+D(y/2,x_0+3p/4)/3.
$$

Cubes encode shared factors on three axes. Matrix order is fixed. [triple](../../benchmarks/products.py) shares signed sums and differences. `python3 -E -B -S check.py` checks all 512 coefficients and cost. [Measurements](../../benchmarks/README.md) at 768 give 68.521, 58.839 and 50.370 ms. [Raw comparison](../../benchmarks/) reverses at 256. Unequal-scale stability remains unproved.

Dropping the triple gives [minimum 14](../mixed-jets/README.md) for seven outputs. The [19-product precursor](../mixed-jets/proof.md#origin) computed eight outputs.
