# Finite fields, integer scales and the interpolation determinant

[Problem](README.md) · [Two-variable proof](../../lean/Proofs/SmallFields.lean)

## Why scale six fails

An eight-product integer plan returning d times all eight outputs exists exactly when twelve divides d. For nonzero d, divide out over the rationals. Independence leaves no extra dimension. [equalSlots](../../lean/Proofs/SmallFields.lean) forces every product matrix M to agree on entries belonging to the same output. [collapse](../../lean/Proofs/SmallFields.lean) merges x and Dx when all nonzero field elements square to one. Thus reduction modulo two or three gives `sixDivides`.

In the basis $1,x,y,xy$ numbered from zero put $A=M_{01},B=M_{02},C=M_{23},E=M_{13}$ for x, y, Dx, Dy. Rank-one minors and $M_{11}=M_{22}$ imply $A^2=B^2,C^2=E^2,AC=BE$. Therefore $(A-C)^2=(B-E)^2$. Modulo two the first difference vanishes. The sum of the differences is zero or twice an even integer. Every integer combination inherits divisibility by four. For the scaled x output this sum is d. Together with three this forces twelve. Zero is immediate.

[twelve](../../lean/Proofs/SmallFields.lean) checks all 128 positions at scale twelve. Multiplying its output weights realizes every multiple. [exactScale](../../lean/Proofs/Scale.lean) formalizes the argument. Powers of s suffice exactly when six divides s, since then twelve divides its square. See [folded convolution](../../convolution/folded-patch/README.md). Higher-dimensional prime exponents remain separate.

## All rank-one directions

For $h\ge1$, the $M=(h+2)2^{h-1}$ dimensional slice space consists of matrices constant on labels $(I\triangle J,|I\cap J|)$. Equality needs a rank-one basis. Symmetry forces proportional factors, so each direction has representative $vv^\top$ without extracting square roots.

- Normalize $v_\varnothing=1$. From $v_Iv_J=v_{I\cap J}v_{I\cup J}$ on disjoint pairs, coordinates multiply from singletons. Their squares coincide. Thus $v_I=t^{|I|}\prod_{i\in I}\epsilon_i$ with signs, all positive in characteristic two.
- If $v_\varnothing=0$, choose a smallest nonzero set. All sets of that size have equal squares. Two distinct ones would contradict the same relation by their smaller intersection. Only the full set survives, the infinity direction.

Conversely these belong to the space. Finite points give $\chi_S(\epsilon)t^{|S|+2m}$ and infinity selects only $(\varnothing,h)$. [Prior work](prior-art.md)

## Span dimension over finite fields

For odd q put $d=(q-1)/2$. The dimension of the rank-one span is

$$
r_q=2+\min(d,h-1)+\sum_{s=1}^h {h\choose s}\min(d,h+1-s).
$$

Remove the two independent endpoint coordinates. Walsh inversion separates S. The remaining Vandermonde ranks count consecutive powers at d nonzero squares, with $h-1$ columns for the empty set and $h+1-|S|$ otherwise. Compare [Bodur et al.](https://arxiv.org/pdf/2505.10068#page=5). Even q gives

$$
r_q=2+\min(q-1,2h-1).
$$

All signs coincide. After endpoints the exponents run from one to $2h-1$, even through the empty set and odd through a singleton. For $h\ge2$, M products are possible exactly for odd $q>2h-1$. Infinite fields need characteristic different from two.

| h | q | Directions | Span | M | M possible |
|---:|---:|---:|---:|---:|---|
| 2 | 2 | 3 | 3 | 8 | No |
| 2 | 3 | 6 | 6 | 8 | No |
| 2 | 5 | 10 | 8 | 8 | Yes |
| 2 | 9 | 18 | 8 | 8 | Yes |
| 3 | 3 | 10 | 10 | 20 | No |
| 3 | 5 | 18 | 17 | 20 | No |

At h=3 and q=5 this gives at least 21, without adding the entire span deficit. At h=2 the [integer nine](family.py) proves exactness at q=2,3.

## Localization and determinant

At h=1 three products always suffice by sharing the sum product. For $h\ge2$ invert every prime through $2h-1$. Omitting any such prime permits reduction to its prime field where M fails. Extension fields cannot remove that obstruction. This model restricts all linear operations to the localization.

Use [general](family.py) at zero and $1\le t\le h, |U|\le h+1-t$. Entries of E are $(-1)^{|U\cap S|}t^{|S|+2m}$.

$$
|\det E|=
\prod_{t=1}^h\prod_{s=0}^{h+1-t}
\left((2t)^s\prod_{u=[s>0]}^{t-1}(t^2-u^2)\right)^{\binom hs}.
$$

Here $[s>0]$ is an indicator. Change the powers of D to monic Newton columns at successive squares. Sorting by first nonvanishing t gives block lower triangular form. Diagonal blocks multiply a restricted Walsh matrix by the column factors $t^s\prod_u(t^2-u^2)$. The [incidence factorization](README.md) contributes $2^s$ per S. At h=2,3 the determinants have magnitudes $2^{10}3^3$ and $2^{47}3^{12}5^4$. These exponents depend on the matrix.

`python3 -E -B -S audit.py` enumerates normalized vectors at eleven field settings including $\mathbb F_3[i]/(i^2+1)$. At h=2 over three elements union has ten directions spanning eight versus six spanning six here. Fraction-free elimination checks integer determinants for h=1 through 5. The arbitrary-h proof is written.
