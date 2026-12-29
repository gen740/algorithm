# Ordinary rank of the skew little Coppersmith–Winograd tensor

[All studies](../../README.md) · [Proof](proof.md) · [Executable construction](check.py) · [Earlier results](prior-art.md) · [Manifest](SHA256SUMS)

For positive even $q$ the alternating three-form

$$
T_q = c\wedge\left(e_1\wedge e_2+\cdots+e_{q-1}\wedge e_q\right)
$$

has **ordinary tensor rank $\lceil 7q/3\rceil$** over every field of characteristic different from two. Here $c,e_1,\ldots,e_q$ are independent coordinate forms. [Conner et al., Eq. (6)](https://arxiv.org/pdf/1909.04785#page=6) identify the tensor. The claim here concerns its exact decomposition into products of three linear forms, one on each port.

| $q$ | Separate five-term determinants | Joint optimum |
|---:|---:|---:|
| 2 | 5 | 5 |
| 4 | 10 | 10 |
| 6 | 15 | 14 |
| 8 | 20 | 19 |
| 12 | 30 | 28 |
| 24 | 60 | 56 |

Equivalently let two independent inputs be $x,y$ with center coordinate 0. Write $[i,j]=x_i y_j-x_j y_i$. Return all $[0,i]$ for $1\le i\le q$ and **one** sum $[1,2]+[3,4]+\cdots+[q-1,q]$. These are the slices of $T_q$ up to a permutation and signs. The cost counts scalar products between input linear forms. Linear recombination is free.

## How three determinants save a product

For $q=6$, the first group of six products recovers three center minors together with a contaminated version of one outer minor. The second group recovers the other three center minors and a second contaminated outer minor. Two final products cancel both errors while adding the third outer minor. The [identities](proof.md#upper-bound) have integer coefficients. Computing all three outer minors **separately** would be a different task.

The [lower bound](proof.md) allows unrestricted changes of coordinates and products mixing all planes. It also forces a structural condition when $6\mid q$. In every optimal decomposition the product matrices, projected off the center on both inputs, span exactly $q$ dimensions.

A more general problem requests every center minor but replaces the last sum by any alternating matrix of rank $k$ on the other coordinates. Its cost is $2q+\lceil k/3\rceil$. With $k<q$ this differs from the three-form alone, whose support omits the unused directions.

## Reproduce

From the repository root run

```sh
python3 -EBS tensor-rank/skew-cw/check.py
shasum -a 256 -c tensor-rank/skew-cw/SHA256SUMS
```

`terms(q,k)` returns integer triples of coefficient vectors. Multiply the first and second input linear forms and add the product to the outputs with the third vector as weights. The checker expands 3,153,752 ordered coefficients in 255 canonical cases with $1\le q\le30$ and every allowed $k$, and rejects a deliberately reversed sign. The general lower bound is a mathematical proof, without proof-assistant verification.

The construction grew out of three five-product determinants sharing one coordinate in a development calculation. The grouping, proof and recognition rule were designed explicitly. A learned selector did not produce the theorem. We make no claim about priority, runtime, border rank or a matrix multiplication exponent.
