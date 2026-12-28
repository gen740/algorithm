# Arithmetic savings of the seven-product plan

The left matrices $(a,b,c,d)$ have shape $m\times k$, the right $(e,f,g,h)$ shape $k\times n$. Variables commute with coefficients and satisfy $X^2=Y^2=0$. Both inputs can carry mixed derivatives.

## Identity

The four components of $(a+bX+cY+dXY)(e+fX+gY+hXY)$ are

$$
P=ae,\quad L=be+af,\quad M=ce+ag,\quad H=ah+de+bg+cf.
$$

For any nonzero scales $s,t$ use

$$
P,\quad ah,\quad de,\quad
U_\pm=(sb\pm tc)(sf\pm tg),\quad
W_\pm=(a+sb\pm tc)(e+sf\pm tg).
$$

Expansion gives $U_+-U_-=2st(bg+cf)$ and $V_\pm=W_\pm-U_\pm=P+sL\pm tM$. Thus

$$
L=(V_++V_--2P)/(2s),\quad M=(V_+-V_-)/(2t),\quad
H=ah+de+(U_+-U_-)/(2st).
$$

Order is preserved even with input-dependent scales. Centering instead uses $W_\pm-(U_\pm+P)$ and omits $2P$ when recovering $L$. Floating-point addition order matters.

## Classical dense cost

Charge $k$ multiplies and $k-1$ adds per dot. Split FMAs. Write $V=mkn,S=mk+kn,C=mn$.

| Method | Bilinear multiplies | Scales | Add/sub |
|---|---:|---:|---:|
| Direct | $9V$ | $0$ | $9V-4C$ |
| Seven | $7V$ | $4S+6C$ | $7V+4S+C$ |
| Seven centered | $7V$ | $4S+6C$ | $7V+4S+2C$ |

Direct reconstruction adds $5C$. Seven uses $4S$ each of scaling and addition on input. Reconstruction takes $6C$ scales and $8C$ additions, one more per entry if centered. Count even unit scales. Bilinear multiplications fall by $2V$. Total savings are

$$
(18V-4C)-(14V+8S+7C)=4V-8S-11C .
$$

At 1,024, multiplications fall from 9,663,676,416 to 7,516,192,768 and total operations from 19,323,158,528 to 15,056,502,784. Both remain cubic. Timings include scale selection scanning $3S$ entries, comparisons, exponent handling and copies outside these totals.

## Tiling

With $I,J,R$ row, column and contraction intervals the volumes still sum to $mkn$. The $7IJR$ calls cost $7V$ bilinear multiplications. Partial sums add $4(R-1)C$, leaving savings of

$$
4V-8(Jmk+Ikn)-11RC .
$$

Subtract another $RC$ for centering. Excess splitting can erase the gain. Integer bit complexity is outside this model. [Checker](check.py) tests the [same schedule](formulas.py) on ordered bases and counting matrices at 125 shapes.
