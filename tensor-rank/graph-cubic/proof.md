# Ordinary rank of the graph trace tensor at the matching bound

We prove the [criterion](README.md) over $\mathbb C$. This suffices for all three lower bounds by scalar extension. All transposes and orthogonal complements below use the bilinear coordinate pairing, without conjugation.

For a matching, each isolated vertex contributes one cube. For an edge $i=uv$ take the four cubes

$$
\tfrac12\sum_{w\in\{u,v\}}\big((p_w+f_i)^3+(p_w-f_i)^3\big).
$$

No vertex is used twice. This gives $n-2m+4m=n+2m$ terms over the rationals. We now prove necessity.

## 1. Consequences of attaining the lower bound

Let $D(x)$ put a vector on the diagonal. For each edge $i=uv$, let $h_i=e_u+e_v$, $\ell_i(p)=h_i^T p$ and let $u_i$ denote the unit vector of edge $i$. Write $H=[h_i]_i$. We extend vertex or edge vectors by zeros when working in the full space. The first-input slice is

$$
L(p,f)=
\begin{pmatrix}
 D(p)&H D(f)\\
 D(f)H^T&D(H^T p)
\end{pmatrix}.
$$

Write it as a sum of terms $\alpha_j(p,f)\beta_j\gamma_j^T$. The map $f\mapsto L(0,f)$ is injective, so some $m$ restrictions $\alpha_j(0,\cdot)$ form a basis. Solve the corresponding $m$ equations $\alpha_j(p,f)=0$ for $f=A p$. Set $b_i(p)=(Ap)_i$ and $M_p=L(p,Ap)$.

Put $d_v=1$ on one side of the bipartition and $-1$ on the other. Write $D=D(d)$, so $D^2=1$ and $H^T d=0$. If $(t,r)$ belongs to the kernel of every $M_p$, pairing the vertex output with $d$ gives $d^T D(p)t=0$ for all $p$, hence $t=0$. Then $\ell_i(p)r_i=0$ for all $p$ implies $r=0$.

By symmetry the common left kernel is also zero. Thus the surviving $\beta_j$ and the surviving $\gamma_j$ each span dimension $n+m$. Including the removed terms gives at least $n+2m$. At equality we have

$$
M_p=B D(g(p)) C^T
$$

with square invertible $B,C$ and all $g_j$ nonzero linear forms. In particular $M_y$ is invertible for generic $y$. For $K=\ker M_d$ and $W=\operatorname{span}_p M_p K$,

$$
\dim W=\dim K.
$$

Indeed $K$ is spanned by the columns of $C^{-T}$ indexed by $g_j(d)=0$, and $W$ by the corresponding columns of $B$.

## 2. The edges active at the signed vertex vector are disjoint

Set $z=Ad$, $J=\{i:z_i\ne0\}$, $R=H^T D H$ and $F=D(z)R D(z)$. The diagonal of $R$ is zero. Off the diagonal $R_{ij}$ is zero for disjoint edges and equals the sign of the shared vertex for adjacent ones. Eliminating the vertex variables gives

$$
K=\{(-D H D(z)r,r):Fr=0\}.
$$

**Coordinate kernel.** Put $U=\ker F_{JJ}$. The edge projection of $K$ is $U\oplus\mathbb C^{J^c}$. On $J$ the edge projection of $M_p(-D H D(z)r,r)$ is exactly $D((\ell_i(p))_{i\in J})r_J$, because $(R D(z)r)_J=0$. For every $k$ outside $J$, $u_k\in K$. The vectors $M_{\mathbf1}u_k$ have zero projection on $J$ and independent projections $2u_k$ off $J$. Thus the projection of $W$ on $J$ has dimension at most $\dim K-|J^c|=\dim U$. It contains $U$ by taking $p=\mathbf1$.

Consequently $U$ is invariant under every displayed diagonal map. Taking $p=e_v$ selects the edges incident to $v$. Composing the selectors for the endpoints of one edge projects onto just that edge, by simplicity. Hence $U$ and $\ker F$ are coordinate spaces.

**Inverse on the remaining coordinates.** Let $I$ index the nonzero columns of $F$. Since $F$ is symmetric and its kernel is coordinate, $F_{II}$ is invertible if $I$ is nonempty. For $i\in I$ both $u_i$ and $h_i$ belong to $\operatorname{im}M_d$. Indeed $u_i$ annihilates $K$ and $h_i=M_d u_i/z_i$.

Let $s_j=1/g_j(d)$ where defined and zero elsewhere. Set $S=C^{-T}D(s)B^{-1}$. The diagonal factorization gives

$$
M_d S M_d=M_d,\qquad M_p S M_q=M_q S M_p.
$$

For $w\in\operatorname{im}M_d$ we have $h_i^T S w=u_i^T w/z_i$ and $w^T S h_i=w^T u_i/z_i$, using symmetry of $M_d$. For distinct $i,j\in I$ apply $u_i^T$ and $u_j$ to the second identity. Since $M_p u_i=b_i(p)h_i+\ell_i(p)u_i$, all terms involving $h_i$ or $h_j$ vanish. This leaves

