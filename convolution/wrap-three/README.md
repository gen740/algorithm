# When three-point negacyclic convolution needs division by three

[281 tasks](../../bilinear-complexity/slice-bases/README.md) · [Lean](../../lean/Proofs/Wrap.lean) · [Literature](../../bilinear-complexity/slice-bases/prior-art.md)

Table 150 multiplies polynomials modulo $x^3+1$. Wrapping changes sign.

$$
\begin{aligned}
z_0&=a_0b_0-a_1b_2-a_2b_1,\\
z_1&=a_0b_1+a_1b_0-a_2b_2,\\
z_2&=a_0b_2+a_1b_1+a_2b_0.
\end{aligned}
$$

Direct evaluation costs nine. Every saved four-product scheme had denominator three. [Wrap.minimum](../../lean/Proofs/Wrap.lean) proves the minimum for integer linear maps returning $Dz$ at any nonzero integer D. It is four when three divides D and five otherwise.

## Plans

Write $P(v)=(v\cdot a)(v\cdot b)$. Share three products.

$$
p=P(1,0,-1),\quad q=P(0,-1,-1),\quad r=P(1,-1,-2).
$$

- Add $s=P(1,-1,1)$ to get $3z=(3p-r+s,3p+3q-2r-s,3q-r+s)$.
- Add $u=P(1,-1,-1)$ and $v=P(0,0,1)$ to get $z=(p-r+u+2v,p+q-u-2v,q-r+u+2v)$.

## Lower bounds

Three terms over the rationals would give a rank-one basis in the span of output slices, by the unit. A combination with weights $(s,t,u)$ is

$$
\begin{pmatrix}s&t&u\\t&u&-s\\u&-s&-t\end{pmatrix}.
$$

Its minors force $s^2=-tu,u^2=-st,t^2=su$, so $3(s-u)^2+(s+2t+u)^2=0$. Thus $s=u$, precluding a basis. Any nonzero scale can be divided out over the rationals.

If three does not divide D, reduce modulo three. Then $x^3+1=(x+1)^3$. Change variables to $y=x+1$ and apply [Substitution.lower](../../lean/Proofs/Substitution.lean) for five products. `Wrap.transport` and `Wrap.atLeastFive` verify these steps. The sign change $x\mapsto-x$ connects cyclic convolution. The rational Winograd principle is known. Small coefficients, numerical accuracy and time are separate questions.
