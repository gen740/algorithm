# A sharp bound for alternating stars with one extra slice

[Study](README.md) · [Product generator](check.py) · [Related work](prior-art.md)

Let $F$ be any field of characteristic different from two. Let $H$ have basis $e_1,\ldots,e_q$, where $q>0$, and set $U=Fc\oplus H$. Write $uv$ for $u\otimes v$, $u\wedge v=uv-vu$, and let $J\in H\otimes H$ be alternating of matrix rank $k$. We identify matrices with bilinear forms on the duals, using the same basis on the two sides.

**Theorem.** The minimum number of arbitrary rank-one matrices whose span contains

$$
M=(c\wedge H)+FJ
$$

is $2q+\lceil k/3\rceil$. Zero outputs may be omitted.

Indeed a list of products with the requested matrices in its span gives a tensor decomposition by collecting each product's output coefficients. Conversely, slicing a tensor decomposition gives such a list. If $k=q$, contraction of $c\wedge J$ by the dual coordinate of $c$ gives $J$, and contraction by $H^*$ spans $c\wedge H$. This proves the claimed ordinary rank of the three-form. We use the alternating sum over permutations with no factorial normalization.

## Upper bound

By simultaneous change of basis write $J=e_1\wedge e_2+\cdots+e_{k-1}\wedge e_k$. This follows by splitting off one nondegenerate alternating plane at a time. The products below are ordered, so $xy$ and $yx$ are different.

For a group of three planes rename the six coordinates $a,b,d,f,r,s$ in that order. For each triple $(x,y,z)$ in $(a,b,r),(d,f,s)$ put $g=x+y-z$ and compute

$$
P=x(z-y),\quad Q=(x+c)(z-y-c),\quad
R=y(z-x),\quad S=(y+c)(z-x-c),\quad
U'=c(g+c),\quad V'=(g+c)c.
$$

Then $Q-P+U'=c\wedge x$, $S-R+U'=c\wedge y$ and $U'-V'=c\wedge g$. Subtract the third from the sum of the first two to recover $c\wedge z$. Also $P-R=(x-y)z-x\wedge y$. Add both copies of this last difference and two more products

$$
(s-a+b)r,\qquad (f-r-d)s.
$$

The result is $-a\wedge b-d\wedge f-r\wedge s$. This gives all six stars and one partial sum in fourteen products.

For each remaining pair $x,y$ use five products. Put $A_i=i(i-c)$ and $B_i=(c-i)i$ for $i=x,y$. Then $A_i+B_i=c\wedge i$, and $(x-y)(x+y-c)-A_x+A_y=x\wedge y$. Add the partial sums. Each coordinate outside the support costs two products for its star. For $k=6a+2b$, $0\le b<3$, the total is $14a+5b+2(q-k)=2q+\lceil k/3\rceil$.

## Lower bound when $k=q$

The proof compares two costs of projecting away the common coordinate. One counts directions that can supply the stars. The other uses the fact that a diagonal bilinear form restricted to a certain subspace must also be alternating.

Take an independent list of $r$ product matrices spanning a space $L$ containing $M$. A dependent list could simply be shortened. Project both input factors to $H$ along $c$, obtaining an image $V$ of dimension $q+\delta$ and kernel $K$ in $L$ of dimension $q+e$. Here $\delta\ge0$ since $V$ contains a rank-$q$ matrix and is spanned by rank-one matrices. Also $e\ge0$ because all stars are in $K$.

Each element of $K$ is uniquely $cu+vc+\gamma cc$. Let $E$ be the image of $K$ under the map to $u+v$, and put $t=\dim E\le e$ since stars map to zero. Write $\pi:H\to H/E$. We prove the slightly stronger inequality

$$
q\le 3t+2\delta .
$$

### 1. Partition the nonzero projected products

Group the nonzero projected generators into blocks whose matrix spans form a direct sum. If a block has matrix span dimension $s$ and left and right support dimensions $p,l$, require

$$
p+l\le s+1. \tag{1}
$$

Here the supports are the spans of the left and right factors in that block. They need not be disjoint across blocks.