$$
(\ell_i(p)\ell_j(q)-\ell_i(q)\ell_j(p))\,u_i^T S u_j=0.
$$

Distinct edges have independent forms, so $S_{II}$ is diagonal. Yet solving $M_d S u_j=u_j$ by eliminating the invertible vertex diagonal gives $S_{II}=-(F_{II})^{-1}$. An invertible matrix with diagonal inverse cannot have zero diagonal. Thus $I$ is empty and no edges of $J$ meet.

## 3. All nonzero rows of the substitution form a matching

Now $K$ projects bijectively onto the edge space. So does $W$. Indeed the vectors for $k\notin J$ above cover those coordinates. For $i\in J$ use $(t_i,u_i)\in K$ with $t_i=-z_i D h_i$. On $J$, the edge part of $M_{\mathbf1}(t_i,u_i)$ is $2u_i$. Since $\dim W=m$, write $W=\{(Qr,r)\}$ for a fixed linear map $Q$.

For $k\notin J$, $M_p u_k\in W$ implies $b_k(p)=a_k\ell_k(p)$ and $Q u_k=a_k h_k$ for some scalar $a_k$. For $i\in J$, membership of $M_p(t_i,u_i)$ gives

$$
D(p)t_i+b_i(p)h_i
=\ell_i(p) Q u_i-z_i\sum_{k\sim i} R_{ki}a_k^2\ell_k(p)h_k,
$$

where $\sim$ means distinct adjacent edges. Each neighbor $k$ has a unique endpoint outside $i$ among these neighbors, since the graph is simple and triangle-free. At that coordinate the left side is zero. Independence of $\ell_k,\ell_i$ forces $a_k=0$. At an endpoint of $i$ the remaining identity shows that $b_i$ uses only those two vertices.

Set aside the blocks for $J$ and their endpoints, and the now uncoupled edge coordinates of their neighbors. On the remaining graph all $b_i=a_i\ell_i$. Substitute $r_i\mapsto r_i-a_i h_i^T t$ in the quadratic forms on $(t,r)$. This fixed congruence separates the edge coordinates and leaves vertex block

$$
N_p=D(p)-\sum_i a_i^2\ell_i(p)h_i h_i^T.
$$

The equality $M_p M_y^{-1} M_q=M_q M_y^{-1} M_p$ for generic $y$ survives congruence. Take just the vertex block of the identity. Since $N_d=D$ on the remaining vertices, the identity for $N$ specializes at $y=d$ even if the full matrix is singular there. Thus $N_p D N_q=N_q D N_p$.

The terms linear in $a_i^2$ cancel. For $i=uv$, the difference of the two endpoint entries of $D(p)D h_i$ is $d_u\ell_i(p)$, which makes their alternating coefficient in $p,q$ zero. For the remaining terms write $\omega_{ij}=h_i\wedge h_j$. Expanding the two products, using $h_i^T D h_j=R_{ij}$, gives

$$
\sum_{i<j,\ i\sim j} R_{ij}a_i^2 a_j^2\,\omega_{ij}\otimes\omega_{ij}=0.
$$

Here one alternating factor acts on $p,q$, the other on the matrix row and column. Evaluate the first on the two endpoint basis vectors of edge $i$ and the second on those of $j$. Only this pair contributes, with both factors nonzero. Any contributor must cover all three vertices and the third possible edge is absent. Hence $a_i a_j=0$. This proves the assertion about the nonzero rows of $A$, including their endpoint support.

## 4. The missing interactions cannot be restored

Return to the original $M_p$. It splits into a block for each nonzero row with its two endpoints, and singleton blocks for the other vertices and the other edge coordinates. Every block has a nonzero determinant polynomial by generic invertibility. No two block determinants share a linear factor. Blocks containing vertices use disjoint variable sets. Each remaining singleton edge has determinant $\ell_i$, which uses vertices from two different blocks by simplicity, and these forms are pairwise nonproportional.

For generic $y$, column $j$ of $B$ is an eigenvector of $M_p M_y^{-1}$ with eigenvalue $g_j(p)/g_j(y)$ for every $p$. Any block on which this vector has a nonzero projection must therefore be singular whenever $g_j(p)=0$. Its determinant is divisible by $g_j$. Applying the same argument to the transposed family puts column $j$ of $C$ in that very same unique block. Thus every surviving rank-one matrix is block diagonal individually, even before imposing $f=Ap$.

If two edges meet, there is an unused edge $i=uv$. Its edge coordinate and the two endpoints belong to three different blocks. Choose $f$ from the basis dual to the $m$ removed edge restrictions with $f_i\ne0$. In $L(0,f)$ just one removed term is active. It must supply the nonzero entries from edge $i$ to both endpoints and back. Its rank one then forces a nonzero entry from $u$ to $v$. No survivor can cancel this cross-block entry, whereas the whole vertex block of $L(0,f)$ is zero. This contradiction proves strictness. $\square$
