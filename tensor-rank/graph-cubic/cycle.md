# An exact 13-product formula on the four-cycle

Use parts $\{0,1\}$ and $\{2,3\}$. In this order the edges are $03,12,02,13$. Write $\ell_e=p_i+p_j$ for $e=ij$, $s=\sum p_i$, and let $i'$ be the other vertex in the same part as $i$. The cubic $F=\operatorname{tr}(X^3)$ has the following integer identity.

$$
\begin{aligned}
22500 F
&=225\sum_e\sum_{\epsilon=\pm1}(2\ell_e+5\epsilon f_e)^3\\
&\quad+4\sum_{i=0}^3(16p_i+p_{i'}-4(s-p_i-p_{i'}))^3-576s^3.
\end{aligned}
$$

The first line uses eight products, the second five. By the [matching criterion](proof.md), $4+2\cdot4=12$ products cannot suffice, even with different factors on the three inputs.

## Derivation with two free parameters

Take $a,b\in\mathbb Q\setminus\{0,1,-1\}$ and put

$$
x=\frac{a}{1+a^2},\quad P=\frac{a^2-1}{1+a^2},\qquad
y=\frac{b}{1+b^2},\quad Q=\frac{b^2-1}{1+b^2}.
$$

Thus $P^2=1-4x^2$ and $Q^2=1-4y^2$. Use $r_e=x$ on $03,12$ and $r_e=y$ on $02,13$. For each edge take

$$
E_e=\frac{r_e^2}{2}\sum_{\epsilon=\pm1}(\ell_e+\epsilon f_e/r_e)^3
=r_e^2\ell_e^3+3\ell_e f_e^2.
$$

The remaining polynomial involves vertices alone. Use

$$
t=p_0+p_1-p_2-p_3,\qquad u=p_0-p_1+p_2-p_3,\qquad v=p_0-p_1-p_2+p_3.
$$

The opposite edge sums are $(s\pm v)/2$ and $(s\pm u)/2$. Expanding gives

$$
16\left(F-\sum_e E_e\right)
=(1-4x^2-4y^2)s^3+3s(t^2+Q^2u^2+P^2v^2)+6tuv.
$$

Averaging over two signs cancels the unwanted mixed terms. Using $P^2Q^2-16x^2y^2=1-4x^2-4y^2$ gives

$$
F-\sum_e E_e=
\frac{1}{64PQ}\sum_{i,j\in\{-1,1\}}(PQ s+ij t+iQ u+jP v)^3-x^2y^2s^3.
$$

The integer identity takes $a=b=2$. The formula gives weighted rational cubes even though an arbitrary weight need not itself be a rational cube.

## Why a finite grid verifies the whole family

Each ordered coefficient of an edge term involves a power of $x$ or $y$ between $-1$ and $2$. Each sign term involves powers of $P,Q$ between $-1$ and $2$. For any one of these powers the denominator in its parameter $a$ clears on multiplication by

$$
D(a)=a(a^2-1)(1+a^2)^2,
$$

and the resulting polynomial has degree at most eight. The same holds for $b$. Thus after multiplication by $D(a)D(b)$ the coefficient error has degree at most eight in each parameter separately. The [checker](check.py) verifies all $8^3$ ordered entries at every point of $\{2,\ldots,10\}^2$. Interpolation in one variable and then the other proves the coefficient identities. It does not prove minimality.
