# Ranks of the two shuffles

[Statement and code](README.md) · [Prior work](prior-art.md)

Work in characteristic zero. A linear form $u$ on the input coordinates defines the bilinear product $P(u)=uu^T$, acting on two independent arrays. Write $u\odot v=uv^T+vu^T$. A schedule of length $r$ exists exactly when the space of output coefficient matrices is contained in the span of $r$ rank-one matrices $a_i b_i^T$. Only the upper bounds will use $a_i=b_i$.

## Read the three blocks directly

Let $S$ have the coordinate forms $A_{ii}$ and $A_{ij}+A_{ji}$ for $i<j$, and $K$ the forms $z_{ij}=A_{ij}-A_{ji}$. Use the corresponding forms for $B$. Put

$$
s=\binom{n+1}{2},\quad k=\binom n2,\quad d=\binom n4,\quad
N=\binom{s+1}{2}+sk,\quad D=N+d.
$$

In the signed output symmetrize the first two letter positions. Every interleaving that puts one letter from each input there cancels with the one obtained by exchanging them. The two remaining terms give the first-pair symmetrization of $A\otimes B+B\otimes A$. Thus all symmetric products on $S$ and all $S\odot K$ terms are available independently. These also account for every term involving $S$, since exchanging two blocks of length two is even.

