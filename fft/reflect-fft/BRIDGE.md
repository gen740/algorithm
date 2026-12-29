# Bridge FFT

[Reflect FFT](README.md) · [Main paper (PDF)](paper/main.pdf)

The idea is to share work across three consecutive stages of a conjugate-pair FFT. The two odd children each leave out half of their final outputs. Their parent uses the surviving values to form the Walsh sums and then shares a temporary between two rotations.

[Short proof](bridge/SHORT-PROOF.md) · [Full construction](bridge/README.md) · [Lean proofs](lean/fma/README.md) · [Benchmarks](#bridge-benchmarks)

## Try Bridge

Run this from `fft/reflect-fft/` with Python 3.13 or newer. It uses only the standard library.

```sh
python3 -B bridge/demo.py 1024
```

This generates the circuit, checks the exact identities and output order, matches the arithmetic program to its archived SHA-256, and runs it on a random input. The numerical check compares all 1,024 bins with a direct DFT. For a short algebra-only check, run `python3 -B bridge/proof_steps.py --bases`.

## Bridge operation counts

For $N=2^m$ the output is $X_k=\sum_{j=0}^{N-1} x_j e^{2\pi i jk/N}$, unnormalized and in natural order. A signed real addition, subtraction, multiplication or FMA costs one. Only constants independent of the input are precomputed. All input-dependent corrections and final output scales are included.

![T(m) = (7m/3 − 233/144) N + 5/2 + 19/18 (−1)^m for m ≥ 4](assets/operation-count.png)

| N | [Linzer–Feig](https://doi.org/10.1090/S0025-5718-1993-1159169-0) | [Earlier circuit](bridge/BASE-CASES.md) | Crossed rotations | Saved vs earlier circuit |
|---:|---:|---:|---:|---:|
| Leading coefficient of N log₂ N | 8/3 | 5/2 | **7/3** | 6.67% |
| 32 | 372 | 328 | **323** | 5 |
| 64 | 912 | 808 | **796** | 12 |
| 128 | 2,164 | 1,932 | **1,885** | 47 |
| 1,024 | 25,488 | 23,120 | **22,240** | 880 (3.81%) |
| 65,536 | 2,679,696 | 2,463,044 | **2,340,640** | 122,404 (4.97%) |

The coefficient falls by 12.5% relative to 8/3. The finite savings are different because of the linear term. The earlier circuit is a reference implementation in this project. Its 5/2 coefficient is also obtainable by combining known Walsh and FFT constructions. [All counts and hashes](bridge/results/counts.csv).

## Bridge computation graph

**64-point FFT · bins 1 and 9.** Fusion replaces eight intermediate operations with four shared ones.

![Before fusion, 8 + 8 + 8 = 24 operations. After fusion, 4 + 6 + 10 = 20.](assets/fft64-fusion.png)

Squares are inputs. Each circle costs one operation. R and I denote real and imaginary parts. The same 16 final operations, omitted in both graphs, absorb the signed scales marked *.

[One shared sum](assets/fft-share.svg) · [Butterfly identity](assets/shared-intermediate.png) · [Crossed rotations](assets/crossed-rotations.png)

The full 64-point FFT takes **796 operations**, down from 808 in the earlier $5/2$ circuit.

### How the saving scales

At 256 points, the two 64-point branches already use the same rule. Counting each child in full, we credit the savings across [the child–parent boundary](assets/fft-recursion.png) to the parent merge.

![The 256-point merge combines one 128-point and two 64-point transforms. Sharing saves 64 + 63 + 2 operations, reducing the merge cost from 1,020 to 891.](assets/fft-merge.svg)

At a node of size $n\ge64$, the merge starts at $4n-4$ operations. The child-to-Walsh boundary saves $n/4$, the Walsh-to-rotation boundary saves $n/4-1$, and the equal angle saves two more. Charging the children as full transforms gives

```math
T_m=T_{m-1}+2T_{m-2}+7n/2-5,\qquad n=2^m,\quad T_4=127,\quad T_5=323.
```

Each unit of the leading coefficient contributes $3n/2$ to the merge, hence $(7/2)/(3/2)=7/3$. The [short proof](bridge/SHORT-PROOF.md) derives the coefficient without the special-angle refinement, then shows how to recover the two extra savings.

This is a constructive upper bound in a particular cost model. Optimality and historical priority are open. The conventional FLOP count has leading coefficient **9/2**. Small-angle cancellation affects numerical accuracy in the full circuit. See [stability and independent verification](bridge/README.md#numerical-stability) and [other exact arithmetic models](bridge/PRIOR-ART.md).

### Lean verification

[Run the Lean proofs](lean/fma/README.md) with Lean 4.35.0 and Python 3. They check the Fourier split, the shared butterfly and five-FMA rotation identities, and both operation counts with explicit linear remainders. For the basic construction, [bridgeCircuit](lean/fma/Witness.lean) proves that a single shared circuit computes all bins at the stated cost under explicit root and scalar hypotheses. The refined count still uses an abstract schedule. The generated circuits and small base cases have [separate exact checks](bridge/SHORT-PROOF.md).

```sh
python3 lean/fma/check.py
```

## Bridge benchmarks

At 1,024 points the full Bridge circuit uses 22,240 operations. The tiled implementation uses 26,368 and improves locality. [Table 5](paper/RESULTS.md#standalone-kernels) compares both schedules with Reflect and FFTW.

* [Apple M3 Max](reflect/neon/README.md) · [AVX2 register schedule](bridge/native/any/x86_64/exact/scheduled/README.md) · [Batched transforms](bridge/native/batch/README.md)
* [Arbitrary lengths](bridge/native/any/README.md) · [Repeat the benchmark](bridge/native/any/REPRODUCE.md)

## Bridge C++ on Apple Silicon

```cpp
#include "bridge/native/fft.hpp"
#include <array>
#include <complex>

int main() {
    std::array<std::complex<double>, 1024> x{}, y{};
    x[1] = 1.0;
    abfft::FFT1024 plan;
    plan.transform(x.data(), y.data());  // y[256] is approximately +i
    return std::abs(y[256] - std::complex<double>{0, 1}) > 1e-12;
}
```

Compile with Apple Clang on macOS using `-std=c++20 -O3 -mcpu=native -ffp-contract=off`. Reuse the plan. Inputs and outputs must be disjoint. The same plan accepts `plan.transform(re, im, out_re, out_im)`. For 65,536 points use `std::make_unique<abfft::FFT65536>()` once per worker because the plan owns about 2.9 MB of workspace and coefficients.

```sh
sh bridge/native/try.sh                   # quick comparison with vDSP
python3 -B bridge/native/layouts.py       # check both layouts without FFTW
```

[Independent matrix check](bridge/README.md#reproduce-the-exact-counts-and-proofs) · [Proof for the generated wiring](bridge/PROOF.md) · [Mixed lengths, including 1,000 and 1,536](bridge/appendix/README.md)
