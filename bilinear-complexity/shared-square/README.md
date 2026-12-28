# One product for all values of a shared square parameter

[Index](../README.md) · [Lower bound](../../lean/Proofs/OutputBound.lean) · [Two-variable theorem](../../lean/Proofs/SmallFields.lean) · [Prior art](prior-art.md)

Let $x_i^2=D$ for h commuting variables. Use the same D-independent input matrices throughout. Return every coefficient as a polynomial in D with ordered products of whole matrices.

$$
C_S(D)=\sum_{m=0}^{h-|S|} c_{S,m}D^m,\qquad
c_{S,m}=\sum_{I\triangle J=S,\ |I\cap J|=m}a_I b_J.
$$

At $D=0,1,-1$ this gives disjoint subset convolution, XOR and multicomplex multiplication. At h=2 these three evaluations determine all coefficients with division by two. The basis $1,x,y,xy$ has 3,2,2,1 output coefficients respectively. Fixing D leaves just four outputs.

| Variables | Minimum | Required primes | Evidence |
|---:|---:|---|---|
| 2 | 8 | 2, 3 | Both directions in Lean |
| 3 | 20 | 2, 3, 5 | Lean product lower bound, written construction and denominators |
| 4 | 48 | 2, 3, 5, 7 | Same |

For two variables, [denominators](../../lean/Proofs/SmallFields.lean) permits powers of s exactly when six divides s. At a fixed integer scale [twelve must divide the scale](field-audit.md#why-scale-six-fails), so six fails while 36 works. [Folded patch](../../convolution/folded-patch/README.md) · [Timings](../../benchmarks/README.md)

The [quadratic square](../dyadic-square/) and shared-output search prompted this follow-up problem. The interpolation order and necessity proof came later. [Field analysis](field-audit.md)

| h | Input length | Rational minimum | Expanded terms |
|---:|---:|---:|---:|
| 2 | 4 | 8 | 16 |
| 3 | 8 | 20 | 64 |
| 4 | 16 | 48 | 256 |
| 8 | 256 | 1,280 | 65,536 |

## Construction for all positive h

The output supports are disjoint and nonempty. Choose m common positions outside S. Independence gives the lower bound

$$
M=\sum_{S}(h+1-|S|)=(h+2)2^{h-1}.
$$

[general](family.py) evaluates both inputs at $x_i=(-1)^{[i\in U]}t$ and takes their product.

$$
P_U(t)=\sum_S(-1)^{|S\cap U|}t^{|S|} C_S(t^2)
$$

1. Obtain $C_\varnothing(0)$ in one product.
2. At $t=1,\ldots,h$ set $d=h+1-t$. Evaluate only $|U|\le d$. Subtract previously recovered contributions with $|S|>d$.
3. The remaining Walsh matrix factors as $Z\,\mathrm{diag}((-2)^{|T|})Z^\top$ with $Z_{U,T}=[T\subseteq U]$, by summing over subsets of the intersection. The index family is downward closed. Two subset Möbius inversions and diagonal scaling suffice.
4. Divide by $t^{|S|}$ and store $C_S(t^2)$. At $|S|=d$ there are enough points to interpolate. Include zero for the empty set.

Every S participates exactly as often as required. Transforms, corrections and Newton interpolation cost $O(h^2 2^h)$ field operations excluding bit growth. Compare [subset convolution](https://arxiv.org/abs/cs/0611101).

## Denominators

With two invertible, the construction needs only primes through $2h-1$ since $t^2-u^2=(t-u)(t+u)$ for $0\le u<t\le h$. Conversely reduce modulo an unavailable odd prime $p\le2h-1$. At equality every product must be a rank-one member of the output slice space. By [classification](field-audit.md) it is a multiple of a signed evaluation or the top endpoint. For singleton S the coordinates $(S,0)$ and $(S,(p-1)/2)$ agree by $t^p=t$ or both vanish. This contradicts spanning independent coordinates.

## Two-variable implementation

`eight` uses $y=\pm x$, sharing endpoints and evaluating at 1,−1,2 per line. `nine` uses 0,1 and infinity independently per variable without division. [Measured](../../benchmarks/) at 768 for all three D values, separate 6+7+4 took 50.619 ms, eight took 30.534 and nine took 26.779. Single-D tasks require separate comparison.

`python3 -E -B -S check.py` compares all ordered basis pairs through four variables, three rational examples each at five through eight, both short plans and six rank-one directions modulo three. Floating-point stability remains unproved.