On two skew inputs the shuffle is fully alternating in the four letters. For $F=(a,b,c,d')$ in increasing order, the remaining output matrix, up to the fixed normalization from taking skew parts, is

$$
 W_F=z_{ab}\odot z_{cd'}-z_{ac}\odot z_{bd'}+z_{ad'}\odot z_{bc}.
$$

Indeed the six routes give the three pairings in both orders, and a repeated letter gives zero. Distinct $F$ have disjoint matrix supports. Hence the signed output space is exactly

$$
 M=\operatorname{Sym}^2 S\ \oplus\ (S\odot K)\ \oplus\
 W,\qquad W=\langle W_F\rangle,\qquad \dim M=N+d=D.
$$

Here $W$ is the space of slices of exterior multiplication of two bivectors.

For the unsigned map antisymmetrize the first two positions instead. This gives all symmetric products on $K$ and the mixed block. The two symmetric inputs produce the fully symmetric fourth power. Each multiset of four letters occurs with nonzero multiplicity on its own monomials. Its dimension is $\binom{n+3}{4}$. In particular the unsigned dimension is

$$
\binom{k+1}{2}+sk+\binom{n+3}{4}
=D=\frac{5n^4+7n^2}{12}.
$$

This dimension is a lower bound even in the limit, by matrix flattening.

## An exact unsigned schedule

Use $P(u u^T)$ for nonnegative integer vectors $u$ of sum four, flattening the inner matrix into a form. These evaluations read the quartic
$(u^T A u)(u^T B u)$. On the hyperplane $\sum u_i=4$, eliminate the last coordinate. Products of binomial polynomials $\prod_i\binom{u_i}{\alpha_i}$ in the first $n-1$ coordinates with $|\alpha|\le4$ give a triangular evaluation matrix with diagonal one, ordered by total degree. Homogeneity recovers the whole quartic. There are $\binom{n+3}{4}$ products.

For $K$, take all basis squares and squares of pairwise sums. For each of the $s$ choices $u=e_i,e_i+e_j$ with $i<j$ and each basis vector $z$ of $K$, use $P(u u^T+z)$. The two pure terms are already in the span. The $s$ symmetric matrices $u u^T$ form a basis. This reaches $D$.

## A strict lower bound for every signed shuffle

Let $L$ be the span of any covering rank-one matrices and $h=\dim L-D$. We can extend scalars to an algebraically closed field for a lower bound. Suppose $n\ge2$ and $h\le2n-4$. Choose $h$ of the generators $a_i b_i^T$ spanning $L/M$ modulo $M$.

In the input space dual to $K$, choose a nonzero decomposable bivector $z$ with $a_i^T z=0$ for those $h$ generators. Such a $z$ exists by the projective dimension theorem. The Plücker Grassmannian of two-planes has dimension $2(n-2)$, seen on the chart of two pivot columns and $2(n-2)$ free entries. At most that many homogeneous linear equations leave a projective point. Extend $z$ by zero on $S$.

Every $C\in M$ satisfies $z^T C z=0$, by $z\wedge z=0$ for this decomposable $z$. The same therefore holds for every $C\in L$. For a rank-one generator $C=ab^T$, either $Cz=0$ or $C^Tz=0$. Thus $Lz$ is contained in the image at $z$ of the space of differences $C-C^T$ for $C\in L$. That space has dimension at most $h$ since $M$ is symmetric. But the mixed block alone gives every vector in $S$ at $z$, so $s\le h$. This contradicts $s>2n-4$. We obtain

$$R\ge D+2n-3.$$

The argument permits arbitrary nonsymmetric products. At $n=2,3$ the bound equals $N+k$. All symmetric products on $S$, the $k$ squares on the skew basis and $sk$ mixed sums attain it.

## Cost of the exterior block

Project a covering span onto the $K,K$ block. The kernel contains the $N$-dimensional first two blocks. The projected rank-one matrices must cover $W$, so $R\ge N+R(W)$ where $R(W)$ counts arbitrary rank-one matrices spanning a space containing $W$. Conversely, if $r$ squares cover $W$ and their forms span $K$, then $R\le N+r$. Choose $k$ independent forms among them, and use one sum with each $S$ coordinate for every chosen form. The pure squares are already available. This argument does not assume general additivity of tensor rank.

At $n=4$ the single matrix $W_F$ has three disjoint invertible two-by-two blocks, hence rank six. Six squares suffice by $2x\odot y=P(x+y)-P(x-y)$ applied to each pair. This proves $R=115+6=121$.

### Five letters, lower bound

Restrict both skew ports to five letters. The kernel of this restriction contains the other $d-5$ independent $W_F$ as well as the first $N$ dimensions. We show that covering the five remaining slices needs at least 17 products, giving $R\ge D+12$ for all $n\ge5$.

Identify the five output coordinates with $V^*$ using a volume form on the five-dimensional letter space $V$. Permuting ports identifies the tensor with $V\times\Lambda^2 V\to\Lambda^3 V$, $(x,b)\mapsto x\wedge b$, by pairing the result with a second bivector. The Koszul flattening on the first port is

$$
 H=\sum_{i=1}^5(e_i^*\wedge-)\otimes(e_i\wedge-)
 :\Lambda^2 V^*\otimes\Lambda^2 V\longrightarrow
 \Lambda^3 V^*\otimes\Lambda^3 V .
$$

Each rank-one tensor contributes rank at most $\binom42=6$. The checker verifies rank 100 over the rationals. To see invertibility directly, index the input by pairs of two-sets $(I,J)$. The map adds the same new element to both, preserving $I\setminus J$ and $J\setminus I$. With these two differences fixed and of size $a$, the remaining ground set has $5-2a$ elements. Each insertion sign depends only on the inserted element and these differences, since common elements contribute twice. Rescale both bases by products of the insertion signs over the common elements to remove the signs.

For $a=2$ this gives a one-by-one identity. For $a=1$ the unsigned inclusion matrix from singletons to pairs on three letters is invertible. For $a=0$ complement the three-set rows to get the disjointness matrix $G$ on the ten pairs of five letters. Counting common neighbors gives $G^2=2I-G+J$ with $J$ all ones. On the constant line $G$ acts by 3, and on its complement $G(G+I)=2I$. This proves the asserted lower bound $\lceil100/6\rceil=17$.

### Five letters, upper bound

Use letters 0 through 4. For each pair $e=ij$ in increasing order with sorted complement $a,b,c$, put $q_e=z_{ab}-z_{ac}+z_{bc}$. Two products $P(z_e+q_e)$ and $P(z_e-q_e)$ give $B_e=\operatorname{sgn}(i,j,a,b,c)\,z_e\odot q_e$. The twenty forms span $K$ by taking sums. For each missing letter $m$,

$$
 2(-1)^m W_{\widehat m}=
 \sum_{e:\ m\notin e} B_e-\sum_{e:\ m\in e} B_e.
$$

A term on two disjoint pairs appears twice with equal orientation because switching the pairs is even. The signs cancel if one pair contains $m$ and agree otherwise. This yields $270+20=290$ products, leaving a gap of three to the lower bound.

### Two schedules for arbitrary alphabets

Start with the $k$ skew basis squares. One option uses three more squares per four-set, one for each disjoint pair of edges. Alternatively share work across four-sets as follows.

For each triple $a<b<c$, write $x=z_{ab}, y=z_{ac}, z=z_{bc}$. Take $P(x+y+2z)$ and $P(x-3y+6z)$. After subtracting diagonal terms these span the plane of coefficients $(p,q,r)$ on $(x\odot y,x\odot z,y\odot z)$ satisfying $4p=q+r$. Indeed the two triples of coefficients are $(1,2,2)$ and $(-3,6,-18)$.

For a four-set in increasing order take one square with the six edge weights

$$ (1,-3,1,6,2,6) $$

in lexicographic pair order. Its disjoint coefficients are $(6,-6,6)$. Every triangle has weights among $(1,-3,6),(1,1,2),(-3,1,6),(6,2,6)$, each satisfying $4xy=xz+yz$ on its scalar weights. The shared plane therefore removes all adjacent-pair terms. Subtract the diagonal terms and divide by six. This costs $k+2\binom n3+d$ products on the skew block. Combining the two options gives the announced upper bound.

## One degeneration for all four-sets

We now reach the signed flattening bound $D$ as a limit. Keep $\binom{s+1}{2}$ products for all symmetric products on $S$. For a top form $a\in S$ and a skew form $b\in K$, one further product gives

$$
 L_t(a,b)=\frac{P(a+tb)-P(a)}{t}=a\odot b+tP(b)
$$

for $t\ne0$. Here $P(a)$ is a linear readout of the top products. We need $sk$ independent mixed terms and only $d$ extra products.

For each four-set $F$, take the six forms $h_i=x+y,x-y$ from the three pairings in $W_F$, with weights $\sigma_i$ equal to the pairing sign and its negative in that order. Thus $\sum\sigma_i=0$ and $\sum\sigma_i P(h_i)=2W_F$. Put

$$
 v=\sum_{i=1}^6 h_i,\qquad b_i=v-2\sigma_i h_i,\qquad b_7=2v .
$$

The first six $b_i$ are a basis on the six edges. Indeed $\sum_{i=1}^6\sigma_i b_i=-2v$, which recovers $v$ and then all $h_i$. Expanding gives

$$
 \sum_{i=1}^6\sigma_i b_i+b_7=0,\qquad
 \sum_{i=1}^6\sigma_i P(b_i)+P(b_7)=8W_F .
$$

For the same center $a_F$ use the seven products defining $L_t(a_F,b_i)$. Combining them with these weights and dividing by $8t$ recovers $W_F$ exactly. The first six readouts also supply the six mixed directions at $a_F$ with error linear in $t$.

**Choose the centers jointly.** Give the four-sets distinct nonzero rational labels $r_F$ and put $a_F=(1,r_F,\ldots,r_F^{s-1})$ in the $S$ basis. For a fixed edge there are $\ell=\binom{n-2}2\le s$ four-sets containing it. Their centers are independent by the first $\ell$ rows of a Vandermonde matrix. Complete them with the last $s-\ell$ coordinate vectors. Use one more mixed product for each such added vector and that edge. The six mixed directions per set can be changed to individual edges by a constant basis change. Independence is needed only among sets sharing the same edge.

For $n\ge2$, counting edge incidences gives $k\ell=6d$, so the total is

$$
 \binom{s+1}2+7d+k(s-\ell)=D.
$$

For $n=1$ one ordinary product suffices. All changes of basis after the displayed readouts are constant. The reconstructed tensor is therefore exactly $T+tE$ for one fixed $E$. The flattening lower bound proves equality for border rank. For the grouped $m$th power, interpolate the polynomial $(T+tE)^{\otimes m}$ from $m+1$ distinct nonzero rational values of $t$ and evaluate at zero. The output flattening gives the matching exponential lower bound $D^m$. Taking $m$th roots proves that the asymptotic rank is $D$.
