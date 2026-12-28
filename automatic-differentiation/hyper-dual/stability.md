# Scaling, error bounds and failures

Let capitals denote maximum absolute entries of the corresponding lowercase matrices. Assume $A,E>0$ and define $q(v)=\lfloor\log_2 v\rfloor+1$ for positive $v$. Choose $s=2^{\min(q(A)-q(B),q(E)-q(F))}$ and replace $B,F$ by $C,G$ for $t$. Ignore zero denominators and use one if both vanish. For $R_x=\max(B/A,F/E)>0$ we have $1/2\le sR_x\le2$, likewise for $R_y$. Binary scaling is exact within the normal range.

## Absolute error

In the [expanded identity](proof.md) the sums of absolute monomials before cancellation in $W_\pm,U_\pm,P$ are bounded by $25kAE,16kAE,kAE$. Thus for $L$ the bound is

$$
42kAE/s \ \le\ 84k(BE+AF).
$$

For $M$ it is $84k(CE+AG)$. Mixed cross terms cost at most $k((s/t)BF+(t/s)CG+BG+CF)$. Since $(s/t)BF\le4(R_y/R_x)BF\le4\max(CF,BG)$ and similarly for $CG$, this is at most $9k(BG+CF)$. Add bounds for $ah,de$. If a direction vanishes the exact cross term vanishes.

With classical dots, relative rounding at most $u$ per operation and no overflow or underflow, each monomial crosses at most $2k+12$ roundings. Multiply the absolute sums by $(1+u)^{2k+12}-1$. This model gives no relative accuracy guarantee near zero or for arbitrary BLAS schedules.

## Failure modes

The adaptive routine bisects ranges when row or column maxima of the first three channels vary by more than 4,096, inspecting both sides along the contraction axis. This heuristic misses local cancellation and partial sums can round. For $(1+X)(1+(-1+2^{-53})X)$ centering preserves the lost $2^{-53}$. Replacing the slopes with $0.75,-0.75+2^{-53}$ defeats centering too. Fast paths assume representable intermediates. Extreme scales can raise exceptions.

## Exact reference

Clear binary denominators separately on both sides. Seven integer products give even numerators for halving. Divide by the product of denominators using CPython integer true division for a single binary64 rounding, assuming representable output. This checks the supplied floats. [Independent rational nine-product check](accuracy.py) includes 96 square and rectangular examples, cancellation, splits and noncontiguous arrays. [Logs](results/accuracy.txt) report the largest componentwise max-norm ratio.
