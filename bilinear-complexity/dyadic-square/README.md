# When dyadic coefficients increase the cost of a tensor square

[Index](../README.md) · [Original tensors](../integer-cube/README.md) · [Lean counts](../../lean/Proofs/Cubes.lean)

For 1,024 of 6,561 tensors the cost rises, from four to seven in 384 cases and six to seven in 640. Group two copies of a ternary 2×2×2 tensor into a 4×4×4 map. Compare rationals with $R=\mathbb Z[1/2]$. Count isomorphic tables individually.

| Rational | Dyadic | Tables |
|---:|---:|---:|
|0|0|1|
|1|1|128|
|4|4|4,032|
|4|7|384|
|6|6|416|
|6|7|640|
|7|7|960|

The [hyper-dual case](../../automatic-differentiation/hyper-dual/README.md) fixes both squares at zero. [Keeping the parameter formal](../shared-square/README.md) requires additional outputs. Lean checks the [seven-product identity](../../lean/Proofs/Algebra.lean) and counts. The classification also uses [classical algebra bounds](https://www.sciencedirect.com/science/article/pii/0024379583901659). The count extends an earlier argument for forty representatives.

## Classification

Separate the zero map. A rank-one flattening splits off a vector using a unit entry. The remaining matrix rank squares. Otherwise choose slices A,B, swapping or adding to make $\det A$ a unit. Put $H=\operatorname{adj}(A)B$ and change slices to $I,J=2H-\operatorname{tr}(H)I$. Then $J^2=DI$ for $D=(\operatorname{tr}H)^2-4\det H$. A basis $w,Jw$ realizes quadratic algebra multiplication. `python3 -B check.py` checks unit conditions and counts for every table.

The square multiplies in $R[x,y]/(x^2-D,y^2-D)$. Use the basis $1,u=x+y,v=x-y,z=xy$. Then $uv=0,uz=Du,vz=-Dv$.

$$
p_i=a_ib_i\ (0\le i<4),\quad p_4=(a_0+a_3)(b_0+b_3),
$$

$$
p_5=(a_0+Da_3+a_1)(b_0+Db_3+b_1),\quad
p_6=(a_0-Da_3+a_2)(b_0-Db_3+b_2).
$$

For $c=p_4-p_0-p_3,s=p_0+D^2p_3$ return $(s+2D(p_1+p_2),p_5-p_1-s-Dc,p_6-p_2-s+Dc,c+2(p_1-p_2))$.

- At zero the four-dimensional local algebra needs seven by Alder–Strassen.
- An odd prime divisor of D gives the same obstruction by reduction since dyadic coefficients survive.
- For unit D evaluate at $y=\pm x$, using invertibility of $2x$. A square splits into four scalar products. A nonsquare gives two quadratic fields over the rationals and needs six by the same bound, attained by two triples.
- Over the rationals every nonzero D is a unit. Priority of the distribution is open.
