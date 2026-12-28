# Recursive multicomplex matrix multiplication

[Matrix products](../README.md) · [Lean recursion](../../lean/Proofs/Recursive.lean) · [Measurements](../../benchmarks/README.md)

Three commuting imaginary units index eight real matrices per input and output. Splitting reduces 27 real products to 12. For $i^2=j^2=-1$, evaluate $A+jB$ at $j=\pm i$. Multiply corresponding components, then take half the sum and the difference divided by $2i$. Two splits give four complex products of three real products each.

| Side | 27 real | 12 real | 4 complex |
|---:|---:|---:|---:|
| 256 | 14.233 ms | 5.855 ms | **4.643 ms** |
| 768 | 88.905 ms | **54.052 ms** | 60.717 ms |

The ordering against complex BLAS depends on size and library.

## Origin and verification

[State](state.json) extracts three terminal products and two transitions. The recursion was later recognized as a [known component decomposition](https://arxiv.org/abs/2405.04683).

With $h$ units, $A_iB_j$ contributes to $i\oplus j$ with sign $(-1)^{|i\cap j|}$. The saved one-bit map is $(-ae+bf,af+be)$, so correct output $k$ by $(-1)^{h-|k|}$. [grow](../../benchmarks/products.py) transforms the leading bit and appends one bit, averaging two children. The checked two-bit identity extends by linearity and yields $3\cdot2^{h-1}$ products versus $3^h$. Expanding tables first uses different memory from recursive evaluation.

`python3 -E -B -S check.py` verifies every coefficient and count for one through five units. [Timings](../../benchmarks/) include four complex products.
