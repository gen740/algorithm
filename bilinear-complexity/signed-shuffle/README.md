# What a crossing sign costs in the shuffle of two pairs

[Bilinear complexity](../README.md) · [Proof](proof.md) · [Prior work](prior-art.md) · [Generator](shuffle.py) · [Checker](check.py) · [Hashes](SHA256SUMS)

Give every two-letter word a coefficient in each of two arrays $A,B$ on an alphabet of size $n$. Interleave a word from each array in all six order-preserving ways, with multiplicity, and keep all $n^4$ output words separate. In the signed version, each letter of $B$ passing a letter of $A$ reverses the sign.

For example, the signed contribution of $A_{ab}B_{cd}$ goes to

$$
abcd-acbd+acdb+cabd-cadb+cdab.
$$

With $ab=cd=01$ this gives $2[0101]$. The unsigned version gives $2[0101]+4[0011]$. The [earlier rotation problem](../cyclic-shuffle/README.md) uses different word lengths and groups the outputs.

## Results

Count one product for a linear form on $A$ times a linear form on $B$. Linear arithmetic is free. The constructions use rational coefficients. The lower bounds allow different left and right forms, even over the complex numbers.

| Letters | Direct pair products | Unsigned minimum | Signed minimum or interval | Signed border rank |
|---:|---:|---:|---:|---:|
| 1 | 1 | 1 | 1 | 1 |
| 2 | 16 | 9 | **10** | 9 |
| 3 | 81 | 39 | **42** | 39 |
| 4 | 256 | 116 | **121** | 116 |
| 5 | 625 | 275 | **287 to 290** | 275 |
| 6 | 1,296 | 561 | 573 to 606 | 561 |

For every positive $n$ the two maps have the same number of independent outputs

$$
D = \frac{n^2(5n^2+7)}{12}.
$$

The unsigned rank, signed border rank and signed asymptotic rank all equal $D$. The signed exact rank $R$ is strictly larger for every $n\ge 2$. For $n\ge 5$ our general bounds are

$$
D+\max(2n-3,12)\ \le R\ \le
D+\binom n2+2\min\left(\binom n4,\binom n3\right).
$$

The five-letter schedule improves the general upper bound of 295 to 290. **The exact minimum for $n\ge5$ remains open in this study.** The bounds determine the leading term $5n^4/12$ even for a single exact product.

The difference comes from the skew part of a pair. With signs, multiplying two such parts gives an exterior product. On a two-letter alphabet that product vanishes, yet recovering the mixed outputs still costs an extra multiplication. With four letters it has one independent output of matrix rank six. The [proof](proof.md) gives a shared construction across every four-letter subset for larger alphabets.

## What a limit buys

The border construction uses $D$ products and a nonzero parameter $t$. After linear readout it gives exactly $T+tE$ for a fixed error tensor $E$ and the desired signed tensor $T$. A single run at small $t$ does not certify an exact answer. For a grouped tensor power we can remove the error by rational interpolation,

$$
 D^m \le R(T^{\otimes m})\le (m+1)D^m .
$$

For example, $35\cdot9^{34}<10^{34}$ for two letters. This is an existence bound for a tensor power with the like input and output ports grouped. It does not give that speedup for 34 independent calls, nor does it measure machine time or numerical stability.

## Reproduce

From the repository root run

```sh
shasum -a 256 -c bilinear-complexity/signed-shuffle/SHA256SUMS
python3 -EBS bilinear-complexity/signed-shuffle/check.py
python3 -EBS bilinear-complexity/signed-shuffle/shuffle.py 5
```

The last command emits the 290-product schedule as JSON. Add `--unsigned` for 275 products. For each vector $v_i$ in `forms`, compute $(v_i^T A)(v_i^T B)$ on row-major arrays. Each entry of `outputs` maps zero-based product indices to rational coefficients written as strings. Output order is lexicographic. This is a reference implementation for small alphabets. The formulas in the proof avoid storing the large coefficient matrix.

The checker builds a separate input-first interleaving recursion. It matches all $n^8$ coefficients for each sign convention for $1\le n\le6$, including zeros, exercises the evaluator and rejects changed coefficients. It also checks the cancellation and limiting span, the five-letter $100\times100$ matrix, and both general exterior constructions at sizes 4 through 9. The general results are written proofs, without a formal proof assistant.

## Origin

The starting point was a two-letter development problem with a saved 11-product formula. Re-examining its symmetric and alternating coordinates yielded ten products and the lower bound. The extensions and proofs came from subsequent mathematical analysis assisted by a language model. The 11-product reference is internal. We claim neither a published record improvement nor an autonomous learning result. See the [literature comparison](prior-art.md) for which components were already available.
