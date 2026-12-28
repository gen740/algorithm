# Coefficient magnitude two resolves all 144 four-product cases

[Index](../README.md) · [Exhaustive check](check.py) · [Lean counts and examples](../../lean/Proofs/Cubes.lean)

Each ternary 2×2×2 target has eight entries, hence $3^8=6,561$ tables. A term $u\otimes v\otimes w$ distributes $(u^\top a)(v^\top b)$ with weights w. Bound all three factors. Increasing the allowed magnitude from one to two saves one product in 1,040 cases, 896 from three to two and 144 from four to three. [Tensor squares](../dyadic-square/README.md) show a difference for 1,024 tables under different rules.

| Ternary | Integer | Rational | Minimum positive scale for at most two | Count |
|---:|---:|---:|---:|---:|
| 0 | 0 | 0 | 1 | 1 |
| 1 | 1 | 1 | 1 | 128 |
| 2 | 2 | 2 | 1 | 2,544 |
| 3 | 2 | 2 | 1 | 896 |
| 3 | 3 | 2 | 2 | 592 |
| 3 | 3 | 2 | 3 | 384 |
| 3 | 3 | 3 | Impossible | 1,872 |
| 4 | 3 | 3 | Impossible | 144 |

Magnitude two attains every integer minimum in this catalogue. Inverting two brings 592 additional cases to the rational optimum and inverting three too covers the last 384. The earlier experiment allowed only global doubling and improved sixteen cases.

## Three suffice for arbitrary integer tables

Choose a primitive integer matrix H orthogonal to both slices. Smith reduction gives $\mathrm{diag}(1,d)$. Apply inverse transpose transformations to paired matrices. Unimodular changes preserve integral rank-one matrices. The hyperplane $M_{11}+dM_{22}=0$ has the integral rank-one basis $E_{12},E_{21},(-d,1)^\top(1,1)$ since the last entry is one. The magnitude-two assertion only concerns the ternary targets.

## Scale for two products

For a rank-one flattening split off the primitive vector and factor the remaining matrix. Otherwise two products require two independent rational rank-one directions in the slice pencil. Find them from the determinant quadratic, including infinity. A pencil consisting solely of singular matrices would have a common left or right factor. Normalize the two directions to primitive integer matrices U,V and factor each into primitive vectors. Express both slices in U,V. The least common multiple of the four denominators is necessary since integer points on each line are integral multiples of the primitive matrix. It suffices by clearing the coefficients. Check the solutions against all eight entries.

## Two witness families

Decode ternary digits from least significant with 0,1,2 representing 0,1,−1 and output index fastest. Use inputs $(a,b),(c,d)$.

- 1094 combines $bd,(a-b)(c-d),(a+b)(c+d)$ with weights $(2,-1),(-1,0),(0,1)$.
- 3374 combines $(2b)d,(a-b)(c-d),(2a)c$ with weights $(0,1),(1,-1),(-1,0)$.

Signs, index and axis permutations cover all 144. Axis changes can alter reconstruction cost.

## Verification and prior work

`python3 -E -B -S check.py` enumerates one and two ternary terms, subtracts one term to test three, and checks larger-coefficient witnesses. Four direct input products suffice. Compare [Bhargava](https://annals.math.princeton.edu/wp-content/uploads/annals-v159-n1-p03.pdf#page=6) on determinant forms and [Sumi et al.](https://arxiv.org/abs/1306.0708) on field classification. Pencil and Smith methods are known. Priority of the distribution and general lemma is unsettled. [Square comparison](../dyadic-square/)