Start with one block per element of a projected basis chosen from the generators. For each remaining nonzero projected product, merge the blocks in which its expansion has nonzero components and include the product in the merged block. If $d$ blocks are involved, place their components on the diagonal of a matrix using **external** direct sums of their left and right supports. Its rank is at least $d$. The two addition maps onto the actual supports turn it into a rank-one matrix. The new product's factors lie in the sums of the old supports, by contraction on the opposite side. The two maps together lose at most $(\sum p_i-p)+(\sum l_i-l)$ ranks, so this number is at least $d-1$. By induction $p+l\le\sum(s_i+1)-(d-1)=s+1$. The matrix spans remain a direct sum and $\sum s=q+\delta$.

### 2. What the stars require

Call a block with $s=1$ a line. Count it among the $g$ good lines if its two supports project onto the same nonzero line in $H/E$. Count all other lines as $b$. Let $\mathcal B$ denote the remaining blocks, each with $s\ge2$, and $B=|\mathcal B|$.

Expand a star in the original products. Its projection vanishes separately in each block by directness. The block's partial sum therefore lies in $K$, and its two mixed vectors $v,u$ belong to the left and right supports respectively. Modulo $E$ they are negatives of each other. Thus the contribution of a block lies in the intersection of its two projected supports. Every generator with zero projection lies individually in $K$ with at least one mixed vector zero, so contributes nothing modulo $E$.

Since all stars are available,

$$
q-t\le g+\sum_{\mathcal B}\min(p,l).
$$

For a block in $\mathcal B$, (1) implies $\min(p,l)\le s-1$. Using $g+b+\sum_{\mathcal B}s=q+\delta$ gives

$$
b+B\le\delta+t. \tag{2}
$$

### 3. What the alternating slice requires

Expand $J$ in the block spans. On each good line choose a generator $u_i v_i$ with $v_i=\lambda_i u_i+z_i$, where $z_i\in E$ and $\lambda_i\ne0$. Retain for this step only the $g'\le g$ lines with nonzero coefficient $\alpha_i$ in $J$.

In $H^*$ let $W_L$ annihilate $E$ and the left supports of all bad lines and all blocks in $\mathcal B$. Then

$$
\dim W_L\ge q-t-b-\sum_{\mathcal B} p .
$$

On $W_L\times W_L$ only the retained good lines contribute, giving the symmetric form
$\sum_i\alpha_i\lambda_i \xi(u_i)\eta(u_i)$. But $J$ is alternating. Hence this restriction is zero because the characteristic is different from two.

The evaluation map $\xi\mapsto(\xi(u_i))_{i=1}^{g'}$ is injective on $W_L$. Otherwise a nonzero element of its kernel would annihilate $J$ on the left, contradicting nonsingularity. Its image lies in its own orthogonal complement for a **nondegenerate** diagonal form on $F^{g'}$, so $2\dim W_L\le g'\le g$. The same argument using the right supports and $u_i=\lambda_i^{-1}(v_i-z_i)$ gives $2\dim W_R\le g$. Neither argument requires independence of the chosen factors in $H$.

Adding the two dimension bounds yields

$$
2q-2t\le g+2b+\sum_{\mathcal B}(p+l)
\le q+\delta+b+B.
$$

Use (2) to conclude $q\le3t+2\delta\le3(e+\delta)$. Since $r=2q+e+\delta$, this proves the required integer lower bound. In particular, if $3$ divides $q$ and equality holds at full rank, then $\delta=0$. Every optimal span projects to dimension exactly $q$.

## Removing coordinates outside the support

If $k<q$, fix a basis with $H=H_0\oplus W$ where $H_0$ supports $J$ and $\dim W=q-k$. Take the tensor with the specified outputs as separate coordinates. Its left slices along $W$ are independent since for each such coordinate the corresponding star has a distinct output paired with the right factor $c$.

Choose $q-k$ products whose left factors project to a basis of $W$. Project the left port along their span onto $Fc\oplus H_0$, fixing that subspace pointwise. These products vanish. Only the extra stars change, and their right-$W$ terms still have left factor $c$. Thus the right slices along $W$ remain independent. Eliminate another $q-k$ products on the right in the same way. Discard the extra star outputs. The remaining tensor is the full problem on $k$ coordinates, with rank zero when $k=0$. Hence the original list needed at least $2(q-k)+\lceil7k/3\rceil$ products.

This is the ordinary rank argument. It does not assume a decomposition into independent determinants, a prescribed output basis or a bounded search over coefficients.
